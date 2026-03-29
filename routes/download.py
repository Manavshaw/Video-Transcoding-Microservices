from fastapi import APIRouter, Depends, HTTPException
import boto3
from security import verify_token
from utils import get_parameter

router = APIRouter()

s3 = boto3.client("s3", region_name="ap-southeast-2")
dynamodb = boto3.resource("dynamodb", region_name="ap-southeast-2")

BUCKET = get_parameter("/n12555835/app/s3_bucket")
TABLE_NAME = get_parameter("/n12555835/app/dynamo_table")
table = dynamodb.Table(TABLE_NAME)


@router.get("/download/{video_id}")
def download_video(video_id: str, user=Depends(verify_token)):
    try:
        resp = table.get_item(Key={"video_id": video_id})
        if "Item" not in resp:
            raise HTTPException(status_code=404, detail="Video not found")

        item = resp["Item"]
        if item["owner"] != user["username"]:
            raise HTTPException(status_code=403, detail="Not your video")

        if "output_key" not in item:
            raise HTTPException(status_code=400, detail="Video not transcoded yet")

        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": BUCKET, "Key": item["output_key"]},
            ExpiresIn=3600
        )

        return {"download_url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
