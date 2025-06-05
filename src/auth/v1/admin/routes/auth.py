from fastapi import APIRouter

router = APIRouter()

@router.post("/login")
async def login():
    return {"access_token": "token", "refresh_token": "refresh"}

@router.post("/refresh")
async def refresh_token():
    return {"access_token": "new_token"}

@router.post("/logout")
async def logout():
    return {"message": "Logged out"}

@router.get("/me")
async def get_current_admin():
    return {"id": 1, "name": "Current Admin"}