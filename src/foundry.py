"""Azure AI Foundry client for Demo 1 (Model Router).

Pure-SDK pattern with `azure-ai-projects` >= 2.0.0:
    project = AIProjectClient(endpoint, credential)
    client  = project.get_openai_client()
    client.chat.completions.create(model=..., messages=...)

Auth: AAD token via AzureCliCredential / DefaultAzureCredential. The caller
identity needs the "Azure AI User" role on the Foundry resource (or project).
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential, ChainedTokenCredential, DefaultAzureCredential


@dataclass
class ChatResult:
    """Chat completion result with metadata for the UI."""

    content: str
    model: str  # actual model that answered (relevant with model-router)
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: float
    raw: dict[str, Any]


def _build_credential():
    """Prefer AzureCliCredential (works inside devcontainers) then fallback."""
    return ChainedTokenCredential(AzureCliCredential(), DefaultAzureCredential())


@lru_cache(maxsize=1)
def _get_openai_client():
    """Cached so Streamlit reruns reuse the same authenticated client."""
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    project = AIProjectClient(endpoint=endpoint, credential=_build_credential())
    return project.get_openai_client()


def chat_completion(messages: list[dict[str, str]], deployment: str) -> ChatResult:
    """Send a conversation to the given deployment and return metadata."""
    client = _get_openai_client()

    start = time.perf_counter()
    response = client.chat.completions.create(model=deployment, messages=messages)
    latency_ms = (time.perf_counter() - start) * 1000.0

    usage = response.usage
    return ChatResult(
        content=response.choices[0].message.content or "",
        model=response.model,
        prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
        completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
        total_tokens=getattr(usage, "total_tokens", 0) or 0,
        latency_ms=latency_ms,
        raw=response.model_dump() if hasattr(response, "model_dump") else {},
    )
