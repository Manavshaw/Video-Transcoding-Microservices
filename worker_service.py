import os, json, time, subprocess, tempfile
import boto3

REGION = os.getenv("AWS_REGION", "ap-southeast-2")
SQS_URL = os.getenv("SQS_URL")

ssm = boto3.client("ssm", region_name=REGION)
s3 = boto3.client("s3", region_name=REGION)
sqs = boto3.client("sqs", region_name=REGION)
ddb = boto3.resource("dynamodb", region_name=REGION)

TABLE_NAME = ssm.get_parameter(Name="/n12555835/app/dynamo_table")["Parameter"]["Value"]
BUCKET = ssm.get_parameter(Name="/n12555835/app/s3_bucket")["Parameter"]["Value"]
table = ddb.Table(TABLE_NAME)

def process_message(msg):
    body = json.loads(msg["Body"])
    video_id = body["video_id"]
    owner = body["owner"]

    print(f"Processing {video_id} for {owner}")

    resp = table.get_item(Key={"video_id": video_id})
    item = resp.get("Item", {})
    input_key = item["s3_key"]
    output_key = f"outputs/{owner}/{video_id}_out.mp4"

    with tempfile.TemporaryDirectory() as tmp:
        in_path = os.path.join(tmp, "input.mp4")
        out_path = os.path.join(tmp, "output.mp4")

        s3.download_file(BUCKET, input_key, in_path)
        subprocess.run(["ffmpeg", "-y", "-i", in_path, "-c:v", "libx264", "-preset", "ultrafast", out_path], check=True)
        s3.upload_file(out_path, BUCKET, output_key)

    table.update_item(
        Key={"video_id": video_id},
        UpdateExpression="SET #s=:s, output_key=:o",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": "transcoded", ":o": output_key}
    )
    print(f"Done {video_id}")

def run_worker():
    if not SQS_URL:
        raise RuntimeError("SQS_URL not set")
    print("Worker running, polling queue...")
    while True:
        resp = sqs.receive_message(QueueUrl=SQS_URL, MaxNumberOfMessages=1, WaitTimeSeconds=20)
        for msg in resp.get("Messages", []):
            try:
                process_message(msg)
                sqs.delete_message(QueueUrl=SQS_URL, ReceiptHandle=msg["ReceiptHandle"])
            except Exception as e:
                print("Error processing message:", e)
        time.sleep(2)

if __name__ == "__main__":
    run_worker()