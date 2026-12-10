#!/usr/bin/env python3
"""Reddit lead-gen scanner for the Job-Search Agent.

Scans job-hunting subreddits for high-intent posts (people whose resumes
aren't getting interviews) and outputs a prospects report for cold outreach.

Usage:
    python3 reddit_leadgen.py [--hours 72] [--out data/reddit_prospects.md]

Rules:
- Unauthenticated reddit JSON, ~1 request per sub with 2s sleep (polite).
- Personalize every outreach; never mass-DM. See reddit_outreach_templates.md.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timedelta, timezone

import requests

SUBS = ["resumes", "jobs", "cscareerquestions", "jobsearchhacks", "GetEmployed"]

# Title matches count double (stronger intent than body matches)
TITLE_KEYWORDS = [
    "no interview", "no interviews", "not getting", "rejected", "ghosted",
    "no response", "no callback", "no callbacks", "cant get", "can't get",
    "keep getting rejected", "hundreds of applications", "300 applications",
    "200 applications", "500 applications", "resume help", "roast my resume",
]
BODY_KEYWORDS = TITLE_KEYWORDS + [
    "applied to", "applying to", "been applying", "no luck", "zero interviews",
    "never hear back", "silent", "at my wits end", "giving up",
]

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HEADERS = {"User-Agent": UA}
# reddit.com blocks unauthenticated scraping (403). Official free route:
# a Reddit "script" app -> client_credentials OAuth -> oauth.reddit.com.
# Setup: reddit.com/prefs/apps -> "script" app -> set REDDIT_CLIENT_ID /
# REDDIT_CLIENT_SECRET env vars (or ~/.reddit_oauth.json).
OAUTH_URL = "https://oauth.reddit.com"
STATE_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "reddit_seen.json")

SETUP_GUIDE = """
No Reddit OAuth credentials found. Two options:

A) Manual (works today, ~15 min/day):
   Browse r/resumes + r/jobsearchhacks sorted by New, pick 3-5 posts where
   people say they get no interviews, send each a personalized DM.

B) Automated (2 min setup, then run this script daily):
   1. Log into reddit.com -> Preferences -> "are you a developer? create an app"
   2. Create a "script" type app (name: leadgen, redirect: http://localhost:8080)
   3. Copy client id + secret into:
      export REDDIT_CLIENT_ID=xxx
      export REDDIT_CLIENT_SECRET=yyy
   4. Re-run this script.
""".strip()


def get_oauth_token() -> str | None:
    cid = os.getenv("REDDIT_CLIENT_ID")
    sec = os.getenv("REDDIT_CLIENT_SECRET")
    if not cid or not sec:
        return None
    r = requests.post("https://www.reddit.com/api/v1/access_token",
                      auth=(cid, sec),
                      data={"grant_type": "client_credentials"},
                      headers=HEADERS, timeout=15)
    r.raise_for_status()
    return r.json()["access_token"]


def load_seen() -> set[str]:
    try:
        with open(STATE_PATH) as f:
            return set(json.load(f))
    except (OSError, ValueError):
        return set()


def save_seen(seen: set[str]) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w") as f:
        json.dump(sorted(seen), f, indent=2)


def scan_sub(sub: str, cutoff: datetime, token: str) -> list[dict]:
    url = f"{OAUTH_URL}/r/{sub}/new?limit=100"
    hdrs = {**HEADERS, "Authorization": f"Bearer {token}"}
    try:
        resp = requests.get(url, headers=hdrs, timeout=20)
        resp.raise_for_status()
        posts = resp.json()["data"]["children"]
    except Exception as e:
        print(f"[skip] r/{sub}: {type(e).__name__}", flush=True)
        return []
    hits = []
    for p in posts:
        d = p["data"]
        created = datetime.fromtimestamp(d.get("created_utc", 0), tz=timezone.utc)
        if created < cutoff:
            continue
        title = (d.get("title") or "").lower()
        body = (d.get("selftext") or "").lower()
        if d.get("removed_by_category") or not d.get("author"):
            continue
        t_matches = [k for k in TITLE_KEYWORDS if k in title]
        b_matches = [k for k in BODY_KEYWORDS if k in body]
        if not t_matches and not b_matches:
            continue
        hits.append({
            "id": d["id"],
            "sub": sub,
            "title": (d.get("title") or "")[:120],
            "author": d["author"],
            "url": f"https://www.reddit.com{d.get('permalink', '')}",
            "created": created,
            "score": len(t_matches) * 2 + len(b_matches),
            "why": (t_matches + b_matches)[:5],
        })
    return hits


def render_md(hits: list[dict], out_path: str) -> None:
    hits.sort(key=lambda h: (-h["score"], h["created"]))
    lines = [
        "# Reddit Prospects — Job-Search Agent",
        "",
        f"Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} · {len(hits)} prospects",
        "",
        "| # | Sub | Title | Author | Age(h) | Intent | Link | Why |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, h in enumerate(hits, 1):
        age = max(0, (datetime.now(timezone.utc) - h["created"]).total_seconds() / 3600)
        lines.append(
            f"| {i} | r/{h['sub']} | {h['title']} | u/{h['author']} "
            f"| {age:.0f} | {h['score']} | [post]({h['url']}) | {', '.join(h['why'])} |"
        )
    lines += [
        "",
        "Outreach: reddit DM first (personalized, free-for-feedback offer), "
        "email only if public on profile. Templates: reddit_outreach_templates.md",
    ]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    print(f"wrote {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=72)
    ap.add_argument("--out", default=os.path.join(
        os.path.dirname(__file__), "..", "data",
        f"reddit_prospects_{datetime.now().strftime('%Y-%m-%d')}.md"))
    args = ap.parse_args()

    token = get_oauth_token()
    if not token:
        print(SETUP_GUIDE)
        raise SystemExit(2)

    cutoff = datetime.now(timezone.utc) - timedelta(hours=args.hours)
    seen = load_seen()
    hits = []
    for sub in SUBS:
        for h in scan_sub(sub, cutoff, token):
            if h["id"] in seen:
                continue
            hits.append(h)
            seen.add(h["id"])
        time.sleep(2)

    print(f"scanned {len(SUBS)} subs, {len(hits)} new prospects")
    render_md(hits, args.out)
    save_seen(seen)


if __name__ == "__main__":
    main()
