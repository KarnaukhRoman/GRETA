from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_users():
    return [{"id": 1, "name": "User 1"}]

@router.get("/{id}")
async def get_user(id: int):
    return {"id": id, "name": f"User {id}"}

@router.post("/")
async def create_user():
    return {"message": "User created"}

@router.put("/{id}")
async def update_user(id: int):
    return {"message": f"User {id} updated"}

@router.delete("/{id}")
async def delete_user(id: int):
    return {"message": f"User {id} deleted"}

@router.patch("/reset-password/{id}")
async def reset_user_password(id: int):
    return {"message": f"User {id} password reset"}

@router.patch("/assign-role/{id}")
async def assign_user_role(id: int):
    return {"message": f"Role assigned to user {id}"}

@router.patch("/disable/{id}")
async def disable_user(id: int):
    return {"message": f"User {id} disabled"}