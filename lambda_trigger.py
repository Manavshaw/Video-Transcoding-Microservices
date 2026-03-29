import json, boto3

sqs = boto3.client("sqs", region_name="ap-southeast-2")
QUEUE_URL = "https://sqs.ap-southeast-2.amazonaws.com/901444280953/n12555835-a3-queue"

def lambda_handler(event, context):
    for record in event["Records"]:
        s3_info = record["s3"]["object"]["key"]
        username = s3_info.split("/")[1]
        video_id = s3_info.split("/")[-1].replace(".mp4", "")
        msg = {"video_id": video_id, "username": username, "s3_key": s3_info}
        sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps(msg))
    return {"statusCode": 200, "body": "Message sent to SQS"}