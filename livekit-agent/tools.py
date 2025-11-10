"""Tools and functions for the Livekit AI agent."""

import logging
from typing import Dict, Any, List
import httpx
from config import config

logger = logging.getLogger(__name__)


class AgentTools:
    """Tools available to the AI agent."""

    def __init__(self):
        """Initialize agent tools."""
        self.n8n_base_url = config.n8n.base_url
        self.timeout = 30.0

    async def check_availability(
        self,
        company_id: int = None,
        individual_id: int = None,
        preferred_datetime: str = None,
        service_duration: int = 60,
        is_emergency: bool = False
    ) -> Dict[str, Any]:
        """
        Check plumber availability for scheduling.

        Args:
            company_id: Company ID (if applicable)
            individual_id: Individual ID (if applicable)
            preferred_datetime: Customer's preferred date/time (ISO format)
            service_duration: Estimated service duration in minutes
            is_emergency: Whether this is an emergency service

        Returns:
            Dictionary with available slots and status
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "company_id": company_id,
                    "individual_id": individual_id,
                    "preferred_datetime": preferred_datetime,
                    "service_duration": service_duration,
                    "is_emergency": is_emergency
                }

                response = await client.post(
                    config.n8n.check_availability_url,
                    json=payload
                )

                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Availability check successful: {result}")
                    return result
                else:
                    logger.error(
                        f"Availability check failed: {response.status_code} - {response.text}"
                    )
                    return {
                        "success": False,
                        "error": "Failed to check availability",
                        "available_slots": []
                    }

        except httpx.TimeoutException:
            logger.error("Availability check timed out")
            return {
                "success": False,
                "error": "Request timed out",
                "available_slots": []
            }
        except Exception as e:
            logger.error(f"Error checking availability: {e}")
            return {
                "success": False,
                "error": str(e),
                "available_slots": []
            }

    async def save_customer_details(
        self,
        company_id: int = None,
        individual_id: int = None,
        customer_name: str = "",
        customer_phone: str = "",
        customer_email: str = "",
        service_address: str = "",
        job_details: str = "",
        job_type: str = "standard",
        selected_datetime: str = "",
        estimated_duration: int = 60,
        urgency_level: str = "standard",
        additional_notes: str = ""
    ) -> Dict[str, Any]:
        """
        Save customer details and create appointment.

        Args:
            company_id: Company ID (if applicable)
            individual_id: Individual ID (if applicable)
            customer_name: Customer's full name
            customer_phone: Customer's phone number
            customer_email: Customer's email address
            service_address: Service location address
            job_details: Description of the plumbing job
            job_type: Type of job (emergency, repairing, standard)
            selected_datetime: Selected appointment datetime (ISO format)
            estimated_duration: Estimated job duration in minutes
            urgency_level: Urgency level (emergency, urgent, standard)
            additional_notes: Any additional notes

        Returns:
            Dictionary with save status and appointment details
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "company_id": company_id,
                    "individual_id": individual_id,
                    "customer_name": customer_name,
                    "customer_phone": customer_phone,
                    "customer_email": customer_email,
                    "service_address": service_address,
                    "job_details": job_details,
                    "job_type": job_type,
                    "selected_datetime": selected_datetime,
                    "estimated_duration": estimated_duration,
                    "urgency_level": urgency_level,
                    "additional_notes": additional_notes
                }

                response = await client.post(
                    config.n8n.save_customer_url,
                    json=payload
                )

                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Customer details saved successfully: {result}")
                    return result
                else:
                    logger.error(
                        f"Save customer details failed: {response.status_code} - {response.text}"
                    )
                    return {
                        "success": False,
                        "error": "Failed to save customer details"
                    }

        except httpx.TimeoutException:
            logger.error("Save customer details timed out")
            return {
                "success": False,
                "error": "Request timed out"
            }
        except Exception as e:
            logger.error(f"Error saving customer details: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def format_available_slots(self, slots: List[Dict[str, Any]]) -> str:
        """
        Format available slots for natural language presentation.

        Args:
            slots: List of available slot dictionaries

        Returns:
            Formatted string describing available slots
        """
        if not slots:
            return "Unfortunately, I don't have any available slots at the moment."

        formatted = []
        for i, slot in enumerate(slots[:3], 1):  # Limit to 3 options
            date = slot.get('date', '')
            time = slot.get('time', '')
            technician = slot.get('technician_name', '')

            if technician:
                formatted.append(f"{i}. {date} at {time} with {technician}")
            else:
                formatted.append(f"{i}. {date} at {time}")

        return "I have the following times available:\n" + "\n".join(formatted)


# Global tools instance
agent_tools = AgentTools()
