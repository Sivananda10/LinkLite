from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ShortenRequest(BaseModel):
    original_url: str
    custom_alias: str | None = Field(default=None, max_length=32)


class URLResponse(BaseModel):
    id: str
    original_url: str
    short_code: str
    short_url: str
    is_custom: bool
    click_count: int
    created_at: datetime


class URLListResponse(BaseModel):
    items: list[URLResponse]
    total: int
    total_clicks: int
    page: int
    page_size: int
    pages: int


class AnalyticsPoint(BaseModel):
    date: str
    clicks: int


class AnalyticsResponse(BaseModel):
    url_id: str
    short_code: str
    original_url: str
    total_clicks: int
    created_at: datetime
    points: list[AnalyticsPoint]
