"""Mood trend (FR-15) and weekly insight card (FR-16) calculations."""

from collections import Counter
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from app.models import Emotion, TrendDay, WeeklyInsight


def local_day_start(day: date, tz: ZoneInfo) -> datetime:
    return datetime.combine(day, time.min, tzinfo=tz)


def local_date(ts: datetime, tz: ZoneInfo) -> date:
    return ts.astimezone(tz).date()


def _dominant(counter: Counter) -> Emotion | None:
    if not counter:
        return None
    # Ties broken by the order of the Emotion enum, so results are stable.
    order = {e.value: i for i, e in enumerate(Emotion)}
    best = max(counter.items(), key=lambda kv: (kv[1], -order[kv[0]]))
    return Emotion(best[0])


def build_trend(entries: list[dict[str, Any]], today: date, days: int, tz: ZoneInfo) -> list[TrendDay]:
    by_day: dict[date, list[dict[str, Any]]] = {}
    for e in entries:
        by_day.setdefault(local_date(e["timestamp"], tz), []).append(e)

    result = []
    for offset in range(days - 1, -1, -1):
        d = today - timedelta(days=offset)
        rows = by_day.get(d, [])
        result.append(
            TrendDay(
                date=d,
                count=len(rows),
                avg_intensity=round(sum(r["intensity"] for r in rows) / len(rows), 2) if rows else None,
                dominant_emotion=_dominant(Counter(r["emotion"] for r in rows)),
            )
        )
    return result


_INSIGHT_MESSAGES = {
    None: "Is hafte koi check-in nahi hua. Kal sirf ek minute ke liye apna mood note karein. / No check-ins this week — try a one-minute check-in tomorrow.",
    "positive": "Is hafte aap ka mood zyada tar acha raha — jo cheezein madad kar rahi hain unhein jari rakhein. / Mostly good days this week — keep doing what helps.",
    "mixed": "Is hafte kuch din mushkil the. Apne aap se narmi se pesh aayein — chhote qadam bhi qadam hain. / A mixed week — be gentle with yourself; small steps count.",
    "difficult": "Yeh hafta bhaari laga. Coping toolkit try karein ya kisi bharosemand insaan se baat karein. / A heavy week — try the coping toolkit or talk to someone you trust.",
}

_POSITIVE = {Emotion.happy.value, Emotion.okay.value}


def build_weekly_insight(entries: list[dict[str, Any]], week_start: date, tz: ZoneInfo) -> WeeklyInsight:
    counts = Counter(e["emotion"] for e in entries)
    sources = Counter(e["source"] for e in entries)
    days = {local_date(e["timestamp"], tz) for e in entries}

    if not entries:
        tone = None
    else:
        positive_share = sum(counts[e] for e in _POSITIVE) / len(entries)
        tone = "positive" if positive_share >= 0.6 else "mixed" if positive_share >= 0.3 else "difficult"

    top = [Emotion(k) for k, _ in counts.most_common(2)]
    return WeeklyInsight(
        week_start=week_start,
        week_end=week_start + timedelta(days=6),
        check_in_count=len(entries),
        days_checked_in=len(days),
        dominant_emotions=top,
        emotion_counts=dict(counts),
        average_intensity=round(sum(e["intensity"] for e in entries) / len(entries), 2) if entries else None,
        sources=dict(sources),
        message=_INSIGHT_MESSAGES[tone],
    )
