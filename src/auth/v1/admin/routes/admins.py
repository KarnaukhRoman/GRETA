from fastapi import APIRouter, Depends, HTTPException, status

router = APIRouter()

@router.get("/all")
async def list_admins():
    return [{"id": 1, "name": "Admin 1"}]

@router.post("/")
async def create_admin():
    return {"message": "Admin created"}

@router.put("/{id}")
async def update_admin(id: int):
    return {"message": f"Admin {id} updated"}

@router.patch("/disable/{id}")
async def disable_admin(id: int):
    return {"message": f"Admin {id} disabled"}

@router.delete("/{id}")
async def delete_admin(id: int):
    return {"message": f"Admin {id} deleted"}

@router.get("/me")
async def get_current_admin():
    return {"id": 1, "name": "Current Admin"}