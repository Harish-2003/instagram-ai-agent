"""Publish public job listings to LinkedIn; preview by default."""
import json
import os
import re
import unicodedata
from pathlib import Path
import requests
from insta_agent.job_posts import load_jobs_feed

HISTORY = Path("data/linkedin_history.json")

def company_key(name):
    name = unicodedata.normalize("NFKC", name).casefold()
    return re.sub(r"[^\w]+", "", name)

def valid_link(url):
    try:
        with requests.get(url, timeout=(5, 10), allow_redirects=True, stream=True,
                          headers={"User-Agent": "Mozilla/5.0"}) as response:
            return 200 <= response.status_code < 300 and response.url.startswith("https://")
    except requests.RequestException:
        return False

def select(jobs, seen, check_link=valid_link):
    text = "Today's tech job openings | CareerCompass\n\n"
    ids = []
    companies = set()
    for job in jobs:
        company = company_key(job["company"])
        if job["id"] in seen or job["id"] in ids or company in companies:
            continue
        line = f'{job["title"]} — {job["company"]}\n{job["location"]} | {job["experience"]}\nApply: {job["url"]}\n\n'
        if len(text + line) > 2700:
            continue
        if not check_link(job['url']):
            continue
        text += line
        companies.add(company)
        ids.append(job["id"])
        if len(ids) == 9:
            break
    return text + "Verify eligibility on the employer website.\n#TechJobs #IndiaHiring #CareerCompass", ids

def main():
    seen = set(json.loads(HISTORY.read_text())) if HISTORY.exists() else set()
    text, ids = select(load_jobs_feed()["jobs"], seen)
    if not ids:
        print("No new jobs; skipping.")
        return
    if os.getenv("ENABLE_LINKEDIN_PUBLISH") != "true":
        print(text)
        return
    token = os.environ["LINKEDIN_ACCESS_TOKEN"]
    headers = {"Authorization": "Bearer " + token}
    user = requests.get("https://api.linkedin.com/v2/userinfo", headers=headers, timeout=30)
    user.raise_for_status()
    author = "urn:li:person:" + user.json()["sub"]
    payload = {"author": author, "lifecycleState": "PUBLISHED",
        "specificContent": {"com.linkedin.ugc.ShareContent": {
            "shareCommentary": {"text": text}, "shareMediaCategory": "NONE"}},
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}}
    response = requests.post("https://api.linkedin.com/v2/ugcPosts", headers={**headers,
        "X-Restli-Protocol-Version": "2.0.0"}, json=payload, timeout=30)
    response.raise_for_status()
    HISTORY.parent.mkdir(exist_ok=True)
    HISTORY.write_text(json.dumps(sorted(seen.union(ids)), indent=2) + "\n")
    print("LinkedIn post published.")

if __name__ == "__main__":
    main()
