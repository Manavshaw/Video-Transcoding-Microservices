from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
import boto3, uuid, os
from security import verify_token
from utils import get_parameter, enqueue_job

router = APIRouter()

REGION = "ap-southeast-2"
s3 = boto3.client("s3", region_name=REGION)
dynamodb = boto3.resource("dynamodb", region_name=REGION)

BUCKET = get_parameter("/n12555835/app/s3_bucket")
TABLE_NAME = get_parameter("/n12555835/app/dynamo_table")
table = dynamodb.Table(TABLE_NAME)

@router.post("/upload")
async def upload_video(file: UploadFile = File(...), user=Depends(verify_token)):
    try:
        video_id = str(uuid.uuid4())
        key = f"raw/{user['username']}/{video_id}.mp4"

        s3.upload_fileobj(file.file, BUCKET, key)

        table.put_item(Item={
            "video_id": video_id,
            "owner": user["username"],
            "status": "uploaded",
            "s3_key": key
        })

        # ✅ Send job to SQS for async processing
        enqueue_job(video_id, user["username"])

        return {"message": "Upload successful, transcoding job queued", "video_id": video_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
