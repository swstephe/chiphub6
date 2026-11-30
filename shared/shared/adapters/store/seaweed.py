"""Object store adapter for SeaweedFS, through its S3-compatible API."""

from io import BytesIO
import os

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError

from django.conf import settings

from shared.interfaces import Store

s3_client = boto3.client(
    "s3",
    endpoint_url=settings.SEAWEED_ENDPOINT,
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    config=Config(signature_version="s3v4"),
)

def ensure_bucket():
    """Create the configured bucket if it does not exist yet."""
    try:
        s3_client.head_bucket(Bucket=settings.SEAWEED_BUCKET_NAME)
    except ClientError:
        s3_client.create_bucket(Bucket=settings.SEAWEED_BUCKET_NAME)


class SeaweedAdapter(Store):
    """``Store`` kept in the SeaweedFS bucket ``settings.SEAWEED_BUCKET_NAME``."""

    def delete(self, path: str):
        """Remove the object at ``path``; a missing object is not an error."""
        s3_client.delete_object(Bucket=settings.SEAWEED_BUCKET_NAME, Key=path)

    def get(self, path: str, local_path: str):
        """Download the object at ``path`` to ``local_path``, creating its directory."""
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        s3_client.download_file(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
            Filename=local_path,
        )

    def get_bytes(self, path: str) -> bytes:
        """Return the content of the object at ``path``."""
        obj = s3_client.get_object(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
        )
        return obj["Body"].read()

    def get_str(self, path: str, encoding: str = "utf-8") -> str:
        """Return the content of the object at ``path`` as text."""
        return self.get_bytes(path).decode(encoding)

    def list_files(self, path: str) -> list[str]:
        """Return the file names under ``path``; ``FileNotFoundError`` if there are none."""
        response = s3_client.list_objects_v2(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Prefix=path,
        )
        if "Contents" in response:
            return list(os.path.basename(str(obj["Key"])) for obj in response["Contents"])
        raise FileNotFoundError(f"Path {path} not found")

    def put(self, local_path: str, path: str):
        """Upload the file ``local_path`` to ``path``; ``FileNotFoundError`` if it is missing."""
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"Local path {local_path} not found")
        s3_client.upload_file(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
            Filename=local_path,
        )

    def put_bytes(self, data: bytes, path: str):
        """Store ``data`` at ``path``."""
        s3_client.upload_fileobj(
            Fileobj=BytesIO(data),
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
        )

    def put_str(self, data: str, path: str, encoding: str = "utf-8"):
        """Store the text ``data`` at ``path``."""
        self.put_bytes(data.encode(encoding), path)
