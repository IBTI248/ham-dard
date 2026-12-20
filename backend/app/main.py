"""Ham-Dard API entry point.  Run:  uvicorn app.main:app --reload"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.db import create_repository
from app.db.base import Repository
from app.routers import admin_router, auth_router, chat_router, mood_router
from app.services.crisis_handler import CrisisHandler
from app.services.emotion_service import create_emotion_classifier
from app.services.llm_gateway import LLMGateway
from app.services.rag_service import create_rag_service
from app.services.rate_limit import RateLimiter

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("hamdard")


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
    for r in (auth_router, mood_router, chat_router, admin_router):
        app.include_router(r.router, prefix="/api/v1")

    @app.get("/health", tags=["health"])
    async def health():
        return {"status": "ok"}

    return app


app = create_app()
