import math
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import get_db
from app.models.click import Click
from app.models.url import URL
from app.models.user import User
from app.routes.auth import get_current_user
from app.schemas.url import URLListResponse, URLResponse, ShortenRequest
from app.services.cache import invalidate_destination
from app.services.shortener import (
    generate_short_code,
    normalize_and_validate_url,
    validate_custom_alias,
)

router = APIRouter(prefix="/api", tags=["links"])


def public_url(code: str) -> str:
    return f"{settings.public_base_url.rstrip('/')}/{code}"


def to_response(link: URL) -> URLResponse:
    return URLResponse(
        id=link.id,
        original_url=link.original_url,
        short_code=link.short_code,
        short_url=public_url(link.short_code),
        is_custom=link.is_custom,
        click_count=link.click_count,
        created_at=link.created_at,
    )


@router.post("/shorten", response_model=URLResponse)
def shorten(
    payload: ShortenRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        destination = normalize_and_validate_url(payload.original_url)
        custom_alias = validate_custom_alias(payload.custom_alias)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    existing = db.scalar(
        select(URL).where(
            URL.user_id == user.id,
            URL.normalized_url == destination,
            URL.is_custom.is_(custom_alias is not None),
            URL.is_active.is_(True),
        )
    )
    if existing:
        if custom_alias and custom_alias != existing.short_code:
            raise HTTPException(
                status_code=409,
                detail=f"This destination already has the short link /{existing.short_code}",
            )
        return to_response(existing)

    attempts = 1 if custom_alias else 10
    for _ in range(attempts):
        link = URL(
            user_id=user.id,
            original_url=destination,
            normalized_url=destination,
            short_code=custom_alias or generate_short_code(),
            is_custom=custom_alias is not None,
        )
        db.add(link)
        try:
            db.commit()
            db.refresh(link)
            return to_response(link)
        except IntegrityError:
            db.rollback()
            if custom_alias:
                taken = db.scalar(select(URL).where(URL.short_code == custom_alias))
                if taken:
                    raise HTTPException(
                        status_code=409,
                        detail="That exact custom link name is already in use",
                    )
                existing = db.scalar(
                    select(URL).where(
                        URL.user_id == user.id,
                        URL.normalized_url == destination,
                        URL.is_custom.is_(True),
                        URL.is_active.is_(True),
                    )
                )
                if existing:
                    if existing.short_code == custom_alias:
                        return to_response(existing)
                    raise HTTPException(
                        status_code=409,
                        detail=f"This destination already has the short link /{existing.short_code}",
                    )
            else:
                existing = db.scalar(
                    select(URL).where(
                        URL.user_id == user.id,
                        URL.normalized_url == destination,
                        URL.is_custom.is_(False),
                        URL.is_active.is_(True),
                    )
                )
                if existing:
                    return to_response(existing)
    raise HTTPException(status_code=409, detail="Could not generate a unique short code")


@router.get("/urls", response_model=URLListResponse)
def list_urls(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    link_type: Literal["generated", "custom"] | None = Query(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    filters = [URL.user_id == user.id, URL.is_active.is_(True)]
    if link_type is not None:
        filters.append(URL.is_custom.is_(link_type == "custom"))

    count = db.scalar(select(func.count(URL.id)).where(*filters)) or 0
    total_clicks = db.scalar(
        select(func.coalesce(func.sum(URL.click_count), 0)).where(*filters)
    ) or 0
    links = db.scalars(
        select(URL)
        .where(*filters)
        .order_by(URL.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return URLListResponse(
        items=[to_response(link) for link in links],
        total=count,
        total_clicks=total_clicks,
        page=page,
        page_size=page_size,
        pages=math.ceil(count / page_size) if count else 0,
    )


@router.get("/urls/{url_id}", response_model=URLResponse)
def get_url(
    url_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = db.scalar(
        select(URL).where(URL.id == url_id, URL.user_id == user.id, URL.is_active.is_(True))
    )
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    return to_response(link)


@router.delete("/urls/{url_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_url(
    url_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = db.scalar(
        select(URL).where(URL.id == url_id, URL.user_id == user.id, URL.is_active.is_(True))
    )
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    invalidate_destination(link.short_code)
    db.delete(link)
    db.commit()
