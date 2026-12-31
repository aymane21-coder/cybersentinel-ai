"""Local Ollama HTTP client (zero external dependencies)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

DEFAULT_OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
_NO_PROXY_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def check_ollama(base_url: str = DEFAULT_OLLAMA_URL, timeout: float = 2.0) -> dict[str, Any]:
    """Check whether a local Ollama server is reachable and list installed models."""
    url = f"{base_url.rstrip('/')}/api/tags"
    req = urllib.request.Request(url, method="GET")
    try:
        with _NO_PROXY_OPENER.open(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            models = [m.get("name", "") for m in payload.get("models", []) if m.get("name")]
            return {
                "connected": True,
                "base_url": base_url,
                "models": models,
                "recommended": _pick_recommended(models),
                "error": None,
            }
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return {
            "connected": False,
            "base_url": base_url,
            "models": [],
            "recommended": None,
            "error": str(exc),
        }


def _pick_recommended(models: list[str]) -> str | None:
    """Pick the most suitable installed local model for security reasoning."""
    preferred_prefixes = (
        "qwen3-coder",
        "qwen3",
        "qwen2.5-coder",
        "qwen2.5",
        "llama3.3",
        "llama3.2",
        "llama3.1",
        "mistral",
        "deepseek",
    )
    for prefix in preferred_prefixes:
        for model in models:
            if model.lower().startswith(prefix):
                return model
    return models[0] if models else None


def chat_ollama(
    model: str,
    system_prompt: str,
    user_prompt: str,
    base_url: str = DEFAULT_OLLAMA_URL,
    timeout: float = 60.0,
) -> dict[str, Any]:
    """Send a chat completion request to local Ollama (/api/chat)."""
    url = f"{base_url.rstrip('/')}/api/chat"
    body = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "options": {
            "temperature": 0.3,
            "num_predict": 700,
        },
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with _NO_PROXY_OPENER.open(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            message = payload.get("message", {})
            return {
                "ok": True,
                "content": message.get("content", "").strip(),
                "model": payload.get("model", model),
                "eval_count": payload.get("eval_count", 0),
                "error": None,
            }
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        return {
            "ok": False,
            "content": "",
            "model": model,
            "eval_count": 0,
            "error": str(exc),
        }
