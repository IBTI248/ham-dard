"""Ham-Dard API entry point.  Run:  uvicorn app.main:app --reload"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import Settings, get_settings
from app.db import create_repository
from app.db.base import Repository
from app.routers import admin_router, auth_router, chat_router, feedback_router, mood_router
from app.services.crisis_handler import CrisisHandler
from app.services.emotion_service import create_emotion_classifier
from app.services.llm_gateway import LLMGateway
from app.services.rag_service import create_rag_service
from app.services.rate_limit import RateLimiter

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("hamdard")

ADMIN_UI_DIR = Path(__file__).parent / "admin_ui"
# The admin page only talks to this server and loads nothing from elsewhere.
ADMIN_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; "
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
    "X-Robots-Tag": "noindex, nofollow",
}


def create_app(
    settings: Settings | None = None,
    repo: Repository | None = None,
    llm: LLMGateway | None = None,
) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = settings
        app.state.repo = repo or create_repository(settings)
        await app.state.repo.init()
        app.state.emotion_classifier = create_emotion_classifier(settings.emotion_model_dir)
        app.state.crisis_handler = CrisisHandler(
            app.state.emotion_classifier,
            settings.crisis_threshold,
            settings.crisis_classifier_only_threshold,
            settings.crisis_classifier_languages,
            settings.crisis_keyword_needs_confirmation,
            settings.crisis_classifier_min_words,
            settings.crisis_check_in_threshold,
        )
        app.state.rag = create_rag_service(
            settings.knowledge_base_path, settings.faiss_index_path, settings.faiss_meta_path,
            settings.embedding_model_dir, settings.rag_top_k, settings.rag_min_terms,
        )
        app.state.llm = llm or LLMGateway(settings)
        app.state.chat_limiter = RateLimiter(settings.chat_rate_limit_per_minute)
        app.state.feedback_limiter = RateLimiter(settings.feedback_per_day, window_seconds=24 * 3600)
        log.info(
            "Ham-Dard API ready: db=%s rag=%s classifier=%s llm=%s",
            settings.db_backend, app.state.rag.backend, app.state.emotion_classifier.name, settings.llm_provider,
        )
        yield
        await app.state.llm.close()
        await app.state.repo.close()

    app = FastAPI(
        title="Ham-Dard API",
        version="0.1.0",
        description="Bilingual (Roman Urdu / English) emotional-support companion backend.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "ngrok-skip-browser-warning"],
    )
    for r in (auth_router, mood_router, chat_router, feedback_router, admin_router):
        app.include_router(r.router, prefix="/api/v1")

    # Admin dashboard page (counts only; the data itself needs an admin token).
    @app.get("/admin", include_in_schema=False)
    async def admin_redirect():
        return RedirectResponse("/admin/")

    app.mount("/admin", StaticFiles(directory=ADMIN_UI_DIR, html=True), name="admin-ui")

    @app.middleware("http")
    async def admin_security_headers(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/admin"):
            response.headers.update(ADMIN_HEADERS)
        return response

    @app.get("/health", tags=["health"])
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
