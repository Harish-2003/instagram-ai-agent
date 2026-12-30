"""Publish generated DSA videos directly to Instagram using Meta's upload API."""
from __future__ import annotations
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse

import requests


class ReelPublisher:
    def __init__(self, token=None, user_id=None, session=None):
        self.token = token or os.getenv("INSTAGRAM_ACCESS_TOKEN")
        self.user_id = user_id or os.getenv("INSTAGRAM_USER_ID")
        if not self.token or not self.user_id or not self.user_id.isdigit():
            raise RuntimeError("Set INSTAGRAM_ACCESS_TOKEN and numeric INSTAGRAM_USER_ID in repository secrets.")
        self.base = "https://graph.facebook.com/v25.0"
        self.session = session or requests.Session()

    def request(self, method, endpoint, *, data=None, params=None):
        # No token in URLs or exception output.
        try:
            r = self.session.request(method, f"{self.base}/{endpoint}",
                headers={"Authorization": f"Bearer {self.token}"},
                data=data, params=params, timeout=45, allow_redirects=False)
            payload = r.json()
        except (requests.RequestException, ValueError):
            raise RuntimeError("Instagram Graph API connection or response failed") from None
        if not r.ok or "error" in payload:
            error = payload.get("error", {})
            raise RuntimeError(f"Instagram Graph API HTTP {r.status_code}, code {error.get('code')}, subcode {error.get('error_subcode')}")
        return payload

    def status(self, container):
        if not str(container).isdigit():
            raise ValueError("Invalid Instagram container ID")
        return self.request("GET", container, params={"fields":"status_code"}).get("status_code")

    def wait(self, container, attempts=60, interval=5):
        for _ in range(attempts):
            state = self.status(container)
            if state in ("FINISHED", "PUBLISHED"):
                return state
            if state in ("ERROR", "EXPIRED"):
                raise RuntimeError(f"Instagram media container {state}")
            time.sleep(interval)
        raise TimeoutError("Instagram media processing timed out")

    def create_upload(self, video: Path, caption: str):
        result = self.request("POST", f"{self.user_id}/media",
            data={"media_type":"REELS","upload_type":"resumable","caption":caption[:2200]})
        container = str(result["id"])
        uri = result.get("uri", "")
        u = urlparse(uri)
        if not container.isdigit() or u.scheme != "https" or u.netloc != "rupload.facebook.com" or not re.fullmatch(r"/ig-api-upload/(?:v\d+\.\d+/)?\d+", u.path) or not u.path.endswith("/"+container) or u.query or u.fragment:
            raise RuntimeError("Instagram did not return a trusted resumable-upload URL")
        try:
            with video.open("rb") as stream:
                r = self.session.post(uri, data=stream, headers={
                    "Authorization":f"OAuth {self.token}",
                    "offset":"0", "file_size":str(video.stat().st_size),
                    "Content-Type":"application/octet-stream"},
                    timeout=300, allow_redirects=False)
                payload = r.json()
        except (requests.RequestException, ValueError):
            raise RuntimeError("Instagram video upload failed") from None
        if not r.ok or payload.get("success") is not True:
            raise RuntimeError(f"Instagram upload rejected (HTTP {r.status_code})")
        return container

    def publish(self, container):
        return str(self.request("POST", f"{self.user_id}/media_publish",
            data={"creation_id":container})["id"])


def persist_history(path: Path, history: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(history, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    tmp.replace(path)
    # The pending state must survive a runner crash or an uncertain API response.
    if os.getenv("GITHUB_ACTIONS") == "true":
        def git(*args):
            subprocess.run(["git", *args],check=True)
        git("config","user.name","github-actions[bot]")
        git("config","user.email","41898282+github-actions[bot]@users.noreply.github.com")
        git("add","--",str(path))
        if subprocess.run(["git","diff","--cached","--quiet","--",str(path)]).returncode == 1:
            git("commit","-m","Record Instagram Reel checkpoint [skip ci]","--",str(path))
            git("push")


def publish_reel(video: Path, script: dict, publisher: ReelPublisher, history_path=Path("data/instagram_reels.json"), save=persist_history, prepare=True):
    history = json.loads(history_path.read_text()) if history_path.exists() else {}
    if not isinstance(history, dict):
        raise ValueError("Invalid Instagram Reel history")
    topic = script["title"]
    if not isinstance(topic,str) or not topic.strip():
        raise ValueError("Missing topic")
    key = topic.strip().casefold()
    entry = history.get(key)
    if entry and entry["state"] == "published":
        print(f"Instagram Reel already published: {topic}", flush=True)
        return entry.get("media_id")
    if entry and entry["state"] == "publishing":
        # A prior attempt may have reached Meta but lost its response.
        # Never submit a second publish automatically in that case.
        if publisher.status(entry["container_id"]) == "PUBLISHED":
            entry["state"] = "published"
            save(history_path, history)
            print(f"Recovered previously published Reel: {topic}", flush=True)
            return entry.get("media_id")
        raise RuntimeError(f"Uncertain previous publish for {topic}; check the Instagram account and container before clearing its checkpoint.")
    if entry and entry["state"] != "ready":
        raise RuntimeError("Invalid Instagram Reel checkpoint")
    if not entry:
        caption = (script["caption"] + "\n\n" + " ".join(script["tags"]))[:2200]
        if prepare:
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder)/"instagram.mp4"
                # Keep the verified visuals, convert audio to Meta's 48kHz/128kbps AAC.
                subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",str(video),
                    "-map","0:v:0","-map","0:a:0","-c:v","copy","-c:a","aac","-ar","48000","-b:a","128k",
                    "-movflags","+faststart","-use_editlist","0",str(path)],check=True)
                if not 0 < path.stat().st_size <= 300_000_000:
                    raise ValueError("Reel exceeds configured upload size limit")
                container = publisher.create_upload(path,caption)
        else:
            container = publisher.create_upload(video,caption)
        entry = {"topic":topic,"state":"ready","container_id":container}
        history[key] = entry
        save(history_path, history)
    container = entry["container_id"]
    status = publisher.wait(container)
    if status == "PUBLISHED":
        entry["state"] = "published"
        save(history_path, history)
        return entry.get("media_id")
    entry["state"] = "publishing"
    save(history_path, history)
    media_id = publisher.publish(container)
    entry.update(state="published", media_id=media_id)
    save(history_path, history)
    print(f"Instagram Reel published: {topic}, media ID {media_id}",flush=True)
    return media_id
