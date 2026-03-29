from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
import uuid
from utils import upload_file_to_s3, generate_presigned_url
from processing import transcode_video
from db import save_metadata, get_metadata
from security import verify_token

router = APIRouter()

@router.post("/upload")
async def upload_video(file: UploadFile = File(...), user=Depends(verify_token)):
    video_id = str(uuid.uuid4())
    key = f"raw/{user['username']}/{video_id}.mp4"
    upload_file_to_s3(file, key)

    # Save metadata
    save_metadata(video_id, user['username'], "uploaded")
    return {"video_id": video_id, "s3_key": key}

@router.post("/transcode/{video_id}")
def transcode(video_id: str, user=Depends(verify_token)):
    output_key = transcode_video(video_id, user['username'])
    return {"output_s3_key": output_key}

@router.get("/{video_id}")
def get_video(video_id: str, user=Depends(verify_token)):
    metadata = get_metadata(video_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Video not found")

    url = generate_presigned_url(metadata['s3_key'])
    return {"metadata": metadata, "download_url": url}
