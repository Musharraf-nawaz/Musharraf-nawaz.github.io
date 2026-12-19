"""Writes assets/stats.json: the hero numbers (contributions, active days, PRs opened, public repos),
from the same GitHub GraphQL data as city.py. index.html reads this file on load.

Usage: GITHUB_TOKEN=... python3 scripts/stats.py <github-user> <output.json>
"""
import datetime as dt
import json
import os
import sys

from city import fetch

if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN")
    d = fetch(login, token)
    stats = {
        "total": d["total"],
        "active": d["active"],
        "prs": d["prs"],
        "repos": d["repos"],
        "commits": d["commits"],
        "streak": d["streak"],
        "updated": dt.date.today().isoformat(),
    }
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
        f.write("\n")
    print(f"wrote {out}")
