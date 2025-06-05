from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
import uvicorn
from src.core.config import settings


# from src.routes.about_routes import router as about_routes
# from src.routes.project_routes import router as project_routers
# from src.auth.routes import auth_router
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
)

main_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # заміни на адресу свого фронтенду
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# main_app.include_router(auth_router, prefix=settings.api.prefix, tags=['Authentication'])
# app.include_router(about_routes, prefix='/api', tags=['About Me'])
# app.include_router(project_routers, prefix='/api', tags=['Projects'])


if __name__ == "__main__":
    uvicorn.run(
        "main:main_app",
        host=settings.run.host,
        port=settings.run.http_port,
        reload=True
    )