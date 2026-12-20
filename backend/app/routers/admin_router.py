"""Anonymised aggregate analytics for the admin dashboard (report 4.3).

Protected by an admin JWT issued manually with scripts/issue_admin_token.py.
Returns counts only; no user IDs or content.
"""

from collections import Counter
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Query, Request

from app.db.base import Repository
from app.deps import get_repo, require_admin

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/stats")
async def stats(request: Request, days: int = Query(30, ge=1, le=365), repo: Repository = Depends(get_repo)):
    settings = request.app.state.settings
    tz = ZoneInfo(settings.app_timezone)
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=days)

    crisis_events = await repo.list_crisis_events(since)
    moods = await repo.list_all_mood_entries(since)

    return {
        "period_days": days,
        "total_users": await repo.count_users(),
        "active_users_24h": await repo.count_active_users(now - timedelta(days=1)),
        "active_users_7d": await repo.count_active_users(now - timedelta(days=7)),
        "chat_sessions": await repo.count_chat_sessions(since),
        "crisis_events": len(crisis_events),
        "crisis_events_by_trigger": dict(Counter(e["trigger_type"] for e in crisis_events)),
        "crisis_events_by_day": dict(
            sorted(Counter(e["timestamp"].astimezone(tz).date().isoformat() for e in crisis_events).items())
        ),
        "mood_entries": len(moods),
        "mood_distribution": dict(Counter(m["emotion"] for m in moods)),
    }


@router.get("/system")
async def system(request: Request):
    s = request.app.state
    return {
        "db_backend": s.settings.db_backend,
        "rag_backend": s.rag.backend,
        "emotion_classifier": s.emotion_classifier.name,
        "llm_provider": s.settings.llm_provider,
        "llm_fallback_provider": s.settings.llm_fallback_provider,
        "crisis_keywords": len(s.crisis_handler.keywords),
    }
