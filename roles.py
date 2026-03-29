from fastapi import Depends, HTTPException
from security import verify_token

def require_admin(user=Depends(verify_token)):
    if "admin" not in user["groups"]:
        raise HTTPException(status_code=403, detail="Admins only")
    return user

def require_user(user=Depends(verify_token)):
    if "user" not in user["groups"] and "admin" not in user["groups"]:
        raise HTTPException(status_code=403, detail="Users only")
    return user
