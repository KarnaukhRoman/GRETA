from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_students():
    return [{"id": 1, "name": "Student 1"}]

@router.get("/{id}")
async def get_student(id: int):
    return {"id": id, "name": f"Student {id}"}

@router.post("/")
async def create_student():
    return {"message": "Student created"}

@router.put("/{id}")
async def update_student(id: int):
    return {"message": f"Student {id} updated"}

@router.delete("/{id}")
async def delete_student(id: int):
    return {"message": f"Student {id} deleted"}

@router.patch("/disable/{id}")
async def disable_student(id: int):
    return {"message": f"Student {id} disabled"}

@router.patch("/reset-password/{id}")
async def reset_student_password(id: int):
    return {"message": f"Student {id} password reset"}