import subprocess
import uuid
from utils import download_file_from_s3, upload_file_to_s3
from db import update_metadata

def transcode_video(video_id, username):
    input_key = f"raw/{username}/{video_id}.mp4"
    output_key = f"outputs/{username}/{video_id}_out.mp4"

    input_path = f"/tmp/{video_id}.mp4"
    output_path = f"/tmp/{video_id}_out.mp4"

    download_file_from_s3(input_key, input_path)

    # Quick transcoding with ultrafast preset
    cmd = ["ffmpeg", "-i", input_path, "-c:v", "libx264", "-preset", "ultrafast", output_path]
    subprocess.run(cmd, check=True)

    upload_file_to_s3(output_path, output_key)

    update_metadata(video_id, "transcoded", output_key)
    return output_key
