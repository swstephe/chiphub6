from io import BytesIO
import os

import boto3
from botocore.client import Config

from chiphub_shared.interfaces import Store
from chiphub_shared.project import in_container

BUCKET_NAME = os.getenv("BUCKET_NAME", "chiphub")
SEAWEED_SCHEME = os.getenv("SEAWEED_SCHEME", "http")
SEAWEED_HOST = os.getenv("SEAWEED_HOST", "seaweed" if in_container else "localhost")
SEAWEED_PORT = os.getenv("SEAWEED_PORT", "8333")
SEAWEED_ENDPOINT = os.getenv("SEAWEED_ENDPOINT", f"{SEAWEED_SCHEME}://{SEAWEED_HOST}:{SEAWEED_PORT}")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "any")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "any")

s3_client = boto3.client(
    "s3",
    endpoint_url=SEAWEED_ENDPOINT,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    config=Config(signature_version="s3v4"),
)


class SeaweedAdapter(Store):
    def get(self, path: str, local_path: str):
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        s3_client.download_file(
            Bucket=BUCKET_NAME,
            Key=path,
            Filename=local_path,
        )

    def list_files(self, path: str) -> list[str]:
        response = s3_client.list_objects_v2(
            Bucket=BUCKET_NAME,
            Prefix=path,
        )
        if "Contents" in response:
            return list(os.path.basename(str(obj["Key"])) for obj in response["Contents"])
        raise FileNotFoundError(f"Path {path} does not exist")

    def put(self, local_path: str, path: str):
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"Local path {local_path} does not exist")
        s3_client.upload_file(
            Filename=local_path,
            Bucket=BUCKET_NAME,
            Key=path,
        )

    def put_str(self, data: str, path: str):
        s3_client.upload_fileobj(
            Fileobj=BytesIO(data.encode("utf-8")),
            Bucket=BUCKET_NAME,
            Key=path,
        )
