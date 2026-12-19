"""Transport contract of the Anthropic Messages client."""

import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from scripts.contract_news.agent_profiles import AGENT_PROFILES
from scripts.contract_news.anthropic_client import ENDPOINT, STAGES, AnthropicClient
from scripts.contract_news.core import NewsError

KEY = "credential-do-not-expose"
OUTPUT = {"supported": True, "issues": []}


class Response(io.BytesIO):
    def __init__(self, value):
        super().__init__(json.dumps(value).encode())


def message(text=None, stop_reason="end_turn"):
    return {"type": "message", "stop_reason": stop_reason, "content": [
        {"type": "thinking", "thinking": "", "signature": "s"},
        {"type": "text", "text": json.dumps(OUTPUT) if text is None else text},
    ]}


def http_error(status, body=b""):
    return urllib.error.HTTPError(ENDPOINT, status, KEY, {}, io.BytesIO(body))


class AnthropicClientTests(unittest.TestCase):
    def setUp(self):
        patcher = patch("scripts.contract_news.editorial.agent_input",
                        side_effect=lambda stage, facts, context=None: {"facts": facts, "context": context})
        patcher.start()
        self.addCleanup(patcher.stop)

    def fails(self, code, **urlopen):
        with patch("urllib.request.urlopen", **urlopen) as send, self.assertRaises(NewsError) as caught:
            AnthropicClient(KEY).call("review", {})
        self.assertEqual(str(caught.exception), code)
        self.assertEqual(send.call_count, 1)

    def test_each_stage_sends_its_profile_and_structured_schema(self):
        for stage in STAGES:
            with self.subTest(stage=stage), patch("urllib.request.urlopen", return_value=Response(message())) as send:
                self.assertEqual(AnthropicClient(KEY).call(stage, {"id": "f"}, {"research": "prior"}), OUTPUT)
            request, profile = send.call_args.args[0], AGENT_PROFILES[stage]
            body = json.loads(request.data)
            self.assertEqual(request.full_url, "https://api.anthropic.com/v1/messages")
            self.assertEqual(request.get_header("X-api-key"), KEY)
            self.assertTrue(request.get_header("Anthropic-version"))
            self.assertEqual(body["model"], "claude-sonnet-5-5")
            self.assertEqual(body["system"], profile["instructions"])
            self.assertEqual(body["output_config"]["format"], {"type": "json_schema", "schema": profile["schema"]})
            self.assertEqual(json.loads(body["messages"][0]["content"])["context"], {"research": "prior"})
            self.assertFalse({"tools", "temperature", "thinking"} & set(body))

    def test_model_override(self):
        with patch("urllib.request.urlopen", return_value=Response(message())) as send:
            AnthropicClient(KEY, model="chosen-model").call("review", {})
        self.assertEqual(json.loads(send.call_args.args[0].data)["model"], "chosen-model")

    def test_unusable_answers_are_rejected(self):
        self.fails("anthropic_refusal", return_value=Response(message(stop_reason="refusal")))
        self.fails("anthropic_incomplete_response", return_value=Response(message(stop_reason="max_tokens")))
        self.fails("anthropic_missing_structured_text", return_value=Response(message(text="")))
        self.fails("anthropic_invalid_json", return_value=Response(message(text="[]")))
        self.fails("anthropic_invalid_json", return_value=Response(message(text="not json")))

    def test_transport_errors_are_codes_without_credentials_or_bodies(self):
        self.fails("anthropic_timeout", side_effect=TimeoutError(KEY))
        self.fails("anthropic_timeout", side_effect=urllib.error.URLError(TimeoutError(KEY)))
        self.fails("anthropic_transport_error", side_effect=urllib.error.URLError(KEY))
        self.fails("anthropic_http_401", side_effect=http_error(401, KEY.encode()))
        self.fails("anthropic_http_400", side_effect=http_error(400, b"messages: invalid"))
        self.fails("anthropic_credit_exhausted",
                   side_effect=http_error(400, b"Your credit balance is too low to access the Anthropic API."))

    def test_key_is_required(self):
        with self.assertRaisesRegex(NewsError, "^missing_anthropic_api_key$"):
            AnthropicClient(" ")


if __name__ == "__main__":
    unittest.main()
