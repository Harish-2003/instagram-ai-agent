"""Prepare a static GitHub Pages bundle for the generated images."""
from __future__ import annotations
import os
from pathlib import Path
from shutil import copy2
from urllib.parse import quote


def make_pages_bundle(files: list[Path], site_root: Path, slug: str) -> list[str]:
    base = os.getenv("GITHUB_PAGES_BASE_URL", "https://harish-2003.github.io/instagram-ai-agent").rstrip("/")
    if not base.startswith("https://"):
        raise RuntimeError("GITHUB_PAGES_BASE_URL must use HTTPS")
    if not slug or not all(c.isalnum() or c in "-_" for c in slug):
        raise ValueError("Invalid slug")
    target = site_root / "posts" / slug
    target.mkdir(parents=True, exist_ok=True)
    (site_root / ".nojekyll").write_text("", encoding="utf-8")
    urls = []
    for file in files:
        if file.suffix.lower() != ".jpg":
            raise ValueError("Expected JPEG")
        copy2(file, target / file.name)
        urls.append(f"{base}/posts/{quote(slug)}/{quote(file.name)}")
    return urls
