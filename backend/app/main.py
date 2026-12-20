import re
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import Base, engine, get_db, migrate_url_link_types
from app.models import Click, URL, User
from app.routes.analytics import router as analytics_router
from app.routes.auth import router as auth_router
from app.routes.urls import router as urls_router
from app.services.cache import cache_destination, get_cached_destination

app = FastAPI(
    title="LinkLite",
    version="1.0.0",
    description="Scalable URL shortening with click analytics",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(urls_router)
app.include_router(analytics_router)


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    migrate_url_link_types(engine)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "linklite"}


def classify_device(user_agent: str) -> str:
    ua = user_agent.lower()
    if any(token in ua for token in ("bot", "crawler", "spider")):
        return "bot"
    if any(token in ua for token in ("mobile", "android", "iphone")):
        return "mobile"
    if any(token in ua for token in ("tablet", "ipad")):
        return "tablet"
    return "desktop"


@app.get("/{short_code}", include_in_schema=False)
def redirect_short_link(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db),
):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", short_code):
        return JSONResponse(status_code=404, content={"detail": "Short link not found"})

    destination = get_cached_destination(short_code)
    try:
        link = None
        if not destination:
            link = db.scalar(
                select(URL).where(URL.short_code == short_code, URL.is_active.is_(True))
            )
            if not link:
                return JSONResponse(status_code=404, content={"detail": "Short link not found"})
            if link.expires_at and link.expires_at <= datetime.now(timezone.utc):
                return JSONResponse(status_code=410, content={"detail": "This short link has expired"})
            destination = link.original_url
            cache_destination(short_code, destination)
        else:
            link = db.scalar(
                select(URL).where(URL.short_code == short_code, URL.is_active.is_(True))
            )
            if not link:
                return JSONResponse(status_code=404, content={"detail": "Short link not found"})
            if link.expires_at and link.expires_at <= datetime.now(timezone.utc):
                return JSONResponse(status_code=410, content={"detail": "This short link has expired"})

        referrer = request.headers.get("referer")
        if referrer:
            referrer = referrer[:2048]
        click = Click(
            url_id=link.id,
            referrer=referrer,
            device_type=classify_device(request.headers.get("user-agent", "")),
        )
        link.click_count += 1
        db.add(click)
        db.commit()
        return RedirectResponse(url=destination, status_code=302)
    except Exception:
        db.rollback()
        # Analytics failures must not prevent a valid redirect.
        if destination:
            link = db.scalar(
                select(URL).where(URL.short_code == short_code, URL.is_active.is_(True))
            )
            if link:
                return RedirectResponse(url=destination, status_code=302)
        return JSONResponse(status_code=500, content={"detail": "Unable to process redirect"})
