"""Anonymised aggregate analytics for the admin dashboard (report 4.3).

Protected by an admin JWT issued manually with scripts/issue_admin_token.py.
Returns counts only; no user IDs or content. The dashboard page itself is served at /admin.
"""

import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status

from app.db.base import FEEDBACK_KEEP_DAYS, Repository
from app.deps import get_repo, require_admin
from app.models import FeedbackStatusUpdate

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])
_STARTED = time.time()

DAILY_KEYS = ("replies", "check_ins", "main_ai", "backup_ai", "offline_ai", "slow_replies", "reply_ms_total")


@router.get("/stats")
async def stats(request: Request, days: int = Query(30, ge=1, le=365), repo: Repository = Depends(get_repo)):
    settings = request.app.state.settings
    tz = ZoneInfo(settings.app_timezone)
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=days)
    today = now.astimezone(tz).date()
    day_list = [(today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]

    crisis_events = await repo.list_crisis_events(since)
    moods = await repo.list_all_mood_entries(since)
    daily_rows = {r["_id"]: r for r in await repo.list_daily_stats(day_list[0])}

    def local_day(ts: datetime) -> str:
        return ts.astimezone(tz).date().isoformat()

    crisis_by_day = Counter(local_day(e["timestamp"]) for e in crisis_events)
    mood_by_day: dict[str, Counter] = defaultdict(Counter)
    for m in moods:
        mood_by_day[local_day(m["timestamp"])][m["emotion"]] += 1

    totals = {k: sum(int(r.get(k, 0)) for r in daily_rows.values()) for k in DAILY_KEYS}
    replies = totals["replies"]
    feedback = await repo.list_feedback(now - timedelta(days=FEEDBACK_KEEP_DAYS), limit=1000)

    return {
        "period_days": days,
        "total_users": await repo.count_users(),
        "active_users_24h": await repo.count_active_users(now - timedelta(days=1)),
        "active_users_7d": await repo.count_active_users(now - timedelta(days=7)),
        "chat_sessions": await repo.count_chat_sessions(since),
        "crisis_events": len(crisis_events),
        "crisis_events_by_trigger": dict(Counter(e["trigger_type"] for e in crisis_events)),
        "helplines_shown": sum(1 for e in crisis_events if e.get("helpline_shown")),
        "crisis_events_by_day": dict(sorted(crisis_by_day.items())),
        "check_ins": totals["check_ins"],
        "feedback_new": sum(1 for f in feedback if f["status"] == "new"),
        "feedback_urgent_new": sum(1 for f in feedback if f["status"] == "new" and f.get("urgent")),
        "mood_entries": len(moods),
        "mood_distribution": dict(Counter(m["emotion"] for m in moods)),
        "mood_by_source": dict(Counter(m.get("source") or "journal" for m in moods)),
        "ai": {
            "replies": replies,
            "main": totals["main_ai"],
            "backup": totals["backup_ai"],
            "offline": totals["offline_ai"],
            "slow": totals["slow_replies"],
            "slow_after_seconds": settings.admin_slow_reply_seconds,
            "avg_reply_seconds": round(totals["reply_ms_total"] / replies / 1000, 2) if replies else None,
        },
        # One row per day of the period (zeros included) for the charts.
        "daily": [
            {
                "date": d,
                "crisis": crisis_by_day.get(d, 0),
                "check_ins": int(daily_rows.get(d, {}).get("check_ins", 0)),
                "replies": int(daily_rows.get(d, {}).get("replies", 0)),
                "moods": dict(mood_by_day.get(d, {})),
            }
            for d in day_list
        ],
    }


@router.get("/system")
async def system(request: Request):
    s = request.app.state
    settings = s.settings
    keys = {"gemini": bool(settings.gemini_api_key), "groq": bool(settings.groq_api_key), "offline": False}
    backup = settings.llm_fallback_provider
    return {
        "db_backend": settings.db_backend,
        "rag_backend": s.rag.backend,
        "emotion_classifier": s.emotion_classifier.name,
        "llm_provider": settings.llm_provider,
        "llm_model": settings.gemini_model if settings.llm_provider == "gemini" else None,
        "llm_ready": keys.get(settings.llm_provider, False),
        "llm_fallback_provider": backup,
        "llm_fallback_ready": backup != settings.llm_provider and keys.get(backup, False),
        "crisis_keywords": len(s.crisis_handler.keywords),
        "uptime_seconds": int(time.time() - _STARTED),
    }


def _feedback_out(f: dict) -> dict:
    return {
        "id": f["_id"],
        "kind": f["kind"],
        "message": f["message"],
        "rating": f.get("rating"),
        "urgent": bool(f.get("urgent")),
        "status": f["status"],
        "app_version": f.get("app_version"),
        "platform": f.get("platform"),
        "created_at": f["created_at"],
    }


@router.get("/feedback")
async def list_feedback(repo: Repository = Depends(get_repo)):
    """Every feedback item still kept (newest first). Filtering happens in the page."""
    since = datetime.now(timezone.utc) - timedelta(days=FEEDBACK_KEEP_DAYS)
    return {"keep_days": FEEDBACK_KEEP_DAYS, "items": [_feedback_out(f) for f in await repo.list_feedback(since)]}


@router.patch("/feedback/{feedback_id}")
async def set_feedback_status(feedback_id: str, body: FeedbackStatusUpdate, repo: Repository = Depends(get_repo)):
    if not await repo.update_feedback_status(feedback_id, body.status.value):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Feedback not found")
    return {"id": feedback_id, "status": body.status.value}


@router.delete("/feedback/{feedback_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_feedback(feedback_id: str, repo: Repository = Depends(get_repo)):
    if not await repo.delete_feedback(feedback_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Feedback not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
