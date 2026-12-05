"""Publish Instagram carousels through the official Instagram API."""
from __future__ import annotations
import os
import time
from urllib.parse import urlparse
import requests


class InstagramPublisher:
    def __init__(self, token: str | None = None, user_id: str | None = None, base_url: str | None = None):
        self.token = token or os.getenv("INSTAGRAM_ACCESS_TOKEN")
        self.user_id = user_id or os.getenv("INSTAGRAM_USER_ID")
        self.base_url = (base_url or os.getenv("INSTAGRAM_GRAPH_BASE", "https://graph.facebook.com/v25.0")).rstrip("/")
        if not self.token or not self.user_id:
            raise RuntimeError("Instagram access token and user ID required")
        if not self.base_url.startswith("https://"):
            raise ValueError("Graph API must use HTTPS")
        self.session = requests.Session()

    def _post(self, endpoint: str, data: dict) -> dict:
        res = self.session.post(f"{self.base_url}/{endpoint}",
                                data={**data, "access_token": self.token}, timeout=35)
        res.raise_for_status()
        payload = res.json()
        if "error" in payload:
            raise RuntimeError(payload["error"].get("message", "Instagram API error"))
        return payload

    def _get(self, endpoint: str, params: dict) -> dict:
        res = self.session.get(f"{self.base_url}/{endpoint}",
                               params={**params, "access_token": self.token}, timeout=35)
        res.raise_for_status()
        return res.json()

    def _wait(self, container_id: str, attempts: int = 15, interval: int = 5) -> None:
        for index in range(attempts):
            status = self._get(container_id, {"fields": "status_code"}).get("status_code")
            if status == "FINISHED":
                return
            if status in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"Instagram container failed: {status}")
            if index != attempts - 1:
                time.sleep(interval)
        raise TimeoutError("Instagram media not ready")

    def publish_carousel(self, image_urls: list[str], caption: str) -> str:
        if not 2 <= len(image_urls) <= 10:
            raise ValueError("Carousel must contain 2–10 image URLs")
        for url in image_urls:
            parsed = urlparse(url)
            if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
                raise ValueError("Image URLs must be public HTTPS")
        children = []
        for url in image_urls:
            child = self._post(f"{self.user_id}/media", {"image_url": url, "is_carousel_item": "true"})
            children.append(child["id"])
        for child in children:
            self._wait(child)
        parent = self._post(f"{self.user_id}/media",
                            {"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption})["id"]
        self._wait(parent)
        return str(self._post(f"{self.user_id}/media_publish", {"creation_id": parent})["id"])
