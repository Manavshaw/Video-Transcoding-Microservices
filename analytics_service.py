from fastapi import FastAPI
import boto3

app = FastAPI(title="Analytics Service")

dynamodb = boto3.resource("dynamodb", region_name="ap-southeast-2")
table = dynamodb.Table("n12555835-video-metadata")

@app.get("/analytics/summary")
def summary():
    data = table.scan().get("Items", [])
    total = len(data)
    transcoded = len([x for x in data if x.get("status") == "transcoded"])
    return {"total_videos": total, "transcoded_videos": transcoded}