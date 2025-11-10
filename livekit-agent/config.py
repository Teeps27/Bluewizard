"""Configuration module for Bluewizard Livekit Agent."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@dataclass
class LivekitConfig:
    """Livekit connection configuration."""
    url: str
    api_key: str
    api_secret: str


@dataclass
class OpenAIConfig:
    """OpenAI API configuration."""
    api_key: str


@dataclass
class DatabaseConfig:
    """Database connection configuration."""
    url: str


@dataclass
class N8NConfig:
    """N8N webhook configuration."""
    base_url: str
    check_availability_endpoint: str
    save_customer_endpoint: str

    @property
    def check_availability_url(self) -> str:
        """Full URL for check availability webhook."""
        return f"{self.base_url}{self.check_availability_endpoint}"

    @property
    def save_customer_url(self) -> str:
        """Full URL for save customer webhook."""
        return f"{self.base_url}{self.save_customer_endpoint}"


@dataclass
class AWSConfig:
    """AWS S3 configuration for call recordings."""
    access_key_id: str
    secret_access_key: str
    bucket: str
    region: str


@dataclass
class TwilioConfig:
    """Twilio configuration."""
    account_sid: str
    auth_token: str


@dataclass
class AppConfig:
    """Application configuration."""
    log_level: str
    environment: str


class Config:
    """Main configuration class."""

    def __init__(self):
        """Initialize configuration from environment variables."""
        self.livekit = LivekitConfig(
            url=os.getenv("LIVEKIT_URL", ""),
            api_key=os.getenv("LIVEKIT_API_KEY", ""),
            api_secret=os.getenv("LIVEKIT_API_SECRET", "")
        )

        self.openai = OpenAIConfig(
            api_key=os.getenv("OPENAI_API_KEY", "")
        )

        self.database = DatabaseConfig(
            url=os.getenv("DATABASE_URL", "")
        )

        self.n8n = N8NConfig(
            base_url=os.getenv("N8N_BASE_URL", "http://localhost:5678"),
            check_availability_endpoint=os.getenv(
                "N8N_WEBHOOK_CHECK_AVAILABILITY",
                "/webhook/check-availability"
            ),
            save_customer_endpoint=os.getenv(
                "N8N_WEBHOOK_SAVE_CUSTOMER",
                "/webhook/save-customer-details"
            )
        )

        self.aws = AWSConfig(
            access_key_id=os.getenv("AWS_ACCESS_KEY_ID", ""),
            secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", ""),
            bucket=os.getenv("AWS_S3_BUCKET", ""),
            region=os.getenv("AWS_REGION", "us-east-1")
        )

        self.twilio = TwilioConfig(
            account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
            auth_token=os.getenv("TWILIO_AUTH_TOKEN", "")
        )

        self.app = AppConfig(
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            environment=os.getenv("ENVIRONMENT", "development")
        )

    def validate(self) -> bool:
        """Validate that all required configuration is present."""
        required_configs = [
            (self.livekit.url, "LIVEKIT_URL"),
            (self.livekit.api_key, "LIVEKIT_API_KEY"),
            (self.livekit.api_secret, "LIVEKIT_API_SECRET"),
            (self.openai.api_key, "OPENAI_API_KEY"),
            (self.database.url, "DATABASE_URL"),
        ]

        missing = [name for value, name in required_configs if not value]

        if missing:
            raise ValueError(
                f"Missing required configuration: {', '.join(missing)}"
            )

        return True


# Global configuration instance
config = Config()
