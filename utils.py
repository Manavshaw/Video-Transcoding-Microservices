import boto3
import os
import json
from botocore.exceptions import ClientError

ssm = boto3.client("ssm", region_name="ap-southeast-2")
s3 = boto3.client("s3", region_name="ap-southeast-2")
sqs = boto3.client("sqs", region_name="ap-southeast-2")
secrets = boto3.client("secretsmanager", region_name="ap-southeast-2")

def get_parameter(name):
    return ssm.get_parameter(Name=name)["Parameter"]["Value"]

def get_secret(name):
    return secrets.get_secret_value(SecretId=name)["SecretString"]

def upload_file_to_s3(file, key):
    bucket = get_parameter("/n12555835/app/s3_bucket")
    s3.upload_fileobj(file.file, bucket, key)

def download_file_from_s3(key, path):
    bucket = get_parameter("/n12555835/app/s3_bucket")
    s3.download_file(bucket, key, path)

def generate_presigned_url(key, expires=3600):
    bucket = get_parameter("/n12555835/app/s3_bucket")
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=expires)

def enqueue_job(video_id: str, owner: str):
    """Send a processing job message to SQS for async transcoding"""
    queue_url = os.getenv("SQS_URL")
    if not queue_url:
        raise RuntimeError("SQS_URL not set in environment variables")

    message = json.dumps({"video_id": video_id, "owner": owner})
    sqs.send_message(
        QueueUrl=queue_url,
        MessageBody=message
    )

