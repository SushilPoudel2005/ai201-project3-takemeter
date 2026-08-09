#!/usr/bin/env python3
"""
scrape_reddit.py — collect public r/nba comments into a CSV for hand-labeling.

Reddit blocked the old unauthenticated `.json` endpoints, so this uses the official
API via PRAW with a FREE read-only "script" app (setup below, ~2 min, no cost).
We only read PUBLIC content.

--------------------------------------------------------------------------------
ONE-TIME SETUP
--------------------------------------------------------------------------------
1. Log in at https://www.reddit.com/prefs/apps  ->  "create another app..."
2. Choose type "script". Name: takemeter. redirect uri: http://localhost:8080
3. Create it. Copy:
     - client_id     = the string under the app name (looks like "aBc12...")
     - client_secret = the "secret" field
4. Export them (or paste into the CONFIG block below):
     export REDDIT_CLIENT_ID=xxxx
     export REDDIT_CLIENT_SECRET=yyyy
5. pip install -r requirements.txt

--------------------------------------------------------------------------------
RUN
--------------------------------------------------------------------------------
    python scripts/scrape_reddit.py --target 300 --out data/nba_takes_raw.csv

Output columns: text, label, notes, thread_type, permalink
  - `label` / `notes` are BLANK on purpose — you fill them in by hand with:
        analysis | hot_take | reaction
  - `thread_type` (postgame/game/discussion/other) hints at which label a thread
    skews toward, so you can chase underrepresented labels in a second pass.
"""

import argparse
import csv
import html
import os
import re
import sys
from collections import Counter

try:
    import praw
except ImportError:
    sys.exit("praw not installed. Run:  pip install -r requirements.txt")

# --- CONFIG: env vars preferred; you may hardcode here instead (do NOT commit secrets) ---
CLIENT_ID = os.environ.get("REDDIT_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("REDDIT_CLIENT_SECRET", "")
USER_AGENT = "python:takemeter-project3:v1.0 (educational classification project)"

THREAD_HINTS = [
    ("postgame", re.compile(r"post[\s-]?game thread", re.I)),
    ("game", re.compile(r"\bgame thread\b", re.I)),
    ("discussion", re.compile(r"discussion|daily|debate|highlight|analysis", re.I)),
]

MIN_LEN, MAX_LEN = 20, 700
JUNK = re.compile(
    r"^(\[deleted\]|\[removed\])$|^https?://\S+$|^!\w+|i am a bot|^\s*$", re.I
)


def thread_type(title):
    for name, pat in THREAD_HINTS:
        if pat.search(title or ""):
            return name
    return "other"


def clean(text):
    text = html.unescape(text or "").replace("\n", " ").replace("\r", " ")
    return re.sub(r"\s+", " ", text).strip()


def usable(text):
    if not (MIN_LEN <= len(text) <= MAX_LEN):
        return False
    if JUNK.search(text):
        return False
    ascii_ratio = sum(c.isascii() for c in text) / max(len(text), 1)
    return ascii_ratio >= 0.9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subreddit", default="nba")
    ap.add_argument("--target", type=int, default=300)
    ap.add_argument("--per-thread", type=int, default=40)
    ap.add_argument("--out", default="data/nba_takes_raw.csv")
    args = ap.parse_args()

    if not CLIENT_ID or not CLIENT_SECRET:
        sys.exit("Missing REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET. See setup at top of file.")

    reddit = praw.Reddit(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        user_agent=USER_AGENT,
    )
    reddit.read_only = True
    sub = reddit.subreddit(args.subreddit)
    print(f"Collecting from r/{args.subreddit}, target {args.target}...")

    # Diverse listings -> diverse thread types -> diverse labels.
    submissions = {}
    for gen in (sub.hot(limit=40), sub.top(time_filter="day", limit=40),
                sub.top(time_filter="week", limit=40)):
        for s in gen:
            if not s.stickied:
                submissions[s.id] = s
    print(f"Found {len(submissions)} unique threads.")

    rows, seen = [], set()
    for s in submissions.values():
        if len(rows) >= args.target:
            break
        ttype = thread_type(s.title)
        print(f"[{len(rows)}/{args.target}] {ttype:10s} {s.title[:60]}")
        try:
            s.comments.replace_more(limit=0)  # skip "load more" stubs
            per = 0
            for c in s.comments.list():
                if per >= args.per_thread or len(rows) >= args.target:
                    break
                body = clean(getattr(c, "body", ""))
                if not usable(body) or body.lower() in seen:
                    continue
                seen.add(body.lower())
                rows.append({
                    "text": body, "label": "", "notes": "",
                    "thread_type": ttype,
                    "permalink": "https://reddit.com" + c.permalink,
                })
                per += 1
        except Exception as e:
            print(f"  skipped thread: {e}", file=sys.stderr)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["text", "label", "notes", "thread_type", "permalink"])
        w.writeheader()
        w.writerows(rows)

    print(f"\nWrote {len(rows)} comments to {args.out}")
    print("Thread-type mix (label-diversity proxy):", dict(Counter(r["thread_type"] for r in rows)))
    print("\nNext: open the CSV, drop junk rows, fill `label` with analysis | hot_take | reaction")


if __name__ == "__main__":
    main()
