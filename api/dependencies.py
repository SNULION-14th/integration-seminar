from fastapi import File, Form, UploadFile

from schemas import DashboardItemCreate


def parse_dashboard_form(
    title: str = Form(..., min_length=1, max_length=255),
    description: str | None = Form(None),
    image: UploadFile | None = File(None),
) -> tuple[DashboardItemCreate, UploadFile | None]:
    """Parse a multipart item form into validated fields and an optional image."""
    if image is not None and not image.filename:
        image = None
    return DashboardItemCreate(title=title.strip(), description=description), image
