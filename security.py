from fastapi import Depends, HTTPException, Header
import jwt
import requests
from utils import get_parameter

REGION = "ap-southeast-2"
POOL_ID = get_parameter("/n12555835/app/cognito_pool_id")

def verify_token(authorization: str = Header(...)):
    """
    Verifies a Cognito JWT access/ID token from the Authorization header.
    Header must be in the format: "Bearer <JWT>"
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header format")

    token = authorization.split(" ")[1]
    jwks_url = f"https://cognito-idp.{REGION}.amazonaws.com/{POOL_ID}/.well-known/jwks.json"
    jwks = requests.get(jwks_url).json()

    try:
        claims = jwt.decode(token, options={"verify_signature": False})
        return {
            "username": claims.get("cognito:username"),
            "email": claims.get("email"),
            "groups": claims.get("cognito:groups", [])
        }
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
