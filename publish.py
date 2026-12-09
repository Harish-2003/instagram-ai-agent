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


def wait_for_images(urls: list[str], files: list[Path], timeout: int = 600) -> None:
    """Fail closed until every public Pages image equals its local JPEG byte-for-byte.

    A successful Pages deployment can precede CDN propagation. Each poll requests
    the exact generated URL with a cache-busting query string, while the returned
    image URL for Instagram remains canonical (no query string).
    """
    if len(urls) != len(files) or not urls:
        raise ValueError("Image URL/file count mismatch")
    expected = [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]
    deadline = time.monotonic() + timeout
    attempts = 0
    last_errors: list[str] = []
    with requests.Session() as session:
        while True:
            attempts += 1
            errors = []
            for index, (url, digest) in enumerate(zip(urls, expected, strict=True), 1):
                try:
                    separator = "&" if "?" in url else "?"
                    checked_url = f"{url}{separator}readiness_check={attempts}"
                    response = session.get(
                        checked_url,
                        timeout=15,
                        headers={"Cache-Control": "no-cache, no-store"},
                    )
                    received = hashlib.sha256(response.content).hexdigest()
                    if response.status_code != 200:
                        errors.append(f"slide {index}: HTTP {response.status_code} "
                                      f"(content-type={response.headers.get('Content-Type', '?')})")
                    elif received != digest:
                        errors.append(f"slide {index}: SHA256 mismatch "
                                      f"(expected={digest[:12]}, received={received[:12]}, "
                                      f"bytes={len(response.content)})")
                except requests.RequestException as exc:
                    errors.append(f"slide {index}: {type(exc).__name__}: {exc}")
            if not errors:
                print(f"Verified {len(urls)} public GitHub Pages JPEGs by SHA256 "
                      f"after {attempts} checks", flush=True)
                return
            last_errors = errors
            print(f"Pages readiness check {attempts}: {'; '.join(errors)}", flush=True)
            if time.monotonic() >= deadline:
                break
            time.sleep(min(15, max(0, deadline - time.monotonic())))
    raise TimeoutError(
        f"GitHub Pages images still unavailable or stale after {attempts} checks: "
        + "; ".join(last_errors)
    )



def publication_skip_reason(payload: dict, history: list[dict]) -> str | None:
    """For job carousels, deduplicate jobs instead of limiting posts per day."""
    mode = payload.get("mode", "concepts")
    if mode == "jobs":
        ids = payload.get("job_ids")
        if not isinstance(ids, list) or len(ids) != 9 or any(
            not isinstance(job_id, str) or not job_id.strip() for job_id in ids
        ) or len(set(ids)) != 9:
            raise ValueError("Job carousel must contain nine unique, nonempty job IDs")
        already_posted = {
            job_id
            for entry in history
            if entry.get("mode") == "jobs"
            for job_id in entry.get("job_ids", [])
        }
        repeated = set(ids) & already_posted
        if repeated:
            return f"Skipping: {len(repeated)} job ID(s) already published on Instagram"
        return None
    # Educational carousels may also publish more than once per day,
    # but never reuse an already published topic.
    if any(str(entry.get("topic", "")).casefold() == str(payload["topic"]).casefold()
           for entry in history):
        return "Already published this topic; no duplicate post"
    return None


def main() -> int:
    if os.getenv("ENABLE_INSTAGRAM_PUBLISH", "false").lower() != "true":
        raise RuntimeError("Publishing disabled")
    manifests = sorted(Path("output").glob("post-*/post.json"))
    if len(manifests) != 1:
        raise RuntimeError("Expected one post manifest")
    payload = json.loads(manifests[0].read_text(encoding="utf-8"))
    if payload.get("skip_publish"):
        print("Directory-only run; no Instagram publication")
        return 0
    if payload["is_demo"]:
        raise RuntimeError("Refusing to publish demo content")
    path = Path("data/history.json")
    history = load_history(path)
    mode = payload.get("mode", "concepts")
    reason = publication_skip_reason(payload, history)
    if reason:
        print(reason)
        return 0
    images = sorted(manifests[0].parent.glob("slide_*.jpg"))
    expected_images = 10 if mode == "jobs" else 5
    if len(images) != expected_images:
        raise RuntimeError(f"Expected {expected_images} JPEG images for {mode} mode")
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
