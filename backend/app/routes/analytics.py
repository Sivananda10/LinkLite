from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.url import URL
from app.models.user import User
from app.routes.auth import get_current_user
from app.schemas.url import AnalyticsResponse
from app.services.analytics import daily_clicks

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/{url_id}", response_model=AnalyticsResponse)
def get_analytics(
    url_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = db.scalar(
        select(URL).where(URL.id == url_id, URL.user_id == user.id, URL.is_active.is_(True))
    )
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    return AnalyticsResponse(
        url_id=link.id,
        short_code=link.short_code,
        original_url=link.original_url,
        total_clicks=link.click_count,
        created_at=link.created_at,
        points=daily_clicks(db, link.id),
    )
