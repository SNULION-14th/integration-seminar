import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from database import AsyncSessionLocal
from dependencies import parse_dashboard_form
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from models import DashboardItem
from schemas import DashboardItemCreate, DashboardItemResponse
from sqlalchemy import select

router = APIRouter()
UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
MAX_IMAGE_SIZE = 10 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}


@router.get("/", response_model=list[DashboardItemResponse])
async def list_items():
    """Return all persisted items, newest first."""
    async with AsyncSessionLocal() as session:
        rows = await session.scalars(
            select(DashboardItem).order_by(
                DashboardItem.created_at.desc(), DashboardItem.id.desc()
            )
        )
        return list(rows.all())


@router.post("/", response_model=DashboardItemResponse, status_code=201)
async def create_item(
    request: Request,
    payload_and_image: tuple[DashboardItemCreate, UploadFile | None] = Depends(
        parse_dashboard_form
    ),
):
    """Create a dashboard item and index it for search."""
    payload, image = payload_and_image
    saved_path = None

    if image is not None:
        if image.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=415, detail="지원하지 않는 이미지 형식입니다.")
        content = await image.read(MAX_IMAGE_SIZE + 1)
        if len(content) > MAX_IMAGE_SIZE:
            raise HTTPException(status_code=413, detail="이미지는 10MB 이하여야 합니다.")
        suffix = Path(image.filename or "").suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
            suffix = ".jpg" if image.content_type == "image/jpeg" else ".png"
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"{uuid.uuid4().hex}{suffix}"
        destination = UPLOAD_DIR / filename
        await run_in_threadpool(destination.write_bytes, content)
        saved_path = f"/uploads/{filename}"
        await image.close()

    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    try:
        async with AsyncSessionLocal() as session:
            db_item = DashboardItem(
                title=payload.title,
                description=payload.description,
                image_path=saved_path,
                created_at=now_utc,
            )
            session.add(db_item)
            await session.commit()
            await session.refresh(db_item)
    except Exception:
        if saved_path:
            (UPLOAD_DIR / Path(saved_path).name).unlink(missing_ok=True)
        raise

    document = {
        "title": db_item.title,
        "description": db_item.description,
        "image_path": db_item.image_path,
        "created_at": db_item.created_at.isoformat(),
    }
    try:
        await run_in_threadpool(request.app.state.search.index_item, db_item.id, document)
    except Exception:
        # Keep the stored item; the DB remains the source of truth if search is unavailable.
        pass

    return DashboardItemResponse.model_validate(db_item)
