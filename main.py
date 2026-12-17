"""Generate concept or ten-slide jobs carousels for preview and publishing."""
from __future__ import annotations
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from insta_agent.content import demo_post, generate_post
from insta_agent.history import load_history, pick_topic
from insta_agent.renderer import render_carousel
from insta_agent.hosting import make_pages_bundle


def main() -> int:
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("concepts","jobs"), default=os.getenv("CONTENT_MODE","concepts"))
    parser.add_argument("--demo", action="store_true", help="Render without an API key")
    parser.add_argument("--topic", default=None, help="Override the topic")
    parser.add_argument("--output", default="output")
    parser.add_argument("--history", default="data/history.json")
    args = parser.parse_args()
    if args.mode == "jobs":
        from insta_agent.job_posts import load_jobs_feed, render_job_carousel, create_job_directory
        if args.demo:
            raise RuntimeError("Job mode cannot use fabricated demonstration listings")
        now = datetime.now(ZoneInfo("Asia/Kolkata"))
        feed = load_jobs_feed()
        past = load_history(Path(args.history))
        posted_ids = {job_id for entry in past for job_id in entry.get("job_ids", [])}
        from linkedin_publish import company_key, valid_link
        fresh_jobs = []
        companies = set()
        for job in feed["jobs"]:
            company = company_key(job["company"])
            if job["id"] in posted_ids or company in companies or not valid_link(job["url"]):
                continue
            fresh_jobs.append(job)
            companies.add(company)
            if len(fresh_jobs) == 9:
                break
        if len(fresh_jobs) < 9:
            create_job_directory(Path("site"), feed["jobs"], now)
            Path("site/.nojekyll").touch()
            dest = Path(args.output) / "post-directory-only"
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "post.json").write_text(json.dumps({"skip_publish": True}), encoding="utf-8")
            print("Directory refreshed; fewer than nine unposted jobs, skipping Instagram")
            return 0
        slug = f"post-{now:%Y%m%d}-{os.getenv('GITHUB_RUN_ID', now.strftime('%H%M%S'))}"
        dest = Path(args.output) / slug
        files = render_job_carousel(fresh_jobs[:9], dest, now)
        topic = f"India tech jobs {now.date().isoformat()}"
        caption = ("New India tech opportunities found on employer job boards. "
                   "Swipe for 9 job openings, then use the clickable job directory linked in our bio "
                   "to view openings and apply. Verify details on each employer's website. "
                   "#TechJobs #IndiaHiring #SoftwareEngineering #AIJobs #JobUpdates")
        manifest = {"slug": slug, "is_demo": False, "date": now.date().isoformat(),
                    "topic": topic, "caption": caption, "mode": "jobs",
                    "job_ids": [job["id"] for job in fresh_jobs[:9]]}
        (dest / "post.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        make_pages_bundle(files, Path("site"), slug)
        create_job_directory(Path("site"), feed["jobs"], now)
        print(f"Generated {len(files)} job slides and {len(feed['jobs'])} clickable job listings")
        return 0
    history = load_history(Path(args.history))
    topic = args.topic or pick_topic(history)
    used = {str(e.get("topic", "")).casefold() for e in history}
    if not args.demo and topic.casefold() in used:
        raise RuntimeError("Topic was already published")
    post = demo_post() if args.demo else generate_post(topic, [e.get("topic", "") for e in history])
    if not args.demo and post.topic.casefold() in used:
        raise RuntimeError("AI returned a previously published topic")
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    stamp = now.strftime("%Y%m%d")
    run_id = os.getenv("GITHUB_RUN_ID", now.strftime("%H%M%S"))
    slug = f"post-{stamp}-{run_id}"
    dest = Path(args.output) / slug
    files = render_carousel(post, dest)
    manifest = {"slug": slug, "is_demo": args.demo, "date": now.date().isoformat(),
                "topic": post.topic, "caption": post.caption, "slides": [vars(s) for s in post.slides]}
    (dest / "post.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    make_pages_bundle(files, Path("site"), slug)
    print(f"Generated {len(files)} slides at {dest}; no Instagram post published by generator")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
