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
    try:
        s3_client.head_bucket(Bucket=settings.SEAWEED_BUCKET_NAME)
    except ClientError:
        s3_client.create_bucket(Bucket=settings.SEAWEED_BUCKET_NAME)


class SeaweedAdapter(Store):
    def delete(self, path: str):
        s3_client.delete_object(Bucket=settings.SEAWEED_BUCKET_NAME, Key=path)

    def get(self, path: str, local_path: str):
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        s3_client.download_file(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
            Filename=local_path,
        )

    def get_bytes(self, path: str) -> bytes:
        obj = s3_client.get_object(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
        )
        return obj["Body"].read()

    def get_str(self, path: str, encoding: str = "utf-8") -> str:
        return self.get_bytes(path).decode(encoding)

    def list_files(self, path: str) -> list[str]:
        response = s3_client.list_objects_v2(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Prefix=path,
        )
        if "Contents" in response:
            return list(os.path.basename(str(obj["Key"])) for obj in response["Contents"])
        raise FileNotFoundError(f"Path {path} not found")

    def put(self, local_path: str, path: str):
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"Local path {local_path} not found")
        s3_client.upload_file(
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
            Filename=local_path,
        )

    def put_bytes(self, data: bytes, path: str):
        s3_client.upload_fileobj(
            Fileobj=BytesIO(data),
            Bucket=settings.SEAWEED_BUCKET_NAME,
            Key=path,
        )

    def put_str(self, data: str, path: str, encoding: str = "utf-8"):
        self.put_bytes(data.encode(encoding), path)
