"""LLM gateway (report 4.3 / 4.9). Free-tier providers called over plain HTTPS.

- gemini: Google AI Studio free tier (generateContent REST API)
- groq:   Groq free tier (OpenAI-compatible chat completions)
- offline: no network call; returns a fixed supportive reply (no key configured)

Order: Gemini main model -> Gemini fallback model -> Gemini main model again (overloads are usually
brief) -> fallback provider -> offline reply. Never raises to the caller.
Every stage but the last gets ONE attempt: on overload (503) or a timeout it is faster to switch than
to wait and retry. The last stage retries with exponential backoff on 429 / 5xx / timeouts.
All of it together is capped by llm_total_timeout_seconds, then the offline reply is used.
"""

import asyncio
import logging
from dataclasses import dataclass

import httpx

from app.config import Settings

log = logging.getLogger(__name__)

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

OFFLINE_REPLY = {
    "english": (
        "I'm here with you. I can't reach my AI service right now, but you can still use the coping toolkit — "
        "try box breathing: breathe in for 4, hold 4, out 4, hold 4, a few times. Please try chatting again in a little while."
    ),
    "roman_urdu": (
        "Main yahan aap ke saath hoon. Abhi mera AI service connect nahi ho raha, lekin aap coping toolkit use kar sakte hain — "
        "box breathing try karein: 4 tak saans andar, 4 roken, 4 bahar, 4 roken. Thodi dair baad dobara baat karein."
    ),
}


@dataclass
class Message:
    role: str  # "user" | "assistant"
    content: str


class LLMError(Exception):
    pass


class _RetryableError(LLMError):
    pass


class LLMGateway:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None):
        self.settings = settings
        self._client = client or httpx.AsyncClient(timeout=settings.llm_timeout_seconds)

    async def close(self) -> None:
        await self._client.aclose()

    def _available(self, provider: str) -> bool:
        if provider == "gemini":
            return bool(self.settings.gemini_api_key)
        if provider == "groq":
            return bool(self.settings.groq_api_key)
        return False

    def _stages(self) -> list[tuple[str, str | None]]:
        """(provider, gemini model) pairs to try in order."""
        s, stages = self.settings, []
        for provider in dict.fromkeys((s.llm_provider, s.llm_fallback_provider)):
            if not self._available(provider):
                continue
            if provider == "gemini":
                stages.append(("gemini", s.gemini_model))
                if s.gemini_fallback_model and s.gemini_fallback_model != s.gemini_model:
                    stages.append(("gemini", s.gemini_fallback_model))
                    stages.append(("gemini", s.gemini_model))
            else:
                stages.append((provider, None))
        return stages

    async def generate(self, system_prompt: str, messages: list[Message], language: str) -> tuple[str, str]:
        """Returns (reply_text, provider_used), e.g. ("...", "gemini:gemini-3.5-flash")."""
        try:
            result = await asyncio.wait_for(
                self._try_stages(system_prompt, messages), self.settings.llm_total_timeout_seconds)
        except asyncio.TimeoutError:
            log.warning("LLM gave no reply within %s s", self.settings.llm_total_timeout_seconds)
            result = None
        return result or (OFFLINE_REPLY["english" if language == "english" else "roman_urdu"], "offline")

    async def _try_stages(self, system_prompt: str, messages: list[Message]) -> tuple[str, str] | None:
        stages = self._stages()
        for i, (provider, model) in enumerate(stages):
            quick = i + 1 < len(stages)
            label = f"{provider}:{model}" if model else provider
            try:
                return await self._with_retries(provider, model, system_prompt, messages, 1 if quick else None), label
            except LLMError as exc:
                log.warning("LLM %s failed: %s", label, exc)
        return None

    async def _with_retries(self, provider: str, model: str | None, system_prompt: str, messages: list[Message],
                            attempts: int | None = None) -> str:
        attempts = attempts or self.settings.llm_max_retries
        delay = 1.0
        for attempt in range(1, attempts + 1):
            try:
                if provider == "gemini":
                    return await self._call_gemini(model, system_prompt, messages)
                return await self._call_groq(system_prompt, messages)
            except _RetryableError as exc:
                if attempt == attempts:
                    raise LLMError(str(exc)) from exc
                await asyncio.sleep(delay)
                delay *= 2
        raise LLMError("unreachable")

    async def _post(self, url: str, headers: dict, payload: dict) -> dict:
        try:
            resp = await self._client.post(url, headers=headers, json=payload)
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            raise _RetryableError(f"network error: {exc}") from exc
        if resp.status_code == 429 or resp.status_code >= 500:
            raise _RetryableError(f"HTTP {resp.status_code}")
        if resp.status_code >= 400:
            raise LLMError(f"HTTP {resp.status_code}: {resp.text[:200]}")
        return resp.json()

    async def _call_gemini(self, model: str, system_prompt: str, messages: list[Message]) -> str:
        s = self.settings
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [
                {"role": "model" if m.role == "assistant" else "user", "parts": [{"text": m.content}]} for m in messages
            ],
            "generationConfig": {"temperature": s.llm_temperature, "maxOutputTokens": s.llm_max_output_tokens},
        }
        if s.gemini_thinking_budget is not None and "lite" not in model:
            # Flash models "think" by default, which is slow and spends the output budget; 0 turns it off.
            # Flash-Lite models reject this setting (HTTP 400), whether used as main or fallback model.
            payload["generationConfig"]["thinkingConfig"] = {"thinkingBudget": s.gemini_thinking_budget}
        data = await self._post(GEMINI_URL.format(model=model), {"x-goog-api-key": s.gemini_api_key}, payload)
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts).strip()
        except (KeyError, IndexError, TypeError) as exc:
            # e.g. response blocked by safety filters
            raise LLMError(f"unexpected Gemini response: {str(data)[:200]}") from exc
        if not text:
            raise LLMError("empty Gemini response")
        return text

    async def _call_groq(self, system_prompt: str, messages: list[Message]) -> str:
        s = self.settings
        payload = {
            "model": s.groq_model,
            "messages": [{"role": "system", "content": system_prompt}]
            + [{"role": m.role, "content": m.content} for m in messages],
            "temperature": s.llm_temperature,
            "max_tokens": s.llm_max_output_tokens,
        }
        data = await self._post(GROQ_URL, {"Authorization": f"Bearer {s.groq_api_key}"}, payload)
        try:
            text = (data["choices"][0]["message"]["content"] or "").strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"unexpected Groq response: {str(data)[:200]}") from exc
        if not text:
            raise LLMError("empty Groq response")
        return text
