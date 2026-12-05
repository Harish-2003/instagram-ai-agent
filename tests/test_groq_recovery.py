import json
import os
import sys
import types
import unittest
from unittest.mock import patch, MagicMock
from insta_agent.content import demo_post, generate_post, _parse_generated_post


class JsonModeRecoveryTests(unittest.TestCase):
    def _run(self, replies):
        error_type = type("BadRequestError", (Exception,), {})
        client = MagicMock()
        client.chat.completions.create.side_effect = replies
        stub = types.SimpleNamespace(Groq=lambda **kwargs: client, BadRequestError=error_type)
        with patch.dict(sys.modules, {"groq": stub}), patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            result = generate_post("Redis fundamentals", [])
        return result, client

    def test_accepts_fenced_json(self):
        post = demo_post()
        payload = {"topic": post.topic, "caption": post.caption,
                   "slides": [dict(heading=s.heading, body=s.body, kicker=s.kicker, visual=list(s.visual))
                              for s in post.slides]}
        parsed = _parse_generated_post("```json\\n" + json.dumps(payload) + "\\n```")
        self.assertEqual(len(parsed.slides), 5)

    def test_retry_after_invalid_json_mode(self):
        post = demo_post()
        payload = {"topic": post.topic, "caption": post.caption,
                   "slides": [dict(heading=s.heading, body=s.body, kicker=s.kicker, visual=list(s.visual))
                              for s in post.slides]}
        error_type = type("BadRequestError", (Exception,), {})
        error = error_type("validation failed")
        error.body = {"code": "json_validate_failed"}
        client = MagicMock()
        client.chat.completions.create.side_effect = [
            error, types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content=json.dumps(payload)))])
        ]
        stub = types.SimpleNamespace(Groq=lambda **kwargs: client, BadRequestError=error_type)
        with patch.dict(sys.modules, {"groq": stub}), patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            result = generate_post("Redis fundamentals", [])
        self.assertEqual(result.topic, "Redis fundamentals")
        self.assertEqual(client.chat.completions.create.call_count, 2)
        self.assertNotIn("response_format", client.chat.completions.create.call_args.kwargs)

    def test_invalid_schema_never_publishes(self):
        invalid = types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='{"topic":"bad"}'))])
        error_type = type("BadRequestError", (Exception,), {})
        client = MagicMock()
        client.chat.completions.create.side_effect = [invalid,invalid,invalid]
        stub = types.SimpleNamespace(Groq=lambda **kwargs: client, BadRequestError=error_type)
        with patch.dict(sys.modules, {"groq": stub}), patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            with self.assertRaises(RuntimeError):
                generate_post("Redis fundamentals", [])
        self.assertEqual(client.chat.completions.create.call_count, 3)


if __name__ == "__main__":
    unittest.main()
