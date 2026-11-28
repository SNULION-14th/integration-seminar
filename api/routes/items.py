import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select

if __package__ == "api.routes":
    from ..database import AsyncSessionLocal
    from ..dependencies import parse_dashboard_form
    from ..models import DashboardItem
    from ..schemas import DashboardItemCreate, DashboardItemResponse
else:  # Support top-level imports from api/ and the Docker image.
    from database import AsyncSessionLocal
    from dependencies import parse_dashboard_form
    from models import DashboardItem
    from schemas import DashboardItemCreate, DashboardItemResponse

router = APIRouter()
UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"


@router.get("/", response_model=list[DashboardItemResponse])
async def list_items():
    """MySQL에서 게시글 전체를 최신순으로 조회한다."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(DashboardItem).order_by(
                DashboardItem.created_at.desc(), DashboardItem.id.desc()
            )
        )
        return result.scalars().all()


@router.post("/", response_model=DashboardItemResponse, status_code=201)
async def create_item(
    request: Request,
    payload_and_image: tuple[DashboardItemCreate, UploadFile | None] = Depends(
        parse_dashboard_form
    ),
):
    """새로운 게시글을 MySQL에 저장하고 Elasticsearch에 색인한다."""
    payload, image = payload_and_image
    now_utc = datetime.now(timezone.utc)
    saved_path = None

    if image is not None and image.filename:
        extension = Path(image.filename).suffix
        filename = f"{uuid.uuid4().hex}{extension}"
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        destination = UPLOAD_DIR / filename
        await save_upload_file(image, destination)
        saved_path = f"uploads/{filename}"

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

        request.app.state.search.index_item(
            db_item.id,
            {
                "title": db_item.title,
                "description": db_item.description,
                "image_path": db_item.image_path,
                "created_at": now_utc.isoformat(),
            },
        )
        return db_item


async def save_upload_file(upload_file: UploadFile, destination: Path) -> None:
    """업로드된 이미지를 API의 uploads 디렉터리에 저장한다."""
    try:

        def write_file():
            with destination.open("wb") as output:
                shutil.copyfileobj(upload_file.file, output)

        await run_in_threadpool(write_file)
    finally:
        await upload_file.close()
