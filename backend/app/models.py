"""Shared enums and request/response schemas."""

from datetime import date, datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class Emotion(str, Enum):
    """Eight-category emotion set used by the classifier and mood journal."""

    sad = "sad"
    anxious = "anxious"
    angry = "angry"
    hopeless = "hopeless"
    lonely = "lonely"
    stressed = "stressed"
    okay = "okay"
    happy = "happy"


class Tone(str, Enum):
    dost = "dost"  # casual friend
    murshid = "murshid"  # wise guide
    humdum = "humdum"  # gentle companion


class MoodSource(str, Enum):
    journal = "journal"
    chat = "chat"
    game = "game"


# ---------- Auth ----------

class AnonymousSessionRequest(BaseModel):
    user_id: str = Field(description="UUID v4 generated on the device (FR-02).")
    device_type: Literal["android", "ios", "web", "other"] = "android"


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    is_registered: bool


# ---------- Mood ----------

class MoodEntryCreate(BaseModel):
    emotion: Emotion
    intensity: int = Field(ge=1, le=5)
    source: MoodSource = MoodSource.journal


class MoodEntryOut(BaseModel):
    entry_id: str
    emotion: Emotion
    intensity: int
    source: MoodSource
    timestamp: datetime


class TrendDay(BaseModel):
    date: date
    count: int
    avg_intensity: float | None
    dominant_emotion: Emotion | None


class WeeklyInsight(BaseModel):
    week_start: date
    week_end: date
    check_in_count: int
    days_checked_in: int
    dominant_emotions: list[Emotion]
    emotion_counts: dict[str, int]
    average_intensity: float | None
    sources: dict[str, int]
    message: str


# ---------- Chat ----------

class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    tone: Tone = Tone.dost
    session_id: str | None = None
    # Chat history lives only in the app's memory and is sent with each request;
    # the server never stores message content.
    history: list[ChatTurn] = Field(default_factory=list, max_length=20)


class Helpline(BaseModel):
    name: str
    phone: str
    description: str
    url: str | None = None


class CrisisInfo(BaseModel):
    detected: bool
    message: str | None = None
    helplines: list[Helpline] = Field(default_factory=list)


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    language: Literal["roman_urdu", "english", "mixed"]
    emotion: Emotion
    crisis: CrisisInfo
    sources: list[str] = Field(default_factory=list, description="IDs of knowledge chunks used.")


class EndSessionResponse(BaseModel):
    session_id: str
    mood_logged: Emotion | None


# ---------- Feedback ----------

class FeedbackKind(str, Enum):
    bug = "bug"
    suggestion = "suggestion"
    other = "other"


class FeedbackStatus(str, Enum):
    new = "new"
    read = "read"
    done = "done"


class FeedbackCreate(BaseModel):
    kind: FeedbackKind
    message: str = Field(min_length=1, max_length=1000)
    rating: int | None = Field(default=None, ge=1, le=5)
    app_version: str | None = Field(default=None, max_length=20)
    platform: Literal["android", "ios", "web"] | None = None


class FeedbackResponse(BaseModel):
    received: bool = True
    urgent: bool = Field(description="The message looked like someone in danger; the app shows helplines.")
    helplines: list[Helpline] = Field(default_factory=list)


class FeedbackStatusUpdate(BaseModel):
    status: FeedbackStatus
