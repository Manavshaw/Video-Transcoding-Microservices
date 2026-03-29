from fastapi import APIRouter, Depends
import boto3
from roles import require_admin
from utils import get_parameter

router = APIRouter()

dynamodb = boto3.resource("dynamodb", region_name="ap-southeast-2")
TABLE_NAME = get_parameter("/n12555835/app/dynamo_table")
table = dynamodb.Table(TABLE_NAME)

s3 = boto3.client("s3", region_name="ap-southeast-2")
BUCKET = get_parameter("/n12555835/app/s3_bucket")

@router.get("/videos/all")
def list_all_videos(user=Depends(require_admin)):
    """Admin: list ALL videos in DynamoDB"""
    resp = table.scan()
    return resp.get("Items", [])

@router.delete("/videos/{video_id}")
def delete_video(video_id: str, user=Depends(require_admin)):
    """Admin: delete a video from DynamoDB + S3"""
    # get video metadata
    resp = table.get_item(Key={"video_id": video_id})
    if "Item" not in resp:
        return {"error": "Video not found"}
    item = resp["Item"]

    # delete from S3
    if "s3_key" in item:
        s3.delete_object(Bucket=BUCKET, Key=item["s3_key"])
    if "output_key" in item:
        s3.delete_object(Bucket=BUCKET, Key=item["output_key"])

    # delete from DynamoDB
    table.delete_item(Key={"video_id": video_id})

    return {"message": f"Video {video_id} deleted"}
