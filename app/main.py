import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.core.cors import setup_cors
from app.db.session import engine
from app.routers import admin_programs as admin_programs_router
from app.routers import admin_tuition as admin_tuition_router
from app.routers import admin_universities as admin_universities_router
from app.routers import health as health_router
from app.routers import programs as programs_router
from app.routers import tuition as tuition_router
from app.routers import universities as universities_router

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await engine.dispose()


app = FastAPI(
    title=settings.SERVICE_NAME,
    lifespan=lifespan,
)

setup_cors(app)

app.include_router(
    universities_router.router, prefix="/universities", tags=["universities"]
)
app.include_router(
    admin_universities_router.router, prefix="/admin/universities", tags=["admin"]
)
app.include_router(programs_router.router, tags=["programs"])
app.include_router(admin_programs_router.router, prefix="/admin", tags=["admin"])
app.include_router(tuition_router.router, tags=["tuition"])
app.include_router(admin_tuition_router.router, prefix="/admin", tags=["admin"])
app.include_router(health_router.router, prefix="/health", tags=["health"])


@app.get("/")
async def root() -> dict:
    return {"service": settings.SERVICE_NAME, "status": "ok"}
