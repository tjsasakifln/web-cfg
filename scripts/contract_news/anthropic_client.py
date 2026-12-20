"""Bounded, independent editorial turns on the Anthropic Messages API.

One request per stage, without tools, stored state or an SDK. The provider's
error body is only classified; it is never persisted, printed or re-raised.
"""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request

from .agent_profiles import AGENT_PROFILES
from .core import NewsError, json_bytes

ENDPOINT = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
STAGES = tuple(AGENT_PROFILES)
MAX_BYTES = 1024 * 1024
MAX_TIMEOUT_SECONDS = 180
# Covers thinking and text together.
MAX_OUTPUT_TOKENS = 16_000


class AnthropicClient:
    def __init__(self, api_key: str, model: str | None = None, timeout: int = MAX_TIMEOUT_SECONDS):
        if not isinstance(api_key, str) or not api_key.strip():
            raise NewsError("missing_anthropic_api_key")
        if model is not None and (not isinstance(model, str) or not model
                                  or len(model) > 100 or any(c.isspace() for c in model)):
            raise NewsError("invalid_model")
        if type(timeout) is not int or not 1 <= timeout <= MAX_TIMEOUT_SECONDS:
            raise NewsError("invalid_operational_limit")
        self._api_key = api_key
        self.model = model
        self.timeout = timeout

    def _send(self, payload: dict) -> dict:
        raw_body = json_bytes(payload)
        if len(raw_body) > MAX_BYTES:
            raise NewsError("anthropic_request_too_large")
        request = urllib.request.Request(ENDPOINT, data=raw_body, method="POST", headers={
            "x-api-key": self._api_key,
            "anthropic-version": API_VERSION,
            "Content-Type": "application/json",
            "User-Agent": "CONFENGE-ContractNews/3.0",
        })
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read(MAX_BYTES + 1)
        except urllib.error.HTTPError as exc:
            # An empty balance arrives as a generic 400; tell it apart so that
            # the contract is not blamed for an account problem.
            try:
                depleted = b"credit balance" in exc.read(16 * 1024).lower()
            except (OSError, ValueError):
                depleted = False
            raise NewsError("anthropic_credit_exhausted" if depleted else f"anthropic_http_{exc.code}") from None
        except (TimeoutError, socket.timeout):
            raise NewsError("anthropic_timeout") from None
        except urllib.error.URLError as exc:
            timed_out = isinstance(exc.reason, TimeoutError)
            raise NewsError("anthropic_timeout" if timed_out else "anthropic_transport_error") from None
        except OSError:
            raise NewsError("anthropic_transport_error") from None
        if len(raw) > MAX_BYTES:
            raise NewsError("anthropic_response_too_large")
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            raise NewsError("anthropic_invalid_json") from None
        if not isinstance(result, dict):
            raise NewsError("anthropic_invalid_json")
        return result

    def call(self, stage: str, facts: dict, draft: dict | None = None) -> dict:
        if stage not in STAGES:
            raise NewsError("invalid_api_stage")
        from .editorial import agent_input

        profile = AGENT_PROFILES[stage]
        result = self._send({
            "model": self.model or profile["model"],
            "max_tokens": MAX_OUTPUT_TOKENS,
            "system": profile["instructions"],
            "messages": [{"role": "user", "content": json.dumps(
                agent_input(stage, facts, draft), ensure_ascii=False, allow_nan=False)}],
            "output_config": {
                "effort": profile["effort"],
                "format": {"type": "json_schema", "schema": profile["schema"]},
            },
        })
        reason = result.get("stop_reason")
        if reason == "refusal":
            raise NewsError("anthropic_refusal")
        if reason != "end_turn":
            raise NewsError("anthropic_incomplete_response")
        content = result.get("content")
        if not isinstance(content, list):
            raise NewsError("anthropic_missing_structured_text")
        # Thinking blocks may come first; only text carries the structured answer.
        text = "".join(part["text"] for part in content if isinstance(part, dict)
                       and part.get("type") == "text" and isinstance(part.get("text"), str))
        if not text:
            raise NewsError("anthropic_missing_structured_text")
        try:
            value = json.loads(text)
        except ValueError:
            raise NewsError("anthropic_invalid_json") from None
        if not isinstance(value, dict):
            raise NewsError("anthropic_invalid_json")
        return value
