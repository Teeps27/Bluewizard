"""Database helper module for Bluewizard Livekit Agent."""

import logging
from typing import Optional, Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from config import config

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manage database connections and queries."""

    def __init__(self):
        """Initialize database manager."""
        self.connection_string = config.database.url

    def get_connection(self):
        """Get a database connection."""
        try:
            return psycopg2.connect(
                self.connection_string,
                cursor_factory=RealDictCursor
            )
        except psycopg2.Error as e:
            logger.error(f"Database connection error: {e}")
            raise

    def get_company_by_phone(self, phone_number: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve company information by phone number.

        Args:
            phone_number: The called phone number

        Returns:
            Dictionary with company information or None
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        SELECT
                            c.company_id,
                            c.company_name,
                            c.address,
                            c.service_areas,
                            c.business_hours,
                            c.timezone,
                            c.emergency_services_available,
                            c.base_service_rate,
                            c.warranty_period,
                            pn.phone_number,
                            pn.phone_type
                        FROM companies c
                        JOIN phone_numbers pn ON c.company_id = pn.company_id
                        WHERE pn.phone_number = %s AND pn.is_active = true
                        LIMIT 1
                    """
                    cursor.execute(query, (phone_number,))
                    result = cursor.fetchone()

                    if result:
                        return dict(result)
                    return None

        except psycopg2.Error as e:
            logger.error(f"Error fetching company by phone: {e}")
            return None

    def get_individual_by_phone(self, phone_number: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve individual plumber information by phone number.

        Args:
            phone_number: The called phone number

        Returns:
            Dictionary with individual information or None
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        SELECT
                            i.individual_id,
                            i.full_name,
                            i.business_name,
                            i.service_address,
                            i.service_areas,
                            i.working_hours,
                            i.timezone,
                            i.specializations,
                            i.emergency_available,
                            i.base_rate,
                            i.warranty_period,
                            pn.phone_number,
                            pn.phone_type
                        FROM individuals i
                        JOIN phone_numbers pn ON i.individual_id = pn.individual_id
                        WHERE pn.phone_number = %s AND pn.is_active = true
                        LIMIT 1
                    """
                    cursor.execute(query, (phone_number,))
                    result = cursor.fetchone()

                    if result:
                        return dict(result)
                    return None

        except psycopg2.Error as e:
            logger.error(f"Error fetching individual by phone: {e}")
            return None

    def get_plumber_info(self, phone_number: str) -> Optional[Dict[str, Any]]:
        """
        Get plumber info (company or individual) by phone number.

        Args:
            phone_number: The called phone number

        Returns:
            Dictionary with plumber information including type
        """
        # Try company first
        company = self.get_company_by_phone(phone_number)
        if company:
            company['plumber_type'] = 'company'
            return company

        # Try individual
        individual = self.get_individual_by_phone(phone_number)
        if individual:
            individual['plumber_type'] = 'individual'
            # Normalize field names to match company structure
            individual['company_name'] = individual.get('business_name') or individual.get('full_name')
            individual['emergency_services_available'] = individual.get('emergency_available', False)
            individual['base_service_rate'] = individual.get('base_rate')
            return individual

        logger.warning(f"No plumber found for phone number: {phone_number}")
        return None

    def save_call_log(
        self,
        company_id: Optional[int] = None,
        individual_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        call_datetime: str = None,
        duration: int = 0,
        caller_number: str = "",
        transcript: str = "",
        ai_summary: str = "",
        outcome: str = "",
        recording_url: str = "",
    ) -> Optional[int]:
        """
        Save call log to database.

        Args:
            company_id: Company ID if applicable
            individual_id: Individual ID if applicable
            customer_id: Customer ID
            call_datetime: Call start datetime
            duration: Call duration in seconds
            caller_number: Caller's phone number
            transcript: Full call transcript
            ai_summary: AI-generated summary
            outcome: Call outcome (scheduled, callback, no_service, etc.)
            recording_url: S3 URL of call recording

        Returns:
            Call log ID or None if failed
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    query = """
                        INSERT INTO call_logs (
                            company_id, individual_id, customer_id, call_datetime,
                            duration, caller_number, transcript, ai_summary,
                            outcome, call_recording_url, created_at
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW()
                        )
                        RETURNING call_id
                    """
                    cursor.execute(query, (
                        company_id, individual_id, customer_id, call_datetime,
                        duration, caller_number, transcript, ai_summary,
                        outcome, recording_url
                    ))
                    result = cursor.fetchone()
                    conn.commit()

                    if result:
                        return result['call_id']
                    return None

        except psycopg2.Error as e:
            logger.error(f"Error saving call log: {e}")
            return None

    def close(self):
        """Close database connections."""
        # Connection context managers handle closing automatically
        pass


# Global database manager instance
db_manager = DatabaseManager()
