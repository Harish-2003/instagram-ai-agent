"""Render Jinja2-escaped slide text into 1080x1350 JPEGs."""
from __future__ import annotations
import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .content import Post

SIZE = (1080, 1350)


def render_carousel(post: Post, output_dir: Path, template_dir: Path | None = None) -> list[Path]:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    templates = template_dir or Path(__file__).resolve().parents[1] / "templates"
    env = Environment(loader=FileSystemLoader(str(templates)), autoescape=select_autoescape(["html"]))
    template = env.get_template("slide.html")
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=1)
        for i, slide in enumerate(post.slides, 1):
            # Scale long headings/bodies conservatively to preserve the composition.
            heading_size = (110 if i == 1 else 100 if i == 5 else 86)
            if len(slide.heading) > 34:
                heading_size = min(heading_size, 70)
            if len(slide.heading) > 52:
                heading_size = min(heading_size, 58)
            body_size = 39 if len(slide.body) <= 145 else 32 if len(slide.body) <= 200 else 28
            html = template.render(slide=slide, index=i, total=len(post.slides),
                                   topic=post.topic, title_size=heading_size, body_size=body_size)
            page.set_content(html, wait_until="load")
            page.evaluate("document.fonts.ready")
            overflow = page.evaluate("""() => [...document.querySelectorAll('.measure')].some(
              el => el.scrollHeight > el.clientHeight + 3 || el.scrollWidth > el.clientWidth + 3
            )""")
            if overflow:
                raise ValueError(f"Slide {i} text overflow")
            path = output_dir / f"slide_{i:02}.jpg"
            page.screenshot(path=str(path), type="jpeg", quality=90, full_page=False)
            with Image.open(path) as img:
                if img.size != SIZE or img.format != "JPEG":
                    raise ValueError("Unexpected image dimensions/format")
            paths.append(path)
        browser.close()
    return paths
