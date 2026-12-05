"""Structured, validated content generation. The model never produces executable HTML."""
from __future__ import annotations
from dataclasses import dataclass
import json
import os
import re
from typing import Any


@dataclass(frozen=True)
class Slide:
    heading: str
    body: str
    kicker: str = ""
    visual: tuple[str, ...] = ()


@dataclass(frozen=True)
class Post:
    topic: str
    caption: str
    slides: tuple[Slide, ...]


def normalize_post(payload: dict[str, Any]) -> Post:
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    topic = str(payload.get("topic", "")).strip()
    caption = str(payload.get("caption", "")).strip()
    slides = payload.get("slides")
    if not 3 <= len(topic) <= 85 or not 10 <= len(caption) <= 1900:
        raise ValueError("Invalid topic or caption length")
    if not isinstance(slides, list) or len(slides) != 5:
        raise ValueError("Exactly five slides required")
    normalized = []
    for i, item in enumerate(slides, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Slide {i} must be an object")
        h = str(item.get("heading", "")).strip()
        b = str(item.get("body", "")).strip()
        k = str(item.get("kicker", "")).strip()
        if not (3 <= len(h) <= 70 and 15 <= len(b) <= 260 and len(k) <= 45):
            raise ValueError(f"Slide {i} contains invalid text lengths")
        visual = item.get("visual", [])
        if not isinstance(visual, list) or len(visual) > 3 or any(
            not isinstance(value, str) or len(value.strip()) > 18 for value in visual
        ):
            raise ValueError(f"Slide {i} has invalid visual labels")
        normalized.append(Slide(h, b, k, tuple(str(value).strip() for value in visual)))
    return Post(topic, caption, tuple(normalized))


def demo_post() -> Post:
    return normalize_post({
        "topic": "Redis fundamentals",
        "caption": "Redis is an in-memory data store that helps applications respond quickly. Five things every developer should know. #Redis #OpenSource #BackendDevelopment #Python",
        "slides": [
            {"heading": "What is Redis?", "body": "Redis is an in-memory data store often used for caching, session data, counters and more.", "kicker": "DAY 01 · OPEN SOURCE"},
            {"heading": "Why is it fast?", "body": "Most operations work with data held in memory, avoiding the disk access common to many databases.", "kicker": "THE CORE IDEA", "visual": ["IN MEMORY", "FAST READS"]},
            {"heading": "Common use cases", "body": "Cache expensive queries, track login sessions, set rate limits and manage temporary application state.", "kicker": "REAL PROJECTS", "visual": ["CACHE", "SESSIONS", "RATE LIMITS"]},
            {"heading": "Know the trade-off", "body": "Memory costs more than disk. Think about eviction, persistence and failure recovery before production.", "kicker": "GOOD ENGINEERING"},
            {"heading": "Try Redis today", "body": "Start a local instance, store a key, retrieve it and experiment with key expiration using TTL.", "kicker": "BUILD SOMETHING"},
        ],
    })


def _parse_generated_post(raw: str) -> Post:
    """Decode a JSON object, with or without a Markdown fence."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\\s*", "", raw, flags=re.I)
        raw = re.sub(r"\\s*```$", "", raw)
    # Reasoning models can prepend incidental text; locate the first JSON object.
    start = raw.find("{")
    if start < 0:
        raise ValueError("No JSON object found")
    payload, _ = json.JSONDecoder().raw_decode(raw[start:])
    return normalize_post(payload)


def generate_post(topic: str, previous_topics: list[str], model: str | None = None) -> Post:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("Set GROQ_API_KEY or run with --demo")
    from groq import Groq, BadRequestError
    prompt = (
        "Write an accurate five-slide Instagram educational carousel for beginner developers. "
        "Return only JSON with keys topic, caption, slides, each slide containing heading (3-60 characters), "
        "body (15-190 characters), kicker (at most 45 characters), and visual (array of short labels). "
        "Slide 2: visual must have exactly two explanatory labels (max 18 characters each) for a diagram. "
        "Slide 3: visual must have exactly three concrete, topic-specific example labels (max 18 characters each). "
        "Other slides: visual should be empty. Caption 10-1900 characters "
        "with three to six relevant hashtags. Avoid hype, fabricated statistics and invented citations. "
        f"Subject: {topic}. Previously published topics to avoid: {json.dumps(previous_topics[-60:])}. "
        "Write like a talented Instagram technology educator: a curiosity-driven cover, a concrete mental model, "
        "three authentic use cases, an honest limitation, and a small actionable exercise. "
        "Avoid vague corporate slogans, repetitive introductions, filler and generic design labels. "
        "Use punchy sentences with less than 30 words per slide where possible."
    )
    client = Groq(api_key=key, timeout=35.0, max_retries=2)
    model_name = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    messages = [
        {"role": "system", "content": "You write accurate short technology lessons. Return a single JSON object, no commentary."},
        {"role": "user", "content": prompt},
    ]
    last_problem = ""
    # The Groq JSON mode may return HTTP 400 json_validate_failed before
    # the caller receives any text. Retry in plain mode rather than failing.
    for attempt in range(3):
        use_json_mode = attempt == 0
        options = {
            "model": model_name,
            "messages": messages,
            "temperature": 0.25 if use_json_mode else 0.1,
            "max_completion_tokens": 5500,
        }
        if use_json_mode:
            options["response_format"] = {"type": "json_object"}
        try:
            response = client.chat.completions.create(**options)
        except BadRequestError as exc:
            # Never retry unrelated 400s (e.g. unsupported model).
            error = getattr(exc, "body", None)
            code = error.get("code", error.get("error", {}).get("code", "")) if isinstance(error, dict) else ""
            if code != "json_validate_failed":
                raise
            last_problem = "Groq JSON validation failed"
            continue
        try:
            raw = response.choices[0].message.content or ""
            return _parse_generated_post(raw)
        except (ValueError, json.JSONDecodeError, TypeError, IndexError, KeyError) as exc:
            last_problem = f"Generated content failed validation ({type(exc).__name__})"
            # Ask for a fresh object, not the full previous possibly invalid response.
            messages = [
                messages[0],
                {"role": "user", "content": prompt +
                 "\\nIMPORTANT: Your previous response did not pass JSON/schema validation. "
                 "Reply with a compact valid JSON object. All five slides must be present. "
                 "Do not output Markdown or explanatory text."},
            ]
    raise RuntimeError(f"Groq did not return a valid five-slide carousel after 3 attempts: {last_problem}")
