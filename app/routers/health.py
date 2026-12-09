import logging

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.db.minio import client
from app.db.session import SessionDep

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/live")
async def live() -> dict:
    return {"status": "ok"}


@router.get("/ready")
async def ready(session: SessionDep) -> dict:
    try:
        await session.execute(text("SELECT 1"))
    except Exception:
        logger.exception("postgres check failed")
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "postgres unavailable")
    try:
        await run_in_threadpool(client.bucket_exists, settings.MINIO_BUCKET)
    except Exception:
        logger.exception("minio check failed")
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "minio unavailable")
    return {"status": "ready"}
