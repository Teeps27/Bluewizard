"""Storage module for handling call recordings in AWS S3."""

import logging
from datetime import datetime
from typing import Optional
import boto3
from botocore.exceptions import ClientError
from config import config

logger = logging.getLogger(__name__)


class S3Storage:
    """Handle call recording storage in AWS S3."""

    def __init__(self):
        """Initialize S3 storage."""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=config.aws.access_key_id,
            aws_secret_access_key=config.aws.secret_access_key,
            region_name=config.aws.region
        )
        self.bucket_name = config.aws.bucket

    def generate_recording_key(
        self,
        company_id: Optional[int] = None,
        individual_id: Optional[int] = None,
        call_id: str = "",
        timestamp: datetime = None
    ) -> str:
        """
        Generate S3 key for call recording.

        Args:
            company_id: Company ID if applicable
            individual_id: Individual ID if applicable
            call_id: Unique call identifier
            timestamp: Call timestamp

        Returns:
            S3 key path for the recording
        """
        if timestamp is None:
            timestamp = datetime.utcnow()

        date_path = timestamp.strftime("%Y/%m/%d")

        if company_id:
            prefix = f"companies/{company_id}"
        elif individual_id:
            prefix = f"individuals/{individual_id}"
        else:
            prefix = "unknown"

        filename = f"call_{call_id}_{timestamp.strftime('%Y%m%d_%H%M%S')}.mp3"

        return f"{prefix}/{date_path}/{filename}"

    async def upload_recording(
        self,
        file_path: str,
        s3_key: str,
        metadata: Optional[dict] = None
    ) -> Optional[str]:
        """
        Upload call recording to S3.

        Args:
            file_path: Local path to the recording file
            s3_key: S3 key for the recording
            metadata: Optional metadata to attach

        Returns:
            S3 URL of uploaded recording or None if failed
        """
        try:
            extra_args = {
                'ContentType': 'audio/mpeg',
            }

            if metadata:
                extra_args['Metadata'] = {
                    k: str(v) for k, v in metadata.items()
                }

            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                s3_key,
                ExtraArgs=extra_args
            )

            # Generate the S3 URL
            url = f"https://{self.bucket_name}.s3.{config.aws.region}.amazonaws.com/{s3_key}"
            logger.info(f"Recording uploaded successfully to: {url}")
            return url

        except ClientError as e:
            logger.error(f"Failed to upload recording to S3: {e}")
            return None
        except FileNotFoundError:
            logger.error(f"Recording file not found: {file_path}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error uploading recording: {e}")
            return None

    async def download_recording(
        self,
        s3_key: str,
        local_path: str
    ) -> bool:
        """
        Download call recording from S3.

        Args:
            s3_key: S3 key of the recording
            local_path: Local path to save the recording

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.download_file(
                self.bucket_name,
                s3_key,
                local_path
            )
            logger.info(f"Recording downloaded successfully to: {local_path}")
            return True

        except ClientError as e:
            logger.error(f"Failed to download recording from S3: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error downloading recording: {e}")
            return False

    async def delete_recording(self, s3_key: str) -> bool:
        """
        Delete call recording from S3 (for GDPR compliance).

        Args:
            s3_key: S3 key of the recording to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            logger.info(f"Recording deleted successfully: {s3_key}")
            return True

        except ClientError as e:
            logger.error(f"Failed to delete recording from S3: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting recording: {e}")
            return False

    def get_recording_url(self, s3_key: str) -> str:
        """
        Get public URL for a recording.

        Args:
            s3_key: S3 key of the recording

        Returns:
            S3 URL of the recording
        """
        return f"https://{self.bucket_name}.s3.{config.aws.region}.amazonaws.com/{s3_key}"

    async def generate_presigned_url(
        self,
        s3_key: str,
        expiration: int = 3600
    ) -> Optional[str]:
        """
        Generate a presigned URL for temporary access to a recording.

        Args:
            s3_key: S3 key of the recording
            expiration: URL expiration time in seconds (default: 1 hour)

        Returns:
            Presigned URL or None if failed
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key
                },
                ExpiresIn=expiration
            )
            logger.info(f"Generated presigned URL for: {s3_key}")
            return url

        except ClientError as e:
            logger.error(f"Failed to generate presigned URL: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error generating presigned URL: {e}")
            return None


# Global storage instance
s3_storage = S3Storage()
