"""Verify hosted images and publish the carousel when explicitly enabled."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import time
import requests
from insta_agent.history import load_history, save_history
from insta_agent.instagram import InstagramPublisher


def wait_for_images(urls: list[str], files: list[Path], timeout: int = 180) -> None:
    deadline = time.monotonic() + timeout
    with requests.Session() as session:
        while time.monotonic() < deadline:
            ready = True
            for url, file in zip(urls, files, strict=True):
                try:
                    response = session.get(url, timeout=10, headers={"Cache-Control": "no-cache"})
                    if response.status_code != 200 or hashlib.sha256(response.content).digest() != hashlib.sha256(file.read_bytes()).digest():
                        ready = False
                        break
                except requests.RequestException:
                    ready = False
                    break
            if ready:
                return
            time.sleep(10)
    raise TimeoutError("GitHub Pages images not ready or do not match generated files")


def main() -> int:
    if os.getenv("ENABLE_INSTAGRAM_PUBLISH", "false").lower() != "true":
        raise RuntimeError("Publishing disabled")
    manifests = sorted(Path("output").glob("post-*/post.json"))
    if len(manifests) != 1:
        raise RuntimeError("Expected one post manifest")
    payload = json.loads(manifests[0].read_text(encoding="utf-8"))
    if payload["is_demo"]:
        raise RuntimeError("Refusing to publish demo content")
    path = Path("data/history.json")
    history = load_history(path)
    mode = payload.get("mode", "concepts")
    if any(entry.get("date") == payload["date"] and entry.get("mode", "concepts") == mode
           for entry in history):
        print("Already published this content mode today; no duplicate post")
        return 0
    if any(entry.get("topic") == payload["topic"] for entry in history):
        print("Already published this topic; no duplicate post")
        return 0
    images = sorted(manifests[0].parent.glob("slide_*.jpg"))
    if len(images) != 5:
        raise RuntimeError("Expected five JPEG images")
    base = os.getenv("GITHUB_PAGES_BASE_URL", "").rstrip("/")
    if not base.startswith("https://"):
        raise RuntimeError("Missing public GitHub Pages URL")
    urls = [f"{base}/posts/{payload['slug']}/{file.name}" for file in images]
    wait_for_images(urls, images)
    media_id = InstagramPublisher().publish_carousel(urls, payload["caption"])
    save_history(path, history, payload["topic"], media_id, payload.get("job_ids", []), mode)
    print(f"Published Instagram media ID: {media_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
