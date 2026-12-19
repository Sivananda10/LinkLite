from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.click import Click


def daily_clicks(db: Session, url_id: str, days: int = 30) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days - 1)
    cutoff = cutoff.replace(hour=0, minute=0, second=0, microsecond=0)
    clicks = db.scalars(
        select(Click).where(Click.url_id == url_id, Click.clicked_at >= cutoff).order_by(Click.clicked_at)
    ).all()

    counts: dict[str, int] = defaultdict(int)
    for click in clicks:
        counts[click.clicked_at.strftime("%Y-%m-%d")] += 1

    points = []
    for offset in range(days):
        day = (cutoff + timedelta(days=offset)).strftime("%Y-%m-%d")
        points.append({"date": day, "clicks": counts.get(day, 0)})
    return points
