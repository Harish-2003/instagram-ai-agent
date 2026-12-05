"""Rotate topics and record successful publishing."""
from __future__ import annotations
from datetime import date
from pathlib import Path
import json

TOPICS = [
    "Redis fundamentals", "Docker images versus containers", "HTTP request methods",
    "Python generators", "SQL indexes", "REST API status codes", "Git branching",
    "FastAPI dependency injection", "Vector embeddings", "Retrieval augmented generation",
    "Model Context Protocol basics", "API rate limiting", "Message queues",
    "Caching strategies", "JWT authentication", "PostgreSQL transactions",
    "Async versus sync Python", "CI and CD fundamentals", "Linux permissions",
    "Unit tests versus integration tests", "Load balancing", "Database normalization",
    "Python decorators", "GraphQL versus REST", "Webhooks versus polling",
    "Concurrency versus parallelism", "Docker Compose", "Zero downtime deployment",
    "Idempotent APIs", "Observability basics", "Search indexes", "Database connection pools",
]


def load_history(path: Path) -> list[dict]:
    if not path.exists():
        return []
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, list):
        raise ValueError("History must be an array")
    return value


def pick_topic(history: list[dict]) -> str:
    used = {str(entry.get("topic", "")).casefold() for entry in history}
    for topic in TOPICS:
        if topic.casefold() not in used:
            return topic
    return TOPICS[len(history) % len(TOPICS)]


def save_history(path: Path, history: list[dict], topic: str, media_id: str, job_ids: list[str] | None = None, mode: str = "concepts") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    updated = [*history, {"date": date.today().isoformat(), "topic": topic, "media_id": media_id, "job_ids": job_ids or [], "mode": mode}]
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)
