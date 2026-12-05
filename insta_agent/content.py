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


def generate_post(topic: str, previous_topics: list[str], model: str | None = None) -> Post:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("Set GROQ_API_KEY or run with --demo")
    from groq import Groq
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
    response = client.chat.completions.create(
        model=model or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        messages=[{"role": "system", "content": "You are a precise technical educator. Return valid JSON only."},
                  {"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.5,
        max_completion_tokens=4000,
    )
    raw = (response.choices[0].message.content or "").strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I)
    try:
        return normalize_post(json.loads(raw))
    except json.JSONDecodeError as exc:
        raise ValueError("Groq returned invalid JSON; refusing to publish") from exc
