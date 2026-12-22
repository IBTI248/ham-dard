"""User feedback to the admin: problems in the app, suggestions, anything else.

Privacy: the user id is used only for the spam limit and is never stored with the feedback.
Feedback is deleted automatically after FEEDBACK_KEEP_DAYS days.

Safety: nobody reads feedback in real time, so it goes through the same crisis check as the chat.
If it looks like the person is in danger, the reply carries the helplines (the app shows them at
once) and the item is marked urgent for the admin.
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.db.base import Repository
from app.deps import get_current_user_id, get_repo
from app.models import FeedbackCreate, FeedbackResponse, FeedbackStatus
from app.services.preprocessing import detect_language

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def send_feedback(
    body: FeedbackCreate,
    request: Request,
    user_id: str = Depends(get_current_user_id),
    repo: Repository = Depends(get_repo),
):
    state = request.app.state
    message = body.message.strip()
    if not message:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Feedback is empty")
    if not state.feedback_limiter.allow(user_id):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "You have sent a lot of feedback today. Please try again tomorrow.")

    crisis = state.crisis_handler.assess(message, detect_language(message))
    urgent = crisis.is_crisis
    await repo.add_feedback(
        {
            "_id": str(uuid.uuid4()),
            "kind": body.kind.value,
            "message": message,
            "rating": body.rating,
            "urgent": urgent,
            "status": FeedbackStatus.new.value,
            "app_version": body.app_version,
            "platform": body.platform,
            "created_at": datetime.now(timezone.utc),
        }
    )
    return FeedbackResponse(urgent=urgent, helplines=state.crisis_handler.helplines if urgent else [])
