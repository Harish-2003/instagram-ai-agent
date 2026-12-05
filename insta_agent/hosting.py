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
    cards = "\n".join(
        f'<a href="posts/{slug}/{file.name}"><img src="posts/{slug}/{file.name}" alt="Slide {index}" loading="lazy"></a>'
        for index, file in enumerate(files, 1)
    )
    page = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Instagram Carousel Preview</title>'
        '<style>body{margin:0;background:#0c1121;color:#fff;font-family:Arial,sans-serif;'
        'padding:24px}h1{font-size:1.5rem}.slides{display:grid;grid-template-columns:'
        'repeat(auto-fit,minmax(200px,1fr));gap:18px;max-width:1300px}'
        'img{display:block;width:100%;height:auto;border-radius:14px}'
        'a{display:block}p{color:#b8c2d8}</style></head><body>'
        '<h1>Latest Instagram Carousel</h1><p>Preview of the five generated slides. '
        'Publishing is controlled separately in GitHub Actions.</p>'
        f'<div class="slides">{cards}</div></body></html>'
    )
    (site_root / "index.html").write_text(page, encoding="utf-8")
    return urls
