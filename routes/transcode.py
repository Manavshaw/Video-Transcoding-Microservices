from fastapi import APIRouter, Depends, HTTPException
import boto3
from security import verify_token
from utils import get_parameter, enqueue_job

router = APIRouter()

REGION = "ap-southeast-2"
dynamodb = boto3.resource("dynamodb", region_name=REGION)
TABLE_NAME = get_parameter("/n12555835/app/dynamo_table")
table = dynamodb.Table(TABLE_NAME)

@router.post("/transcode/{video_id}")
def transcode_video(video_id: str, user=Depends(verify_token)):
    try:
        resp = table.get_item(Key={"video_id": video_id})
        if "Item" not in resp:
            raise HTTPException(status_code=404, detail="Video not found")

        item = resp["Item"]
        if item["owner"] != user["username"]:
            raise HTTPException(status_code=403, detail="Not your video")

        # ✅ Queue processing job instead of local ffmpeg
        enqueue_job(video_id, user["username"])
        return {"message": "Transcode job queued", "video_id": video_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))