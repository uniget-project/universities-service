import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import event
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.cors import setup_cors
from app.db.minio import ensure_bucket
from app.db.redis import close_redis
from app.db.session import engine
from app.repositories.catalog_events import record_catalog_events
from app.routers import admin_admission_stats as admin_admission_stats_router
from app.routers import admin_deadlines as admin_deadlines_router
from app.routers import admin_exam_requirements as admin_exam_requirements_router
from app.routers import admin_exchange_rates as admin_exchange_rates_router
from app.routers import admin_media as admin_media_router
from app.routers import admin_other_requirements as admin_other_requirements_router
from app.routers import admin_programs as admin_programs_router
from app.routers import admin_scholarships as admin_scholarships_router
from app.routers import admin_tuition as admin_tuition_router
from app.routers import admin_universities as admin_universities_router
from app.routers import admission_stats as admission_stats_router
from app.routers import deadlines as deadlines_router
from app.routers import exam_requirements as exam_requirements_router
from app.routers import favorites as favorites_router
from app.routers import health as health_router
from app.routers import match as match_router
from app.routers import media as media_router
from app.routers import other_requirements as other_requirements_router
from app.routers import programs as programs_router
from app.routers import scholarships as scholarships_router
from app.routers import tuition as tuition_router
from app.routers import universities as universities_router

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

event.listen(Session, "before_flush", record_catalog_events)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await run_in_threadpool(ensure_bucket)

    yield

    await engine.dispose()
    await close_redis()


app = FastAPI(
    title=settings.SERVICE_NAME,
    lifespan=lifespan,
)

setup_cors(app)

app.include_router(match_router.router, prefix="/universities", tags=["match"])
app.include_router(favorites_router.router, prefix="/universities", tags=["favorites"])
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
app.include_router(exam_requirements_router.router, tags=["exam requirements"])
app.include_router(
    admin_exam_requirements_router.router, prefix="/admin", tags=["admin"]
)
app.include_router(deadlines_router.router, tags=["deadlines"])
app.include_router(admin_deadlines_router.router, prefix="/admin", tags=["admin"])
app.include_router(scholarships_router.router, tags=["scholarships"])
app.include_router(admin_scholarships_router.router, prefix="/admin", tags=["admin"])
app.include_router(admission_stats_router.router, tags=["admission stats"])
app.include_router(admin_admission_stats_router.router, prefix="/admin", tags=["admin"])
app.include_router(other_requirements_router.router, tags=["other requirements"])
app.include_router(
    admin_other_requirements_router.router, prefix="/admin", tags=["admin"]
)
app.include_router(admin_exchange_rates_router.router, prefix="/admin", tags=["admin"])
app.include_router(media_router.router, tags=["media"])
app.include_router(admin_media_router.router, prefix="/admin", tags=["admin"])
app.include_router(health_router.router, prefix="/health", tags=["health"])


@app.get("/")
async def root() -> dict:
    return {"service": settings.SERVICE_NAME, "status": "ok"}
