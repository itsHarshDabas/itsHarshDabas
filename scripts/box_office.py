"""Draws the Box Office card from live GitHub data.

Runs in the "Profile graphics" workflow every day:
    GITHUB_TOKEN=... LOGIN=itsHarshDabas python scripts/box_office.py dist/box-office.svg

Locally, render from saved data instead of the API:
    python scripts/box_office.py out.svg --data sample.json
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import sys
import urllib.request
from collections import defaultdict

from cinema import (
    BLUE, COMMON_CSS, DEEP, GREY, ICE, LINE, RED, SILVER, STEEL, WHITE, T,
    frame, svg, text_width, write,
)
from pathlib import Path

API = "https://api.github.com/graphql"
SKIP_LANGS = {"Jupyter Notebook"}  # notebook JSON (outputs, images) would drown out real code


def gql(query: str, token: str) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-box-office"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    if out.get("errors"):
        raise RuntimeError(out["errors"])
    return out["data"]


CAL = "contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}"


def fetch(login: str, token: str) -> dict:
    base = gql(f"""query{{user(login:"{login}"){{
        createdAt
        pullRequests(states:MERGED){{totalCount}}
        repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){{
          totalCount
          nodes{{stargazerCount languages(first:12,orderBy:{{field:SIZE,direction:DESC}}){{edges{{size node{{name}}}}}}}}
        }}
        last:contributionsCollection{{{CAL}}}
    }}}}""", token)["user"]

    start = int(base["createdAt"][:4])
    now = dt.datetime.now(dt.timezone.utc)
    parts = []
    for y in range(start, now.year + 1):
        to = f"{y}-12-31T23:59:59Z" if y < now.year else now.strftime("%Y-%m-%dT%H:%M:%SZ")
        parts.append(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{to}"){{{CAL}}}')
    years = gql(f'query{{user(login:"{login}"){{{" ".join(parts)}}}}}', token)["user"]
    base["years"] = years
    return base


def crunch(raw: dict) -> dict:
    days: dict[str, int] = {}
    lifetime = 0
    for col in raw["years"].values():
        cal = col["contributionCalendar"]
        lifetime += cal["totalContributions"]
        for w in cal["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]

    weeks = [sum(d["contributionCount"] for d in w["contributionDays"])
             for w in raw["last"]["contributionCalendar"]["weeks"]][-52:]
    for w in raw["last"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            days.setdefault(d["date"], d["contributionCount"])

    ordered = sorted(days)
    today = ordered[-1] if ordered else dt.date.today().isoformat()
    # current streak: today counts if it has activity, otherwise start from yesterday
    cur, i = 0, len(ordered) - 1
    if i >= 0 and days[ordered[i]] == 0:
        i -= 1
    while i >= 0 and days[ordered[i]] > 0:
        cur += 1
        i -= 1
    best = run = 0
    prev = None
    for d in ordered:
        day = dt.date.fromisoformat(d)
        if days[d] > 0:
            run = run + 1 if prev and (day - prev).days == 1 and days[prev.isoformat()] > 0 else 1
            best = max(best, run)
        prev = day

    langs: dict[str, int] = defaultdict(int)
    stars = 0
    for repo in raw["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for e in repo["languages"]["edges"]:
            if e["node"]["name"] not in SKIP_LANGS:
                langs[e["node"]["name"]] += e["size"]

    return {
        "lifetime": lifetime,
        "since": raw["createdAt"][:4],
        "current": cur,
        "longest": best,
        "prs": raw["pullRequests"]["totalCount"],
        "stars": stars,
        "repos": raw["repositories"]["totalCount"],
        "weeks": weeks,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
        "date": today,
    }


RAMP = ["#a9cdff", "#6fa6ff", "#4c8dff", "#2f6be0", "#2152b8", "#1a3f8c", "#3a4660"]


def render(s: dict) -> str:
    W, H, uid = 1280, 470, "bo"
    defs, start, end = frame(W, H, uid, top="#060a14", bottom="#03050a",
                             glow=(640, 120, 640, DEEP, 0.4), grain=0.05, vignette=False)
    css = COMMON_CSS + """
    .ph{animation:ph 14s linear infinite;}
    @keyframes ph{from{transform:translateX(0)}to{transform:translateX(1168px)}}
    """
    body = start
    body += f'<circle class="rec" cx="56" cy="58" r="5" fill="{RED}"/>'
    body += T(70, 63, "BOX OFFICE", "m", 14, WHITE, ls=5)
    body += T(W - 56, 63, f"REDRAWN DAILY  ·  LAST CUT {s['date']}", "m", 12.5, GREY, "end", 2)
    body += f'<path d="M56 86H{W - 56}" stroke="{LINE}"/>'

    stats = [
        (f"{s['lifetime']:,}", "CONTRIBUTIONS", f"SINCE {s['since']}"),
        (f"{s['current']}", "CURRENT STREAK", "DAYS IN A ROW"),
        (f"{s['longest']}", "LONGEST STREAK", "BEST RUN, IN DAYS"),
        (f"{s['prs']:,}", "PRS MERGED", "ACROSS GITHUB"),
        (f"{s['stars']:,}", "STARS EARNED", "ON ORIGINAL REPOS"),
        (f"{s['repos']}", "ORIGINAL REPOS", "PUBLIC, NOT FORKS"),
    ]
    colw = (W - 112) / len(stats)
    for i, (num, label, sub) in enumerate(stats):
        cx = 56 + colw * i + colw / 2
        size = 92 if text_width(num, "Bebas", 92, 2) < colw - 24 else 72
        body += "<g>"
        body += T(cx, 178, num, "d", size, WHITE, "middle", 2)
        body += T(cx, 206, label, "m", 12, ICE, "middle", 3)
        body += T(cx, 226, sub, "m", 10, STEEL, "middle", 2)
        body += "</g>"
        if i:
            body += f'<path d="M{56 + colw * i:.0f} 118V226" stroke="{LINE}"/>'

    # the last 52 weeks as a soundtrack waveform
    body += T(56, 264, "THE LAST 52 WEEKS", "m", 11, GREY, ls=3)
    weeks = s["weeks"] or [0]
    peak = max(max(weeks), 1)
    n = len(weeks)
    x0, x1, cy, amp = 56, W - 56, 310, 30
    step = (x1 - x0) / n
    defs += (f'<linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ICE}"/>'
             f'<stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{ICE}"/></linearGradient>')
    body += f'<path d="M{x0} {cy}H{x1}" stroke="{LINE}"/>'
    for i, v in enumerate(weeks):
        h = 3 + (amp * 2 - 3) * math.sqrt(v / peak)
        x = x0 + i * step + step * 0.22
        body += (f'<rect class="wb" x="{x:.1f}" y="{cy - h / 2:.1f}" width="{step * 0.56:.1f}" height="{h:.1f}" '
                 f'rx="2" fill="url(#wg)" opacity="{.35 + .65 * (v > 0):.2f}"/>')
    body += (f'<g class="ph"><rect x="{x0 - 1}" y="{cy - amp - 6}" width="2" height="{amp * 2 + 12}" fill="{WHITE}" opacity=".7"/>'
             f'<rect x="{x0 - 14}" y="{cy - amp - 6}" width="28" height="{amp * 2 + 12}" fill="{ICE}" opacity=".08"/></g>')

    # genres: share of code across original repos
    body += T(56, 376, "GENRES", "m", 11, GREY, ls=3)
    body += T(W - 56, 376, "SHARE OF CODE IN ORIGINAL REPOS  ·  NOTEBOOKS EXCLUDED", "m", 10, STEEL, "end", 2)
    langs = s["langs"]
    total = sum(v for _, v in langs) or 1
    top = langs[:6]
    rest = total - sum(v for _, v in top)
    if rest > 0:
        top.append(("Other", rest))
    bx, bw, by = 56, W - 112, 390
    defs += f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7"/></clipPath>'
    body += f'<rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7" fill="#0b1323"/><g clip-path="url(#bar)">'
    x = bx
    for i, (name, v) in enumerate(top):
        w = bw * v / total
        body += f'<rect x="{x:.1f}" y="{by}" width="{max(w - 2, 0):.1f}" height="14" fill="{RAMP[i]}"/>'
        x += w
    body += "</g>"
    lx = bx
    for i, (name, v) in enumerate(top):
        label = f"{name} {100 * v / total:.1f}%"
        body += f'<rect x="{lx}" y="{424}" width="10" height="10" rx="2" fill="{RAMP[i]}"/>'
        body += T(lx + 16, 433, label, "m", 12, SILVER, ls=0.5)
        lx += 16 + text_width(label, "JBM", 12, 0.5) + 28
    body += end
    return svg(W, H, body, css, defs, "Box office: live GitHub numbers")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "box-office.svg")
    if "--data" in sys.argv:
        raw = json.loads(Path(sys.argv[sys.argv.index("--data") + 1]).read_text())
    else:
        token = os.environ["GITHUB_TOKEN"]
        login = os.environ.get("LOGIN") or os.environ["GITHUB_REPOSITORY_OWNER"]
        raw = fetch(login, token)
    stats = crunch(raw)
    print(json.dumps({k: v for k, v in stats.items() if k != "weeks"}, indent=1))
    write(out, render(stats))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
