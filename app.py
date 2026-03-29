from fastapi import FastAPI, Depends
from routes import auth, upload, transcode, download, admin
from security import verify_token

app = FastAPI(title="Video Transcoder API - A3")

# ✅ ECS/ALB health check route
@app.get("/healthz")
def healthz():
    return {"ok": True}

# ✅ Protected route (checks Cognito JWT)
@app.get("/protected")
def protected_route(user=Depends(verify_token)):
    return {"message": f"Hello {user['username']} - you are authenticated!"}

# ✅ Auth routes
app.include_router(auth.router, prefix="/auth", tags=["auth"])

# ✅ Video routes
app.include_router(upload.router, prefix="/videos", tags=["videos"])
app.include_router(transcode.router, prefix="/videos", tags=["videos"])
app.include_router(download.router, prefix="/videos", tags=["videos"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
