from contextlib import asynccontextmanager

from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
import uvicorn
from fastapi.security import OAuth2PasswordBearer

from src.core.config import settings

from auth.v1.admin.routes import admin_router
from core.db import db_connector
from init_admin import create_super_admin

router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "ok", "message": "Backend is running"}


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

main_app.include_router(admin_router, prefix=settings.api.v1_base.prefix_v1)
main_app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(
        "main:main_app",
        host=settings.run.host,
        port=settings.run.http_port,
        reload=True,
    )
