from fastapi import APIRouter
from core.config import settings

from . import auth, admins, users, students, employers

admin_router = APIRouter(prefix=settings.api.v1_admin.admin)

admin_router.include_router(
    auth.router, prefix=settings.api.v1_admin.auth, tags=["Authentication"]
)
admin_router.include_router(
    admins.router,
    prefix=settings.api.v1_admin.admins,
    tags=["Gestion des administrateurs"],
)
admin_router.include_router(
    users.router, prefix=settings.api.v1_admin.users, tags=["Gestion des utilisateurs"]
)
admin_router.include_router(
    students.router,
    prefix=settings.api.v1_admin.students,
    tags=["Gestion des étudiants"],
)
admin_router.include_router(
    employers.router,
    prefix=settings.api.v1_admin.employers,
    tags=["Gestion des tuteurs d’entreprise"],
)
