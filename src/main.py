from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
import uvicorn
from src.core.config import settings

from src.auth.v1.admin.routes.auth import router as auth_admin_routers
from src.auth.v1.admin.routes.admins import router as admin_admins_routers
from src.auth.v1.admin.routes.users import router as admin_users_routers
from src.auth.v1.admin.routes.students import router as admin_students_routers
from src.core.models import db_connector
from src.core.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # StratUp application

    yield
    # ShotDown application
    print("dispose engine")
    await db_connector.dispose()


main_app = FastAPI(
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
    title="GRETA",
)

main_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # заміни на адресу свого фронтенду
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
main_app.include_router(auth_admin_routers, prefix=settings.api.admin_auth_prefix, tags=['Authentication'])
main_app.include_router(admin_admins_routers, prefix=settings.api.admin_admins_prefix, tags=['Gestion des administrateurs'])
main_app.include_router(admin_users_routers, prefix=settings.api.admin_users_prefix, tags=['Gestion des utilisateurs'])
main_app.include_router(admin_students_routers, prefix=settings.api.admin_students_prefix, tags=['Gestion des étudiants'])


if __name__ == "__main__":
    uvicorn.run(
        "main:main_app",
        host=settings.run.host,
        port=settings.run.http_port,
        reload=True
    )