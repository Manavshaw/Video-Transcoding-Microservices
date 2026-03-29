import boto3
import os
import hmac
import hashlib
import base64
from fastapi import APIRouter, HTTPException
from botocore.exceptions import ClientError
from utils import get_secret

router = APIRouter()

COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
COGNITO_CLIENT_SECRET = get_secret("n12555835-client_secret")
cognito = boto3.client("cognito-idp", region_name="ap-southeast-2")

# --- Helper: Generate secret hash ---
def _get_secret_hash(username: str) -> str:
    message = username + COGNITO_CLIENT_ID
    dig = hmac.new(
        str(COGNITO_CLIENT_SECRET).encode("utf-8"),
        msg=message.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).digest()
    return base64.b64encode(dig).decode()

# --- Signup ---
@router.post("/signup")
def signup(username: str, password: str, email: str):
    try:
        response = cognito.sign_up(
            ClientId=COGNITO_CLIENT_ID,
            SecretHash=_get_secret_hash(username),
            Username=username,
            Password=password,
            UserAttributes=[{"Name": "email", "Value": email}],
        )
        return {"message": "User registered successfully. Please confirm email.", "response": response}
    except ClientError as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- Confirm Signup ---
@router.post("/confirm")
def confirm(username: str, code: str):
    try:
        cognito.confirm_sign_up(
            ClientId=COGNITO_CLIENT_ID,
            SecretHash=_get_secret_hash(username),
            Username=username,
            ConfirmationCode=code,
        )
        return {"message": "User confirmed successfully."}
    except ClientError as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- Login ---
@router.post("/login")
def login(username: str, password: str):
    try:
        response = cognito.initiate_auth(
            ClientId=COGNITO_CLIENT_ID,
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={
                "USERNAME": username,
                "PASSWORD": password,
                "SECRET_HASH": _get_secret_hash(username),
            },
        )
        return {
            "access_token": response["AuthenticationResult"]["AccessToken"],
            "id_token": response["AuthenticationResult"]["IdToken"],
            "refresh_token": response["AuthenticationResult"]["RefreshToken"],
        }
    except ClientError as e:
        raise HTTPException(status_code=400, detail=str(e))
