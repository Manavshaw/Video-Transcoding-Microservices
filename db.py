import boto3
from utils import get_parameter

dynamodb = boto3.resource("dynamodb", region_name="ap-southeast-2")
table_name = get_parameter("/n12555835/app/dynamo_table")
table = dynamodb.Table(table_name)

def save_metadata(video_id, username, status):
    table.put_item(Item={
        "video_id": video_id,
        "username": username,
        "status": status
    })

def update_metadata(video_id, status, s3_key):
    table.update_item(
        Key={"video_id": video_id},
        UpdateExpression="SET #s = :s, s3_key = :k",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": status, ":k": s3_key}
    )

def get_metadata(video_id):
    response = table.get_item(Key={"video_id": video_id})
    return response.get("Item")
