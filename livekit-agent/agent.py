"""Main Bluewizard Livekit Voice Agent."""

import logging
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path

from livekit import rtc
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli, llm
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import openai

from config import config
from database import db_manager
from tools import agent_tools
from storage import s3_storage

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.app.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BluewizardAgent:
    """Bluewizard AI Voice Agent for handling plumbing calls."""

    def __init__(self):
        """Initialize the Bluewizard agent."""
        self.plumber_info: Optional[Dict[str, Any]] = None
        self.call_data: Dict[str, Any] = {}
        self.call_start_time: Optional[datetime] = None
        self.call_id: Optional[str] = None

    def load_prompt_template(self) -> str:
        """Load the agent prompt template."""
        try:
            prompt_path = Path(__file__).parent / "prompt.md"
            with open(prompt_path, 'r') as f:
                return f.read()
        except FileNotFoundError:
            logger.error("Prompt template not found")
            return "You are a helpful AI assistant for a plumbing company."

    def format_prompt(self, plumber_info: Dict[str, Any]) -> str:
        """
        Format the prompt with plumber-specific information.

        Args:
            plumber_info: Dictionary containing plumber information

        Returns:
            Formatted prompt string
        """
        template = self.load_prompt_template()

        # Extract and format information
        company_name = plumber_info.get('company_name', 'our plumbing service')
        service_areas = plumber_info.get('service_areas', 'your area')
        business_hours = plumber_info.get('business_hours') or plumber_info.get('working_hours', 'business hours')
        emergency_available = plumber_info.get('emergency_services_available', False)
        base_rate = plumber_info.get('base_service_rate', 'contact us for pricing')
        warranty_period = plumber_info.get('warranty_period', 'standard warranty')

        # Format prompt with actual values
        formatted_prompt = template.format(
            company_name=company_name,
            service_areas=service_areas,
            business_hours=business_hours,
            emergency_available="Yes" if emergency_available else "No",
            base_rate=base_rate,
            warranty_period=warranty_period
        )

        return formatted_prompt

    async def check_availability_function(
        self,
        preferred_datetime: str,
        service_duration: int = 60,
        is_emergency: bool = False
    ) -> str:
        """
        Function callable by the agent to check availability.

        Args:
            preferred_datetime: Customer's preferred date/time
            service_duration: Estimated service duration
            is_emergency: Emergency flag

        Returns:
            Formatted availability response
        """
        if not self.plumber_info:
            return "I'm sorry, I'm having trouble accessing our scheduling system."

        company_id = self.plumber_info.get('company_id')
        individual_id = self.plumber_info.get('individual_id')

        result = await agent_tools.check_availability(
            company_id=company_id,
            individual_id=individual_id,
            preferred_datetime=preferred_datetime,
            service_duration=service_duration,
            is_emergency=is_emergency
        )

        if result.get('success'):
            slots = result.get('available_slots', [])
            # Store slots for later use
            self.call_data['available_slots'] = slots
            return agent_tools.format_available_slots(slots)
        else:
            error = result.get('error', 'Unknown error')
            logger.error(f"Availability check failed: {error}")
            return "I'm having trouble checking our availability right now. Would you like me to have someone call you back?"

    async def save_customer_function(
        self,
        customer_name: str,
        customer_phone: str,
        service_address: str,
        job_details: str,
        selected_datetime: str,
        customer_email: str = "",
        job_type: str = "standard",
        urgency_level: str = "standard"
    ) -> str:
        """
        Function callable by the agent to save customer details.

        Args:
            customer_name: Customer's name
            customer_phone: Customer's phone
            service_address: Service address
            job_details: Job description
            selected_datetime: Selected appointment time
            customer_email: Customer's email
            job_type: Type of job
            urgency_level: Urgency level

        Returns:
            Confirmation message
        """
        if not self.plumber_info:
            return "I'm sorry, I'm having trouble saving your information."

        company_id = self.plumber_info.get('company_id')
        individual_id = self.plumber_info.get('individual_id')

        # Store customer data
        self.call_data.update({
            'customer_name': customer_name,
            'customer_phone': customer_phone,
            'customer_email': customer_email,
            'service_address': service_address,
            'job_details': job_details,
            'job_type': job_type,
            'selected_datetime': selected_datetime,
            'urgency_level': urgency_level
        })

        result = await agent_tools.save_customer_details(
            company_id=company_id,
            individual_id=individual_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            service_address=service_address,
            job_details=job_details,
            job_type=job_type,
            selected_datetime=selected_datetime,
            urgency_level=urgency_level
        )

        if result.get('success'):
            appointment_id = result.get('appointment_id')
            confirmation_number = result.get('confirmation_number', appointment_id)
            self.call_data['appointment_id'] = appointment_id
            self.call_data['confirmation_number'] = confirmation_number

            return f"Perfect! Your appointment has been scheduled. Your confirmation number is {confirmation_number}."
        else:
            error = result.get('error', 'Unknown error')
            logger.error(f"Save customer details failed: {error}")
            return "I'm having trouble confirming your appointment. Let me have someone call you back to complete the booking."

    async def end_call_function(self) -> str:
        """
        Function to properly end the call.

        Returns:
            Goodbye message
        """
        logger.info("Call ending initiated by agent")
        return "Thank you for calling. Goodbye!"

    async def entrypoint(self, ctx: JobContext):
        """
        Main entrypoint for the Livekit agent.

        Args:
            ctx: Job context from Livekit
        """
        self.call_start_time = datetime.utcnow()
        self.call_id = ctx.room.name

        logger.info(f"Agent starting for room: {ctx.room.name}")

        # Connect to the room
        await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

        # Get the called phone number from room metadata
        room_metadata = ctx.room.metadata
        logger.info(f"Room metadata: {room_metadata}")

        # Parse room metadata to get phone number
        # Twilio/Livekit SIP typically includes phone info in metadata
        called_number = self._extract_phone_from_metadata(room_metadata)

        if called_number:
            # Load plumber information from database
            self.plumber_info = db_manager.get_plumber_info(called_number)

            if self.plumber_info:
                logger.info(
                    f"Loaded plumber info for {self.plumber_info.get('company_name')}"
                )
            else:
                logger.warning(f"No plumber found for number: {called_number}")
                # Use default plumber info
                self.plumber_info = {
                    'company_name': 'Bluewizard Plumbing',
                    'service_areas': 'your area',
                    'business_hours': '9 AM to 5 PM',
                    'emergency_services_available': True
                }
        else:
            logger.warning("Could not extract phone number from room metadata")
            self.plumber_info = {
                'company_name': 'Bluewizard Plumbing',
                'service_areas': 'your area',
                'business_hours': '9 AM to 5 PM',
                'emergency_services_available': True
            }

        # Format the prompt with plumber information
        system_prompt = self.format_prompt(self.plumber_info)

        # Create function definitions for the LLM
        functions = [
            llm.FunctionContext(
                name="check_availability",
                description="Check plumber availability for scheduling appointments",
                callable=self.check_availability_function,
            ),
            llm.FunctionContext(
                name="save_customer_details",
                description="Save customer information and confirm appointment",
                callable=self.save_customer_function,
            ),
            llm.FunctionContext(
                name="end_call",
                description="End the call properly",
                callable=self.end_call_function,
            ),
        ]

        # Create the voice assistant
        assistant = VoiceAssistant(
            vad=rtc.VAD.load(),
            stt=openai.STT(),
            llm=openai.LLM.with_groq(
                model="llama-3.1-8b-instant",
            ),
            tts=openai.TTS(),
            chat_ctx=llm.ChatContext(
                messages=[
                    llm.ChatMessage(
                        role="system",
                        content=system_prompt
                    )
                ]
            ),
            fnc_ctx=llm.FunctionContext(functions=functions),
        )

        # Start the assistant
        assistant.start(ctx.room)

        # Wait for the first participant
        participant = await ctx.wait_for_participant()
        logger.info(f"Participant joined: {participant.identity}")

        # Greet the participant
        await assistant.say("Hello! Thank you for calling. How may I help you today?")

        # Handle call lifecycle
        async def on_participant_disconnected():
            logger.info("Participant disconnected")
            await self._handle_call_end(ctx)

        ctx.room.on("participant_disconnected", on_participant_disconnected)

    def _extract_phone_from_metadata(self, metadata: str) -> Optional[str]:
        """
        Extract phone number from room metadata.

        Args:
            metadata: Room metadata string

        Returns:
            Phone number or None
        """
        # Parse metadata (usually JSON) to extract phone number
        # This will depend on how Twilio/Livekit SIP formats the metadata
        import json
        try:
            data = json.loads(metadata) if metadata else {}
            # Common fields: 'to', 'called', 'phone_number'
            return data.get('to') or data.get('called') or data.get('phone_number')
        except json.JSONDecodeError:
            logger.error("Failed to parse room metadata")
            return None

    async def _handle_call_end(self, ctx: JobContext):
        """
        Handle call end - save recording, update logs, etc.

        Args:
            ctx: Job context
        """
        if not self.call_start_time:
            return

        call_duration = int((datetime.utcnow() - self.call_start_time).total_seconds())

        logger.info(f"Call ended. Duration: {call_duration}s")

        # TODO: Implement call recording upload to S3
        # TODO: Generate AI summary of the call
        # TODO: Save call log to database

        # For now, just log the call data
        logger.info(f"Call data: {self.call_data}")


async def main():
    """Main entry point for the agent."""
    try:
        # Validate configuration
        config.validate()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return

    agent = BluewizardAgent()

    # Start the Livekit agent worker
    worker = cli.run_app(
        WorkerOptions(
            entrypoint_fnc=agent.entrypoint,
            api_key=config.livekit.api_key,
            api_secret=config.livekit.api_secret,
            ws_url=config.livekit.url,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
