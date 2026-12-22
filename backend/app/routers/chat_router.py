"""Chat pipeline (UC-02, report 3.4.3):

message -> preprocess/language -> emotion classify -> crisis check
  -> (crisis)    LLM reply with the crisis prompt (fixed safety message if no LLM) + helplines, event logged
  -> (worried)   normal reply plus a gentle check-in question, no crisis card
  -> (no crisis) RAG retrieve -> LLM generate with tone -> reply

Privacy: message text and replies are never stored. Only session metadata
(tone, timestamps, crisis flag, per-emotion counts) is saved.
"""

import logging
import time
import uuid
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from app.db.base import Repository
from app.deps import get_current_user_id, get_repo
from app.models import (
    ChatRequest,
    ChatResponse,
    ChatTurn,
    CrisisInfo,
    Emotion,
    EndSessionResponse,
    MoodEntryCreate,
    MoodSource,
)
from app.routers.mood_router import save_mood_entry
from app.services.llm_gateway import Message
from app.services.preprocessing import detect_language, is_language_neutral
from app.services.prompts import CHECK_IN_NOTE, CRISIS_FOLLOWUP, build_crisis_prompt, build_system_prompt

router = APIRouter(prefix="/chat", tags=["chat"])
log = logging.getLogger("hamdard.chat")


def _ai_kind(provider: str, settings) -> str:
    """main / backup / offline, for the admin panel's AI health counts."""
    if provider == "offline":
        return "offline_ai"
    main = settings.llm_provider
    if main == "gemini":
        return "main_ai" if provider == f"gemini:{settings.gemini_model}" else "backup_ai"
    return "main_ai" if provider.split(":")[0] == main else "backup_ai"


async def _record_daily(repo: Repository, settings, provider: str, seconds: float, check_in: bool) -> None:
    """Admin totals for today: counts only, nothing about the message. Never breaks the chat."""
    counts = {
        "replies": 1,
        _ai_kind(provider, settings): 1,
        "reply_ms_total": int(seconds * 1000),
        "slow_replies": int(seconds > settings.admin_slow_reply_seconds),
        "check_ins": int(check_in),
    }
    try:
        day = datetime.now(ZoneInfo(settings.app_timezone)).date().isoformat()
        await repo.add_daily_stats(day, counts)
    except Exception:  # noqa: BLE001 - statistics must never affect the user
        log.warning("Could not save daily admin totals", exc_info=True)


def _opener(history: list[ChatTurn]) -> str | None:
    """The app's opening greeting: any assistant turns before the user's first message."""
    lead = []
    for t in history:
        if t.role != "assistant":
            break
        lead.append(t.content)
    return " ".join(lead) or None


def _to_llm_messages(history: list[ChatTurn], latest: str) -> list[Message]:
    """Drop leading assistant turns and merge consecutive same-role turns
    (Gemini expects the conversation to start with the user and alternate)."""
    turns = [Message(t.role, t.content) for t in history] + [Message("user", latest)]
    while turns and turns[0].role == "assistant":
        turns.pop(0)
    merged: list[Message] = []
    for t in turns:
        if merged and merged[-1].role == t.role:
            merged[-1] = Message(t.role, merged[-1].content + "\n" + t.content)
        else:
            merged.append(t)
    return merged


async def _get_or_create_session(repo: Repository, user_id: str, body: ChatRequest) -> tuple[str, bool]:
    """Returns (session_id, crisis already flagged earlier in this session)."""
    if body.session_id:
        session = await repo.get_chat_session(body.session_id)
        if session is None or session["user_id"] != user_id:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Chat session not found")
        if session.get("ended_at") is not None:
            raise HTTPException(status.HTTP_409_CONFLICT, "Chat session already ended")
        if session.get("tone_setting") != body.tone.value:
            await repo.update_chat_session(body.session_id, {"tone_setting": body.tone.value})
        return body.session_id, bool(session.get("crisis_flagged"))
    session_id = str(uuid.uuid4())
    await repo.create_chat_session(
        {
            "_id": session_id,
            "user_id": user_id,
            "tone_setting": body.tone.value,
            "started_at": datetime.now(timezone.utc),
            "ended_at": None,
            "crisis_flagged": False,
            "emotion_counts": {},
        }
    )
    return session_id, False


