from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class ModelReply:
    content: str
    reasoning: str
    tool_calls: list[dict[str, Any]]
    finish_reason: str
    prompt_tokens: int
    completion_tokens: int
    cached_tokens: int
    reasoning_tokens: int
    elapsed_s: float


class BasaltClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8091/v1", timeout_s: float = 180.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(timeout=timeout_s)

    def close(self) -> None:
        self.client.close()

    def list_models(self) -> list[str]:
        resp = self.client.get(f"{self.base_url}/models")
        resp.raise_for_status()
        data = resp.json()
        return [m["id"] for m in data.get("data", [])]

    def chat(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None,
        reasoning_effort: str = "low",
        temperature: float = 0.6,
        top_p: float = 0.95,
        min_p: float | None = None,
        presence_penalty: float | None = None,
        max_tokens: int = 2048,
    ) -> ModelReply:
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p,
            "max_tokens": max_tokens,
        }
        if tools:
            payload["tools"] = tools
        if min_p is not None:
            payload["min_p"] = min_p
        if presence_penalty is not None:
            payload["presence_penalty"] = presence_penalty
        if reasoning_effort == "none":
            payload["enable_thinking"] = False
        else:
            payload["reasoning_effort"] = reasoning_effort

        t0 = time.perf_counter()
        resp = self.client.post(f"{self.base_url}/chat/completions", json=payload)
        elapsed_s = time.perf_counter() - t0
        resp.raise_for_status()
        data = resp.json()

        choice = data["choices"][0]
        msg = choice["message"]
        usage = data.get("usage") or {}
        prompt_details = usage.get("prompt_tokens_details") or {}
        completion_details = usage.get("completion_tokens_details") or {}

        return ModelReply(
            content=(msg.get("content") or ""),
            reasoning=(msg.get("reasoning_content") or msg.get("reasoning") or ""),
            tool_calls=(msg.get("tool_calls") or []),
            finish_reason=str(choice.get("finish_reason") or ""),
            prompt_tokens=int(usage.get("prompt_tokens") or 0),
            completion_tokens=int(usage.get("completion_tokens") or 0),
            cached_tokens=int(prompt_details.get("cached_tokens") or 0),
            reasoning_tokens=int(completion_details.get("reasoning_tokens") or 0),
            elapsed_s=elapsed_s,
        )
