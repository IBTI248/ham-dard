"""Mood journal (FR-14), 30-day trend (FR-15) and weekly insight card (FR-16)."""

import uuid
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.config import Settings
from app.db.base import Repository
from app.deps import get_current_user_id, get_repo, get_settings_dep
from app.models import MoodEntryCreate, MoodEntryOut, MoodSource, TrendDay, WeeklyInsight
from app.services.insights import build_trend, build_weekly_insight, local_day_start

router = APIRouter(prefix="/mood", tags=["mood"])


def _tz(settings: Settings) -> ZoneInfo:
    return ZoneInfo(settings.app_timezone)


def _to_out(e: dict) -> MoodEntryOut:
    return MoodEntryOut(entry_id=e["_id"], emotion=e["emotion"], intensity=e["intensity"], source=e["source"], timestamp=e["timestamp"])


async def save_mood_entry(repo: Repository, user_id: str, body: MoodEntryCreate) -> dict:
    entry = {
        "_id": str(uuid.uuid4()),
        "user_id": user_id,
        "emotion": body.emotion.value,
        "intensity": body.intensity,
        "source": body.source.value,
        "timestamp": datetime.now(timezone.utc),
    }
    await repo.add_mood_entry(entry)
    return entry


@router.post("", response_model=MoodEntryOut, status_code=status.HTTP_201_CREATED)
async def log_mood(
    body: MoodEntryCreate,
    user_id: str = Depends(get_current_user_id),
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    if body.source == MoodSource.journal:
        tz = _tz(settings)
        today_start = local_day_start(datetime.now(tz).date(), tz)
        if await repo.count_mood_entries(user_id, today_start, MoodSource.journal.value) >= settings.max_journal_entries_per_day:
            raise HTTPException(
                status.HTTP_429_TOO_MANY_REQUESTS,
                f"You can log your mood up to {settings.max_journal_entries_per_day} times a day.",
            )
    return _to_out(await save_mood_entry(repo, user_id, body))


@router.get("", response_model=list[MoodEntryOut])
async def list_moods(
    days: int = Query(30, ge=1, le=365),
    user_id: str = Depends(get_current_user_id),
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    tz = _tz(settings)
    since = local_day_start(datetime.now(tz).date() - timedelta(days=days - 1), tz)
    return [_to_out(e) for e in await repo.list_mood_entries(user_id, since)]


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mood(entry_id: str, user_id: str = Depends(get_current_user_id), repo: Repository = Depends(get_repo)):
    if not await repo.delete_mood_entry(user_id, entry_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Entry not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/trend", response_model=list[TrendDay])
async def mood_trend(
    days: int = Query(30, ge=7, le=90),
    user_id: str = Depends(get_current_user_id),
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    tz = _tz(settings)
    today = datetime.now(tz).date()
    since = local_day_start(today - timedelta(days=days - 1), tz)
    return build_trend(await repo.list_mood_entries(user_id, since), today, days, tz)


@router.get("/insights/weekly", response_model=WeeklyInsight)
async def weekly_insight(
    week_start: date | None = Query(None, description="Monday of the week; defaults to the current week."),
    user_id: str = Depends(get_current_user_id),
    settings: Settings = Depends(get_settings_dep),
    repo: Repository = Depends(get_repo),
):
    tz = _tz(settings)
    if week_start is None:
        today = datetime.now(tz).date()
        week_start = today - timedelta(days=today.weekday())
    start = local_day_start(week_start, tz)
    end = local_day_start(week_start + timedelta(days=7), tz)
    return build_weekly_insight(await repo.list_mood_entries(user_id, start, end), week_start, tz)
