import asyncio

import httpx

from app.config import Settings
from app.services.llm_gateway import OFFLINE_REPLY, LLMGateway, Message


def _settings(**kw):
    base = dict(_env_file=None, env="test", gemini_api_key="g-key", groq_api_key="q-key", llm_max_retries=2)
    base.update(kw)
    return Settings(**base)


def _run(gateway, language="english"):
    return asyncio.run(gateway.generate("system", [Message("user", "hello")], language))


def _gateway(settings, handler, monkeypatch):
    async def no_sleep(_):
        return None
    monkeypatch.setattr("app.services.llm_gateway.asyncio.sleep", no_sleep)
    return LLMGateway(settings, httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def test_gemini_request_and_parse(monkeypatch):
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["key"] = request.headers["x-goog-api-key"]
        seen["body"] = request.read().decode()
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "Salam! "}]}}]})

    reply, provider = _run(_gateway(_settings(), handler, monkeypatch))
    assert (reply, provider) == ("Salam!", "gemini:gemini-3.5-flash-lite")
    assert "gemini-3.5-flash-lite:generateContent" in seen["url"] and seen["key"] == "g-key"
    assert "thinkingBudget" not in seen["body"]  # lite models reject it


def test_retries_then_falls_back_to_groq(monkeypatch):
    calls = []

    def handler(request):
        calls.append(request.url.host)
        if "googleapis" in request.url.host:
            return httpx.Response(429)
        return httpx.Response(200, json={"choices": [{"message": {"content": "from groq"}}]})

    reply, provider = _run(_gateway(_settings(), handler, monkeypatch))
    assert (reply, provider) == ("from groq", "groq")
    # main model once, fallback model retried (llm_max_retries=2)
    assert calls.count("generativelanguage.googleapis.com") == 3


def test_overloaded_main_model_switches_to_fallback_at_once(monkeypatch):
    urls = []

    def handler(request):
        urls.append(str(request.url))
        if "3.5-flash-lite:" in str(request.url):
            return httpx.Response(503)
        assert "thinkingBudget" in request.read().decode()  # non-lite model: thinking switched off
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "flash reply"}]}}]})

    reply, provider = _run(_gateway(_settings(gemini_fallback_model="gemini-3.5-flash"), handler, monkeypatch))
    assert (reply, provider) == ("flash reply", "gemini:gemini-3.5-flash")
    assert len(urls) == 2  # no retry on the busy main model


def test_all_providers_down_returns_offline_reply(monkeypatch):
    reply, provider = _run(_gateway(_settings(), lambda r: httpx.Response(503), monkeypatch), "roman_urdu")
    assert provider == "offline" and reply == OFFLINE_REPLY["roman_urdu"]


def test_no_keys_means_offline_without_network(monkeypatch):
    def handler(request):
        raise AssertionError("should not call network")

    reply, provider = _run(_gateway(_settings(gemini_api_key="", groq_api_key=""), handler, monkeypatch))
    assert provider == "offline"


def test_blocked_gemini_response_falls_back(monkeypatch):
    def handler(request):
        if "googleapis" in request.url.host:
            return httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}})
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    assert _run(_gateway(_settings(), handler, monkeypatch)) == ("ok", "groq")


def test_without_fallback_model_main_model_is_retried(monkeypatch):
    calls = []

    def handler(request):
        calls.append(1)
        return httpx.Response(503) if len(calls) == 1 else httpx.Response(
            200, json={"candidates": [{"content": {"parts": [{"text": "second try"}]}}]})

    s = _settings(gemini_fallback_model="", groq_api_key="")
    assert _run(_gateway(s, handler, monkeypatch)) == ("second try", "gemini:gemini-3.5-flash-lite")


def test_slow_provider_is_cut_off_at_the_total_time_limit():
    async def slow(request):
        await asyncio.sleep(5)
        return httpx.Response(200)

    gateway = LLMGateway(_settings(llm_total_timeout_seconds=0.05), httpx.AsyncClient(transport=httpx.MockTransport(slow)))
    assert _run(gateway) == (OFFLINE_REPLY["english"], "offline")
