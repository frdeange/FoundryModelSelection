"""APIM client for Demos 2 & 3.

Key idea: the dev team's code does **not** change. We use the same
`AIProjectClient.get_openai_client(...)` as Demo 1; the only thing
that differs is the `base_url` (APIM instead of Foundry) and, for
Demo 3, one extra header (`Ocp-Apim-Subscription-Key`).
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential, ChainedTokenCredential, DefaultAzureCredential


# Deployment names exposed through APIM (must match Foundry deployments).
AVAILABLE_MODELS = [
    "DeepSeek-V4-Flash",
    "gpt-4.1-mini",
    "grok-4-20-non-reasoning",
    "gpt-5.2",
    "model-router",
]


def _build_credential():
    return ChainedTokenCredential(AzureCliCredential(), DefaultAzureCredential())


def _apim_base_url(api_path: str) -> str:
    base = os.environ["APIM_BASE_URL"].rstrip("/")
    return f"{base}/{api_path.strip('/')}/"


@lru_cache(maxsize=4)
def _get_client_for(base_url: str):
    """Same SDK pattern as Demo 1; only `base_url` changes."""
    foundry_endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    project = AIProjectClient(endpoint=foundry_endpoint, credential=_build_credential())
    return project.get_openai_client(base_url=base_url)


@dataclass
class ApimRequestPreview:
    method: str
    url: str
    headers: dict[str, str]
    body_preview: dict[str, Any]


@dataclass
class ApimResult:
    status_code: int
    ok: bool
    content: str = ""
    model: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    latency_ms: float = 0.0
    error: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)
    request_preview: ApimRequestPreview | None = None


def build_preview(
    messages: list[dict[str, str]],
    model: str,
    api_path: str,
    subscription_key: str | None = None,
) -> ApimRequestPreview:
    """Representation of what the OpenAI SDK sends (for the UI sidebar)."""
    url = f"{_apim_base_url(api_path)}chat/completions"
    headers: dict[str, str] = {
        "Content-Type": "application/json",
        "Authorization": "Bearer <AAD-token>",  # added automatically by the SDK
    }
    if subscription_key:
        headers["Ocp-Apim-Subscription-Key"] = subscription_key
    return ApimRequestPreview(
        method="POST",
        url=url,
        headers=headers,
        body_preview={"model": model, "messages": messages},
    )


def chat_completion(
    messages: list[dict[str, str]],
    model: str,
    api_path: str,
    subscription_key: str | None = None,
) -> ApimResult:
    """Call APIM through the Foundry SDK.

    Note this is the same `client.chat.completions.create(...)` call as Demo 1.
    The only differences vs. Foundry direct are the `base_url` and, optionally,
    one extra header for the APIM subscription key.
    """
    client = _get_client_for(_apim_base_url(api_path))
    preview = build_preview(messages, model, api_path, subscription_key)

    kwargs: dict[str, Any] = {"model": model, "messages": messages}
    if subscription_key:
        kwargs["extra_headers"] = {"Ocp-Apim-Subscription-Key": subscription_key}

    start = time.perf_counter()
    try:
        response = client.chat.completions.create(**kwargs)
    except Exception as exc:  # noqa: BLE001
        status = getattr(exc, "status_code", 0) or 0
        body = getattr(exc, "body", None)
        msg = str(exc)
        if isinstance(body, dict):
            err = body.get("error")
            if isinstance(err, dict):
                msg = f"{err.get('code', status)}: {err.get('message', msg)}"
        return ApimResult(
            status_code=status,
            ok=False,
            error=msg,
            latency_ms=(time.perf_counter() - start) * 1000.0,
            request_preview=preview,
            raw=body if isinstance(body, dict) else {},
        )
    latency_ms = (time.perf_counter() - start) * 1000.0

    usage = response.usage
    return ApimResult(
        status_code=200,
        ok=True,
        content=response.choices[0].message.content or "",
        model=response.model,
        prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
        completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
        total_tokens=getattr(usage, "total_tokens", 0) or 0,
        latency_ms=latency_ms,
        raw=response.model_dump() if hasattr(response, "model_dump") else {},
        request_preview=preview,
    )


def mask_key(key: str | None) -> str:
    if not key:
        return "(empty)"
    if len(key) <= 8:
        return "*" * len(key)
    return f"{key[:4]}{'*' * (len(key) - 8)}{key[-4:]}"
