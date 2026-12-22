"""Application settings, loaded from environment variables / .env."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_JWT_SECRET = "dev-only-insecure-secret-change-me"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    env: Literal["development", "test", "production"] = "development"

    # --- Database (MongoDB Atlas) ---
    # "memory" keeps everything in RAM (tests / quick local runs without a database).
    db_backend: Literal["mongo", "memory"] = "memory"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "hamdard"

    # --- Auth (NFR-08: JWT expires after 24h) ---
    jwt_secret: str = DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24
    # Secret mixed into email hashes so the DB never holds plain emails (NFR-02).
    email_pepper: str = "dev-only-email-pepper"

    # --- LLM gateway (free tiers) ---
    # "gemini" = Google AI Studio free tier, "groq" = Groq free tier,
    # "offline" = no external call, returns a safe fallback message.
    llm_provider: Literal["gemini", "groq", "offline"] = "gemini"
    llm_fallback_provider: Literal["gemini", "groq", "offline"] = "groq"
    gemini_api_key: str = ""
    # gemini-2.5-flash is closed to new API keys. Measured on 5 real chat messages through the full
    # pipeline (2026-11-10): 3.5-flash-lite mean 1.3 s (max 1.7), 3.5-flash mean 3.3 s (max 6.9), similar
    # reply quality. Lite meets NFR-01 (< 4 s) comfortably. 3.8-flash and flash-latest were overloaded.
    gemini_model: str = "gemini-3.5-flash-lite"
    # Tried once the main model fails (overload, timeout). Empty = no Gemini fallback model.
    # 2026-12-18: 3.5-flash timed out on nearly every call; 3.1-flash-lite answered in 1.5-2.0 s.
    gemini_fallback_model: str = "gemini-3.1-flash-lite"
    gemini_thinking_budget: int | None = 0  # set empty/None for models that cannot disable thinking
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.7
    llm_max_output_tokens: int = 300
    llm_timeout_seconds: float = 7.0  # one request; the slowest normal reply measured was 6.9 s
    # Whole reply, all models and retries together. Without it an overloaded Gemini kept users waiting 40 s.
    llm_total_timeout_seconds: float = 16.0
    llm_max_retries: int = 3

    # --- RAG ---
    # Folder of *.jsonl notes (or a single .jsonl file). The FAISS index is a cache, rebuilt on start
    # whenever the notes change.
    knowledge_base_path: str = "knowledge_base/chunks"
    faiss_index_path: str = "knowledge_base/.index/faiss.bin"
    faiss_meta_path: str = "knowledge_base/.index/faiss_meta.json"
    # Multilingual model (all-MiniLM-L6-v2 is English-only). Same 384-dim output.
    # multilingual-e5-small as int8 ONNX (ml/export_embedder.py). Empty = keyword retrieval only.
    embedding_model_dir: str = "models/embedder"
    rag_top_k: int = 3
    # Messages with fewer meaningful (non-greeting) words than this get no reference notes.
    rag_min_terms: int = 1

    # --- Emotion / crisis model (ml/export_onnx.py copies it here). Empty = keyword baseline only.
    emotion_model_dir: str = "models/hamdard-xlmr"

    # --- Crisis detection (FR-10..FR-13) ---
    crisis_threshold: float = 0.75
    # Classifier alone (no keyword hit) flags a crisis at/above this probability. 0.98 = the threshold
    # tuned on validation data for >= 95% recall (ml/runs/xlmr/report.json); at 0.90 everyday
    # messages like "had a rough day, feeling a bit down" (0.966) were flagged.
    crisis_classifier_only_threshold: float = 0.98
    # ...and only for messages with at least this many words: the model scores short sad messages
    # ("I'm sad" 0.989) as a crisis because it was trained on long posts.
    crisis_classifier_min_words: int = 10
    # Below a crisis but at/above this probability the reply is a gentle check-in (no crisis card).
    crisis_check_in_threshold: float = 0.90
    # Languages the crisis classifier is trusted on (it was only validated on English data).
    crisis_classifier_languages: list[str] = Field(default_factory=lambda: ["english"])
    # True = a keyword hit also needs classifier prob > crisis_threshold (report's original rule).
    crisis_keyword_needs_confirmation: bool = False

    # --- Mood (FR-14) ---
    max_journal_entries_per_day: int = 3
    # "Days" for limits, trends and weekly insights are counted in this timezone.
    app_timezone: str = "Asia/Karachi"
    feedback_per_day: int = 5  # per user, to stop spam
    admin_slow_reply_seconds: float = 8.0  # admin panel counts replies slower than this

    # --- Abuse protection for free LLM quota ---
    chat_rate_limit_per_minute: int = 20

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:8081", "http://localhost:19006"])

    @model_validator(mode="after")
    def _check_production_secrets(self) -> "Settings":
        if self.env == "production":
            if self.jwt_secret == DEV_JWT_SECRET or len(self.jwt_secret) < 32:
                raise ValueError("Set a strong JWT_SECRET (32+ chars) in production.")
            if self.email_pepper.startswith("dev-only"):
                raise ValueError("Set EMAIL_PEPPER in production.")
            if self.db_backend != "mongo":
                raise ValueError("Production must use DB_BACKEND=mongo.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
