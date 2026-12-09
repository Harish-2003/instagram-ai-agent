"""Verified employment listings from the public AI-Job-Hunter feed."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse
import html
import os
import requests
from jinja2 import Environment, FileSystemLoader, select_autoescape

DEFAULT_FEED = "https://raw.githubusercontent.com/Harish-2003/AI-Job-Hunter/main/data/instagram_jobs.json"

def validate_feed(payload: dict, now: datetime | None = None, require_carousel: bool = True) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    if payload.get("source") != "AI-Job-Hunter":
        raise ValueError("Unexpected job feed source")
    timestamp = datetime.fromisoformat(payload["generated_at"].replace("Z", "+00:00"))
    if timestamp.tzinfo is None or not -timedelta(minutes=10) <= now - timestamp <= timedelta(hours=36):
        raise RuntimeError("Job feed is stale; refusing to publish potentially outdated vacancies")
    items = payload.get("jobs")
    if not isinstance(items, list):
        raise ValueError("Job list must be an array")
    selected, seen = [], set()
    for item in items:
        if not isinstance(item, dict):
            continue
        first = item.get("first_seen")
        if first:
            try:
                if now - datetime.fromisoformat(first) >= timedelta(days=7):
                    continue
            except (ValueError, TypeError):
                continue
        url = str(item.get("url", ""))
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
            continue
        keys = ("id", "title", "company", "location", "experience")
        if any(not str(item.get(k, "")).strip() for k in keys) or str(item["id"]) in seen:
            continue
        seen.add(str(item["id"]))
        selected.append({
            "id": str(item["id"])[:80],
            "title": str(item["title"]).strip()[:140],
            "company": str(item["company"]).strip()[:65],
            "location": str(item["location"]).strip()[:140],
            "experience": str(item["experience"]).strip()[:75],
            "url": url,
            "skills": [str(s)[:35] for s in item.get("skills", [])[:4]]
                      if isinstance(item.get("skills", []), list) else [],
        })
    if require_carousel and len(selected) < 9:
        raise RuntimeError("Fewer than 9 verified opportunities; not publishing stale or invented jobs")
    return selected

def load_jobs_feed() -> dict:
    url = os.getenv("JOBS_FEED_URL", DEFAULT_FEED)
    if not url.startswith("https://raw.githubusercontent.com/Harish-2003/AI-Job-Hunter/"):
        raise ValueError("Unexpected job feed URL")
    result = requests.get(url, timeout=25, headers={"Cache-Control": "no-cache"})
    result.raise_for_status()
    return {"jobs": validate_feed(result.json(), require_carousel=False)}

def render_job_carousel(jobs: list[dict], destination: Path, now: datetime) -> list[Path]:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    env = Environment(loader=FileSystemLoader(str(Path(__file__).resolve().parents[1] / "templates")),
                      autoescape=select_autoescape(["html"]))
    template = env.get_template("job_slide.html")
    if len(jobs) != 9:
        raise ValueError("Exactly 9 verified jobs required for a 10-slide carousel")
    destination.mkdir(parents=True, exist_ok=True)
    output = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
            for number in range(1, 11):
                job = jobs[number - 2] if number >= 2 else None
                page.set_content(template.render(index=number, total=10, job=job,
                                                 date=now.strftime("%d %b %Y"),
                                                 jobs_count=len(jobs)), wait_until="load")
                page.evaluate("document.fonts.ready")
                overflow = page.evaluate("""() => [...document.querySelectorAll('.measure')].some(
                    e => e.scrollWidth > e.clientWidth + 3 || e.scrollHeight > e.clientHeight + 3
                )""")
                if overflow:
                    raise ValueError(f"Job slide {number} text overflow")
                file = destination / f"slide_{number:02}.jpg"
                page.screenshot(path=str(file), type="jpeg", quality=90)
                with Image.open(file) as image:
                    if image.size != (1080, 1350):
                        raise ValueError("Invalid JPEG dimensions")
                output.append(file)
        finally:
            browser.close()
    return output

def create_job_directory(site_root: Path, jobs: list[dict], now: datetime) -> None:
    cards = []
    for job in jobs:
        title, company, location, experience, url = (
            html.escape(job[key], quote=True) for key in ("title", "company", "location", "experience", "url")
        )
        cards.append(f'<article><small>{company}</small><h2>{title}</h2>'
                     f'<p>{location} · {experience}</p>'
                     f'<a target="_blank" rel="noopener noreferrer" href="{url}">Apply on employer site ↗</a></article>')
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Career Compass | Job Openings</title>'
            '<style>*{box-sizing:border-box}body{font-family:system-ui,sans-serif;margin:0;'
            'background:#111b23;color:#f6fbf5}main{max-width:1100px;margin:auto;padding:32px 18px}'
            'h1{font-size:clamp(2rem,5vw,4rem)}p{color:#bccbd0}'
            '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}'
            'article{padding:24px;background:#203441;border-radius:18px}'
            'small{color:#beff74;text-transform:uppercase;font-weight:800}'
            'a{display:inline-block;background:#bfff70;color:#17271c;text-decoration:none;'
            'font-weight:800;padding:12px 19px;border-radius:30px}</style></head><body>'
            '<main><p>CAREER COMPASS · INDIA TECH JOBS</p><h1>Explore open roles.</h1>'
            f'<p>Collected {html.escape(now.strftime("%d %b %Y"))} from public employer listings. '
            'Check current availability and eligibility on the employer site.</p>'
            f'<div class="grid">{"".join(cards)}</div></main></body></html>')
    site_root.mkdir(parents=True, exist_ok=True)
    (site_root / "index.html").write_text(page, encoding="utf-8")