@router.post("", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    request: Request,
    background: BackgroundTasks,
    user_id: str = Depends(get_current_user_id),
    repo: Repository = Depends(get_repo),
):
    state = request.app.state
    if not state.chat_limiter.allow(user_id):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many messages, please slow down a little.")

    session_id, earlier_crisis = await _get_or_create_session(repo, user_id, body)
    language = detect_language(body.message)
    if is_language_neutral(body.message):
        # "ok", "😭", a name: keep the language the user was already chatting in.
        earlier = next((t.content for t in reversed(body.history)
                        if t.role == "user" and not is_language_neutral(t.content)), None)
        language = detect_language(earlier) if earlier else language
    emotion = state.emotion_classifier.classify_emotion(body.message)
    previous_reply = body.history[-1].content if body.history and body.history[-1].role == "assistant" else None
    crisis = state.crisis_handler.assess(body.message, language, previous_reply)
    if crisis.is_crisis and emotion.label in (Emotion.happy, Emotion.okay):
        # "mere marne se sab ko sukoon mil jayega" reads as happy to the emotion model; never log it so.
        emotion.label = Emotion.hopeless
    await repo.increment_session_emotion(session_id, emotion.label.value)

    if crisis.is_crisis:
        await repo.update_chat_session(session_id, {"crisis_flagged": True})
        # FR-13: anonymised log, no message content.
        background.add_task(
            repo.add_crisis_event,
            {
                "_id": str(uuid.uuid4()),
                "session_id": session_id,
                "trigger_type": crisis.trigger_type,
                "crisis_prob": crisis.crisis_prob,
                "helpline_shown": True,
                "timestamp": datetime.now(timezone.utc),
            },
        )
        # Stay in the conversation: the LLM answers with the crisis prompt (validate, ask about safety,
        # one grounding step, keep talking) and the helplines are always shown with it. Without an LLM
        # (offline / all providers failed) the fixed safety message is used.
        message = state.crisis_handler.safety_message(language)
        started = time.perf_counter()
        reply, provider = await state.llm.generate(
            build_crisis_prompt(body.tone, language, _opener(body.history)),
            _to_llm_messages(body.history, body.message),
            language,
        )
        background.add_task(_record_daily, repo, state.settings, provider, time.perf_counter() - started, False)
        if provider != "offline" and reply.strip():
            message = reply
        return ChatResponse(
            session_id=session_id,
            reply=message,
            language=language,
            emotion=emotion.label,
            crisis=CrisisInfo(detected=True, message=message, helplines=state.crisis_handler.helplines),
        )

    chunks = state.rag.retrieve_context(body.message, emotion=emotion.label.value)
    system_prompt = build_system_prompt(body.tone, language, emotion.label, chunks, _opener(body.history))
    if earlier_crisis:
        system_prompt += CRISIS_FOLLOWUP
    if crisis.needs_check_in:
        system_prompt += CHECK_IN_NOTE
    started = time.perf_counter()
    reply, provider = await state.llm.generate(system_prompt, _to_llm_messages(body.history, body.message), language)
    background.add_task(
        _record_daily, repo, state.settings, provider, time.perf_counter() - started, crisis.needs_check_in)

    return ChatResponse(
        session_id=session_id,
        reply=reply,
        language=language,
        emotion=emotion.label,
        crisis=CrisisInfo(detected=False),
        sources=[c.id for c in chunks],
    )


@router.post("/sessions/{session_id}/end", response_model=EndSessionResponse)
async def end_session(session_id: str, user_id: str = Depends(get_current_user_id), repo: Repository = Depends(get_repo)):
    """Close a chat session and auto-log its dominant emotion as a mood entry (source=chat)."""
    session = await repo.get_chat_session(session_id)
    if session is None or session["user_id"] != user_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Chat session not found")
    if session.get("ended_at") is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Chat session already ended")

    await repo.update_chat_session(session_id, {"ended_at": datetime.now(timezone.utc)})
    counts: dict[str, int] = session.get("emotion_counts") or {}
    if not counts:
        return EndSessionResponse(session_id=session_id, mood_logged=None)
    dominant = max(counts.items(), key=lambda kv: kv[1])[0]
    # Intensity is not measured in chat; 3 (= moderate) is recorded as neutral default.
    entry = await save_mood_entry(repo, user_id, MoodEntryCreate(emotion=dominant, intensity=3, source=MoodSource.chat))
    return EndSessionResponse(session_id=session_id, mood_logged=entry["emotion"])
