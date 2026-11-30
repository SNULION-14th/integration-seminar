from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DashboardItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None


class DashboardItemResponse(DashboardItemCreate):
    id: int
    created_at: datetime
    image_path: str | None = None

    model_config = ConfigDict(from_attributes=True)


class SearchResults(BaseModel):
    results: list[DashboardItemResponse]
