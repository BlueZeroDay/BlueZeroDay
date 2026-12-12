#!/usr/bin/env python3
"""
BlueZeroDay // telemetry forge
Pulls live data from the GitHub GraphQL API and renders every stats card of the
profile as self-hosted animated SVG — no third-party card services.

    GITHUB_TOKEN=... python3 scripts/generate_stats.py --out dist
    python3 scripts/generate_stats.py --demo --out preview   # sample data, offline

Token: METRICS_TOKEN (a classic PAT with read:user, optional, adds private
contribution counts) or the workflow's GITHUB_TOKEN.
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "BlueZeroDay"
PINNED = ["software-engineering", "tnavista", "espesial-topic", "my-personal-project"]

GREEN = "#00ff41"
MINT = "#9ad9a4"
MUTED = "#4a7a52"
BG = "#030603"
LINE = "#0b3d12"
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"

# --------------------------------------------------------------------- data
QUERY = """
query($login: String!) {
  user(login: $login) {
    login name createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name description stargazerCount forkCount
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch_live():
    token = os.environ.get("METRICS_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("set GITHUB_TOKEN or METRICS_TOKEN, or use --demo")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-telemetry"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    u = payload["data"]["user"]
    repos = u["repositories"]["nodes"]
    langs = {}
    for repo in repos:
        for e in repo["languages"]["edges"]:
            n = e["node"]
            langs.setdefault(n["name"], [0, n["color"] or MINT])
            langs[n["name"]][0] += e["size"]
    cc = u["contributionsCollection"]
    days = [
        (d["date"], d["contributionCount"])
        for w in cc["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]
    return {
        "login": u["login"],
        "created": u["createdAt"][:10],
        "followers": u["followers"]["totalCount"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "languages": langs,
        "days": days,
        "repo_list": {
            r["name"]: {
                "description": r["description"] or "",
                "stars": r["stargazerCount"],
                "forks": r["forkCount"],
                "lang": (r["primaryLanguage"] or {}).get("name"),
                "color": (r["primaryLanguage"] or {}).get("color") or MINT,
            }
            for r in repos
        },
    }


def fetch_demo():
    rnd = random.Random(1337)
    today = dt.date.today()
    start = today - dt.timedelta(days=today.weekday() + 1 + 52 * 7)
    days, d = [], start
    while d <= today:
        burst = 1.0 + 1.6 * math.sin(d.toordinal() / 19) ** 2
        active = rnd.random() < (0.72 if d.weekday() < 5 else 0.45)
        days.append((d.isoformat(), int(rnd.expovariate(1 / (2.4 * burst))) + 1 if active else 0))
        d += dt.timedelta(days=1)
    for i in range(1, 13):  # a live streak at the end
        days[-i] = (days[-i][0], max(days[-i][1], rnd.randint(1, 9)))
    return {
        "login": LOGIN, "created": "2023-02-14", "followers": 5, "prs": 23, "issues": 11,
        "repos": 14, "stars": 31, "commits": 612,
        "languages": {
            "Python": [512000, "#3572A5"], "Shell": [140000, "#89e051"], "C": [88000, "#555555"],
            "JavaScript": [61000, "#f1e05a"], "HTML": [40000, "#e34c26"], "Assembly": [21000, "#6E4C13"],
            "CSS": [12000, "#563d7c"],
        },
        "days": days,
        "repo_list": {
            n: {"description": "Sample description — synced from GitHub on every run.",
                "stars": rnd.randint(0, 12), "forks": rnd.randint(0, 4),
                "lang": l, "color": c}
            for n, l, c in zip(PINNED, ["Python", "Python", "Shell", "C"],
                               ["#3572A5", "#3572A5", "#89e051", "#555555"])
        },
    }


# ------------------------------------------------------------------ helpers
def k(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def streaks(days):
    today = days[-1][0]
    cur = longest = run = 0
    cur_start = long_start = long_end = run_start = None
    for date, c in days:
        if c > 0:
            if run == 0:
                run_start = date
            run += 1
            if run > longest:
                longest, long_start, long_end = run, run_start, date
        else:
            run = 0
    # current streak: count back from today (today may still be empty)
    seq = days[::-1]
    if seq[0][1] == 0 and seq[0][0] == today:
        seq = seq[1:]
    for date, c in seq:
        if c == 0:
            break
        cur += 1
        cur_start = date
    return cur, cur_start, longest, long_start, long_end


def fmt(date):
    return dt.date.fromisoformat(date).strftime("%b %d") if date else "—"


def card(w, h, title, tag, inner, extra_css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<defs>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".22"/></pattern>
  <radialGradient id="bgg" cx="20%" cy="0%" r="120%"><stop offset="0" stop-color="#07210c"/><stop offset=".6" stop-color="{BG}"/></radialGradient>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .t {{ font-size: 13px; letter-spacing: 3px; fill: {GREEN}; font-weight: 700; }}
  .tag {{ font-size: 11px; letter-spacing: 2px; fill: {MUTED}; }}
  .in {{ animation: in .7s cubic-bezier(.2,.8,.2,1) both; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(8px); }} }}
  .blink {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  {extra_css}
</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="url(#bgg)" stroke="{GREEN}" stroke-opacity=".35"/>
<path d="M14 2h60M2 14v30" stroke="{GREEN}" stroke-width="2"/>
<path d="M{w-14} {h-2}h-60M{w-2} {h-14}v-30" stroke="{GREEN}" stroke-width="2"/>
<text class="t" x="26" y="34"><tspan class="blink">▌</tspan> {escape(title)}</text>
<text class="tag" x="{w-26}" y="34" text-anchor="end">{escape(tag)}</text>
<line x1="26" y1="48" x2="{w-26}" y2="48" stroke="{GREEN}" stroke-opacity=".15"/>
<g fill="{MINT}">{inner}</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="url(#scan)"/>
</svg>"""


def icon(name, x, y, s=16, color=GREEN):
    """Tiny line icons drawn in a 16x16 box."""
    p = {
        "star": "M8 1.5l2 4.3 4.6.5-3.4 3.1 1 4.6L8 11.7 3.8 14l1-4.6L1.4 6.3 6 5.8z",
        "commit": "M8 5a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM1 8h4M11 8h4",
        "pr": "M4 3v10M12 7v6M4 3a1.5 1.5 0 1 0 0 .1M12 7c0-2-1-3-3-3H7M8 2.5 6.5 4 8 5.5",
        "issue": "M8 1.5a6.5 6.5 0 1 1 0 13 6.5 6.5 0 0 1 0-13zM8 5v4M8 11v.5",
        "repo": "M3 2h9a1 1 0 0 1 1 1v10H4.5A1.5 1.5 0 0 1 3 11.5zM3 11.5A1.5 1.5 0 0 1 4.5 10H13",
        "user": "M8 2a3 3 0 1 1 0 6 3 3 0 0 1 0-6zM2.5 14c.5-3 3-4.5 5.5-4.5s5 1.5 5.5 4.5",
        "fork": "M4 2.5a1.5 1.5 0 1 1 0 .1M12 2.5a1.5 1.5 0 1 1 0 .1M8 13.5a1.5 1.5 0 1 1 0 .1M4 4v2c0 1.5 1 2 2.5 2h3c1.5 0 2.5-.5 2.5-2V4M8 8v4",
        "bolt": "M9 1 3 9h4l-1 6 6-8H8z",
    }[name]
    sc = s / 16
    return (f'<path d="{p}" transform="translate({x},{y}) scale({sc})" fill="none" stroke="{color}" '
            f'stroke-width="{1.4 / sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


# -------------------------------------------------------------- stats card
def stats_card(d):
    score = d["commits"] + 3 * d["prs"] + d["issues"] + 4 * d["stars"] + 2 * d["followers"]
    tiers = [(3000, "S+"), (1500, "S"), (800, "A+"), (400, "A"), (150, "B+"), (0, "B")]
    grade = next(g for t, g in tiers if score >= t)
    pct = min(1, math.log10(score + 1) / math.log10(5000))
    total_year = sum(c for _, c in d["days"])
    rows = [
        ("commit", "Commits (1y)", d["commits"]),
        ("pr", "Pull requests", d["prs"]),
        ("issue", "Issues", d["issues"]),
        ("star", "Stars earned", d["stars"]),
        ("repo", "Repositories", d["repos"]),
        ("user", "Followers", d["followers"]),
    ]
    out = []
    for i, (ic, label, val) in enumerate(rows):
        y = 78 + i * 28
        out.append(
            f'<g class="in" style="animation-delay:{.15 + i * .12:.2f}s">{icon(ic, 26, y - 12, 15)}'
            f'<text x="52" y="{y}" font-size="13">{label}</text>'
            f'<text x="300" y="{y}" font-size="14" font-weight="700" fill="{GREEN}" text-anchor="end">{k(val)}</text>'
            f'<line x1="52" y1="{y + 9}" x2="300" y2="{y + 9}" stroke="{GREEN}" stroke-opacity=".07"/></g>'
        )
    R = 62
    C = 2 * math.pi * R
    cx, cy = 455, 150
    ring = f"""
<g>
  <circle cx="{cx}" cy="{cy}" r="{R + 14}" fill="none" stroke="{GREEN}" stroke-opacity=".12" stroke-dasharray="2 5"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="30s" repeatCount="indefinite"/></circle>
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{LINE}" stroke-width="9"/>
  <circle class="ring" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GREEN}" stroke-width="9" stroke-linecap="round" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C * (1 - pct):.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#glow)"/>
  <text x="{cx}" y="{cy + 14}" text-anchor="middle" font-size="44" font-weight="800" fill="{GREEN}" filter="url(#glow)">{grade}</text>
  <text x="{cx}" y="{cy + 38}" text-anchor="middle" font-size="10" letter-spacing="4" fill="{MUTED}">RANK</text>
</g>
<text x="{cx}" y="{cy + 98}" text-anchor="middle" font-size="11" letter-spacing="1" fill="{MINT}">{k(total_year)} contributions · 1y</text>"""
    css = f".ring{{animation:ring 2.2s cubic-bezier(.2,.8,.2,1) both .3s}}@keyframes ring{{from{{stroke-dashoffset:{C:.1f}}}}}"
    return card(600, 270, "OPERATOR TELEMETRY", f"@{d['login'].lower()}", "".join(out) + ring, css)


# ---------------------------------------------------------- languages card
def languages_card(d):
    items = sorted(d["languages"].items(), key=lambda kv: -kv[1][0])[:8]
    total = sum(v[0] for _, v in items) or 1
    W0, W1 = 26, 574
    x = W0
    bar = []
    for i, (name, (size, color)) in enumerate(items):
        w = (W1 - W0) * size / total
        bar.append(f'<rect class="grow" style="animation-delay:{i * .08:.2f}s" x="{x:.1f}" y="66" width="{max(w - 2, 1):.1f}" height="12" rx="2" fill="{color}"/>')
        x += w
    rows = []
    for i, (name, (size, color)) in enumerate(items):
        col, row = i % 2, i // 2
        bx, by = 26 + col * 284, 112 + row * 38
        p = 100 * size / total
        rows.append(
            f'<g class="in" style="animation-delay:{.3 + i * .08:.2f}s">'
            f'<circle cx="{bx + 6}" cy="{by - 4}" r="5" fill="{color}"/>'
            f'<text x="{bx + 20}" y="{by}" font-size="13">{escape(name)}</text>'
            f'<text x="{bx + 262}" y="{by}" font-size="13" font-weight="700" fill="{GREEN}" text-anchor="end">{p:.1f}%</text>'
            f'<rect x="{bx + 20}" y="{by + 8}" width="242" height="3" rx="1.5" fill="{LINE}"/>'
            f'<rect class="grow" style="animation-delay:{.4 + i * .08:.2f}s" x="{bx + 20}" y="{by + 8}" width="{242 * p / 100:.1f}" height="3" rx="1.5" fill="{color}"/></g>'
        )
    css = ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both}@keyframes grow{from{transform:scaleX(0)}}"
    return card(600, 270, "LANGUAGE MATRIX", f"{len(d['languages'])} languages", "".join(bar + rows), css)


# ------------------------------------------------------------- streak card
def streak_card(d):
    cur, cur_s, longest, ls, le = streaks(d["days"])
    total = sum(c for _, c in d["days"])
    W, H = 1000, 236
    cx, cy, R = W / 2, 144, 54
    C = 2 * math.pi * R
    frac = min(1, cur / max(longest, 1))

    def col(x, big, label, sub, delay):
        return (f'<g class="in" style="animation-delay:{delay}s">'
                f'<text x="{x}" y="136" text-anchor="middle" font-size="40" font-weight="800" fill="{GREEN}" filter="url(#glow)">{big}</text>'
                f'<text x="{x}" y="166" text-anchor="middle" font-size="12" letter-spacing="3" fill="{MINT}">{label}</text>'
                f'<text x="{x}" y="188" text-anchor="middle" font-size="11" fill="{MUTED}">{sub}</text></g>')

    first, last = d["days"][0][0], d["days"][-1][0]
    inner = (
        col(180, k(total), "CONTRIBUTIONS", f"{fmt(first)} — {fmt(last)}", .1)
        + col(820, longest, "LONGEST STREAK", f"{fmt(ls)} — {fmt(le)}", .3)
        + f'<line x1="330" y1="80" x2="330" y2="185" stroke="{GREEN}" stroke-opacity=".15"/>'
        + f'<line x1="670" y1="80" x2="670" y2="185" stroke="{GREEN}" stroke-opacity=".15"/>'
        + f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{LINE}" stroke-width="7"/>'
        + f'<circle class="ring" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{GREEN}" stroke-width="7" stroke-linecap="round" '
          f'stroke-dasharray="{C:.1f}" stroke-dashoffset="{C * (1 - frac):.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#glow)"/>'
        + f'<g class="flame" filter="url(#glow)"><path d="M{cx} {cy - R - 28}c7 8 11 13 11 19a11 11 0 0 1-22 0c0-4 2-7 4-9 0 4 2 6 4 6 0-6 1-11 3-16z" fill="{GREEN}"/></g>'
        + f'<text x="{cx}" y="{cy + 14}" text-anchor="middle" font-size="42" font-weight="800" fill="{GREEN}">{cur}</text>'
        + f'<text x="{cx}" y="{cy + 32}" text-anchor="middle" font-size="9" letter-spacing="2" fill="{MUTED}">DAYS</text>'
        + f'<text x="{cx}" y="{H - 14}" text-anchor="middle" font-size="12" letter-spacing="3" fill="{MINT}">CURRENT STREAK · since {fmt(cur_s)}</text>'
    )
    css = (f".ring{{animation:ring 2s cubic-bezier(.2,.8,.2,1) both .4s}}@keyframes ring{{from{{stroke-dashoffset:{C:.1f}}}}}"
           f".flame{{transform-box:fill-box;transform-origin:bottom;animation:flick 1.4s ease-in-out infinite}}"
           f"@keyframes flick{{50%{{transform:scale(.9,1.12)}}}}")
    return card(W, H, "STREAK MONITOR", "uptime", inner, css)


# ---------------------------------------------------------- activity graph
def activity_card(d):
    days = d["days"][-45:]
    W, H = 1000, 280
    x0, x1, y0, y1 = 60, W - 30, 75, H - 45
    mx = max(max(c for _, c in days), 1)
    nice = max(4, math.ceil(mx / 4) * 4)
    n = len(days)
    pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * c / nice) for i, (_, c) in enumerate(days)]
    # smooth path (Catmull-Rom → Bézier)
    path = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        c1 = (c1[0], min(c1[1], y1)); c2 = (c2[0], min(c2[1], y1))
        path += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(n - 1)) * 1.15
    grid = "".join(
        f'<line x1="{x0}" y1="{y1 - (y1 - y0) * g / 4:.1f}" x2="{x1}" y2="{y1 - (y1 - y0) * g / 4:.1f}" stroke="{GREEN}" stroke-opacity="{.05 if g else .2}"/>'
        f'<text x="{x0 - 12}" y="{y1 - (y1 - y0) * g / 4 + 4:.1f}" text-anchor="end" font-size="10" fill="{MUTED}">{nice * g // 4}</text>'
        for g in range(5)
    )
    xl = "".join(
        f'<text x="{pts[i][0]:.1f}" y="{y1 + 20}" text-anchor="middle" font-size="10" fill="{MUTED}">{dt.date.fromisoformat(days[i][0]).strftime("%b %d")}</text>'
        for i in range(0, n, 7)
    )
    pi = max(range(n), key=lambda i: days[i][1])
    px, py = pts[pi]
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{BG}" stroke="{GREEN}" stroke-width="1.4" class="in" style="animation-delay:{1 + i * .03:.2f}s"/>'
        for i, (x, y) in enumerate(pts)
    )
    inner = f"""
<defs><linearGradient id="area" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity=".35"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient></defs>
{grid}{xl}
<path class="area" d="{path} L{x1} {y1} L{x0} {y1} Z" fill="url(#area)"/>
<path class="draw" d="{path}" fill="none" stroke="{GREEN}" stroke-width="2.4" stroke-linejoin="round" filter="url(#glow)" stroke-dasharray="{length:.0f}" stroke-dashoffset="0"/>
{dots}
<g class="in" style="animation-delay:2.2s">
  <line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{y0 - 6}" stroke="{GREEN}" stroke-dasharray="2 3" stroke-opacity=".6"/>
  <circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{GREEN}" filter="url(#glow)"><animate attributeName="r" values="4;7;4" dur="1.6s" repeatCount="indefinite"/></circle>
  <text x="{px:.1f}" y="{y0 - 12}" text-anchor="middle" font-size="11" font-weight="700" fill="{GREEN}">PEAK {days[pi][1]} · {dt.date.fromisoformat(days[pi][0]).strftime("%b %d")}</text>
</g>
<rect class="sweep" x="{x0}" y="{y0}" width="3" height="{y1 - y0}" fill="{GREEN}" opacity=".5"/>"""
    css = (f".draw{{animation:draw 2.6s cubic-bezier(.4,0,.2,1) both .2s}}@keyframes draw{{from{{stroke-dashoffset:{length:.0f}}}}}"
           f".area{{animation:fade 1.5s ease both 1.6s}}@keyframes fade{{from{{opacity:0}}}}"
           f".sweep{{animation:sw 6s linear infinite 3s;opacity:0}}@keyframes sw{{0%{{opacity:.5;transform:translateX(0)}}95%{{opacity:.5}}100%{{opacity:0;transform:translateX({x1 - x0}px)}}}}")
    return card(W, H, "CONTRIBUTION TELEMETRY", f"last {n} days", inner, css)


# ------------------------------------------------------- isometric skyline
def skyline_card(d):
    days = d["days"]
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    cells = [(i + pad) for i in range(len(days))]
    W, H = 1000, 470
    U, V = (15.4, 2.3), (-8.6, 6.2)
    weeks = (cells[-1] // 7) + 1
    ox = (W - (weeks * U[0] + 7 * -V[0])) / 2 + 7 * -V[0]
    oy = 262
    nz = sorted(c for _, c in days if c)
    q = [nz[int(len(nz) * f)] if nz else 1 for f in (.25, .5, .75)]
    mx = max(nz) if nz else 1
    pal = [("#0d1f10", "#09160b", "#071108"), ("#0e5c1e", "#0a4316", "#072f10"),
           ("#14912e", "#0e6a21", "#0a4a17"), ("#1fd148", "#169935", "#106c25"),
           (GREEN, "#00c032", "#008a24")]

    def P(w, dd, z=0.0):
        return (ox + w * U[0] + dd * V[0], oy + w * U[1] + dd * V[1] - z)

    towers = []
    for idx, (date, c) in enumerate(days):
        cell = cells[idx]
        w, dd = divmod(cell, 7)
        lvl = 0 if c == 0 else 1 + sum(c > t for t in q)
        h = 2.5 if c == 0 else 7 + 128 * (c / mx) ** .7
        g = .12
        a, b, e, f = w + g, w + 1 - g, dd + g, dd + 1 - g
        top = [P(a, e, h), P(b, e, h), P(b, f, h), P(a, f, h)]
        right = [P(b, e, 0), P(b, f, 0), P(b, f, h), P(b, e, h)]
        front = [P(a, f, 0), P(b, f, 0), P(b, f, h), P(a, f, h)]
        tc, rc, fc = pal[lvl]
        pts = lambda ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
        shapes = f'<polygon points="{pts(top)}" fill="{tc}"/>'
        if c:
            shapes = (f'<polygon points="{pts(front)}" fill="{fc}"/>'
                      f'<polygon points="{pts(right)}" fill="{rc}"/>' + shapes)
        towers.append((w + dd, w, shapes))
    towers.sort(key=lambda t: (t[0], t[1]))
    by_week = {}
    for _, w, s in towers:
        by_week.setdefault(w, []).append(s)
    # draw by diagonal order but keep the "rise" delay per week
    body = "".join(f'<g class="r w{w}">{s}</g>' for _, w, s in towers)
    css = "".join(f".w{w}{{animation-delay:{w * .035:.3f}s}}" for w in range(weeks))
    css += ".r{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}@keyframes rise{from{opacity:0;transform:translateY(-40px)}}"
    css += f".scan{{animation:scan 7s linear infinite 2.5s;opacity:0}}@keyframes scan{{0%{{opacity:.9;transform:translateX(0)}}90%{{opacity:.9}}100%{{opacity:0;transform:translateX({weeks * U[0] + 70:.0f}px)}}}}"

    # month labels along the front edge
    months, seen = [], set()
    for idx, (date, _) in enumerate(days):
        dd_ = dt.date.fromisoformat(date)
        if dd_.day <= 7 and dd_.month not in seen:
            seen.add(dd_.month)
            w = cells[idx] // 7
            x, y = P(w + .5, 7.6)
            months.append(f'<text x="{x:.1f}" y="{y + 14:.1f}" font-size="10" fill="{MUTED}" text-anchor="middle">{dd_.strftime("%b").upper()}</text>')

    total = sum(c for _, c in days)
    best = max(days, key=lambda t: t[1])
    legend = "".join(f'<rect x="{W - 160 + i * 18}" y="{H - 34}" width="13" height="13" rx="2" fill="{pal[i][0]}" stroke="{GREEN}" stroke-opacity=".15"/>' for i in range(5))
    sx0, _ = P(0, 7)
    scan = (f'<defs><linearGradient id="cur" x1="0" x2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{GREEN}" stop-opacity=".22"/></linearGradient></defs>'
            f'<g class="scan"><rect x="{sx0 - 60:.1f}" y="110" width="60" height="{H - 150}" fill="url(#cur)"/>'
            f'<rect x="{sx0:.1f}" y="110" width="2" height="{H - 150}" fill="{GREEN}" opacity=".7"/></g>')
    inner = (
        f'<text x="26" y="80" font-size="30" font-weight="800" fill="{GREEN}" filter="url(#glow)">{total:,}</text>'
        f'<text x="26" y="100" font-size="11" letter-spacing="2" fill="{MINT}">CONTRIBUTIONS · LAST 12 MONTHS</text>'
        f'<text x="{W - 26}" y="80" font-size="11" letter-spacing="2" fill="{MINT}" text-anchor="end">TALLEST TOWER</text>'
        f'<text x="{W - 26}" y="100" font-size="13" font-weight="700" fill="{GREEN}" text-anchor="end">{best[1]} on {dt.date.fromisoformat(best[0]).strftime("%b %d, %Y")}</text>'
        + body + scan + "".join(months)
        + f'<text x="{W - 170}" y="{H - 24}" font-size="10" fill="{MUTED}" text-anchor="end">less</text>{legend}'
          f'<text x="{W - 64}" y="{H - 24}" font-size="10" fill="{MUTED}">more</text>'
    )
    return card(W, H, "CONTRIBUTION SKYLINE", "isometric // 3D", inner, css)


# ------------------------------------------------------------ achievements
def achievements_card(d):
    _, _, longest, _, _ = streaks(d["days"])
    years = max(0, (dt.date.today() - dt.date.fromisoformat(d["created"])).days // 365)
    tiers = ["C", "B", "A", "S", "SS", "SSS"]
    cats = [
        ("COMMITS", d["commits"], [10, 50, 100, 500, 1000, 5000]),
        ("STARS", d["stars"], [1, 10, 50, 100, 500, 1000]),
        ("STREAK", longest, [3, 7, 14, 30, 60, 100]),
        ("REPOS", d["repos"], [1, 5, 10, 20, 50, 100]),
        ("PULLS", d["prs"], [1, 10, 25, 50, 100, 500]),
        ("POLYGLOT", len(d["languages"]), [1, 3, 5, 8, 12, 15]),
        ("VETERAN", years, [1, 2, 3, 5, 8, 10]),
    ]
    W, H = 1000, 240
    n = len(cats)
    out = []
    for i, (name, val, th) in enumerate(cats):
        lvl = sum(val >= t for t in th)
        x = 26 + (W - 52) * (i + .5) / n
        y = 132
        r = 44
        hexp = " ".join(f"{x + r * math.cos(math.pi / 6 + j * math.pi / 3):.1f},{y + r * math.sin(math.pi / 6 + j * math.pi / 3):.1f}" for j in range(6))
        hexi = " ".join(f"{x + (r - 7) * math.cos(math.pi / 6 + j * math.pi / 3):.1f},{y + (r - 7) * math.sin(math.pi / 6 + j * math.pi / 3):.1f}" for j in range(6))
        on = lvl > 0
        col = GREEN if lvl >= 4 else ("#1fd148" if lvl >= 2 else ("#14912e" if on else "#1a2a1c"))
        grade = tiers[lvl - 1] if on else "—"
        nxt = th[lvl] if lvl < len(th) else None
        prog = 1 if nxt is None else (val - (th[lvl - 1] if lvl else 0)) / (nxt - (th[lvl - 1] if lvl else 0))
        out.append(
            f'<g class="pop" style="animation-delay:{.1 + i * .12:.2f}s">'
            f'<polygon points="{hexp}" fill="#061409" stroke="{col}" stroke-width="2" {'filter="url(#glow)"' if lvl >= 4 else ""}/>'
            f'<polygon points="{hexi}" fill="none" stroke="{col}" stroke-opacity=".35" stroke-dasharray="3 3"/>'
            f'<text x="{x:.1f}" y="{y + 10:.1f}" text-anchor="middle" font-size="{26 if len(grade) < 3 else 20}" font-weight="800" fill="{col}">{grade}</text>'
            f'<text x="{x:.1f}" y="{y + 66:.1f}" text-anchor="middle" font-size="11" letter-spacing="2" font-weight="700" fill="{GREEN if on else MUTED}">{name}</text>'
            f'<text x="{x:.1f}" y="{y + 82:.1f}" text-anchor="middle" font-size="10" fill="{MUTED}">{k(val)}{" → " + k(nxt) if nxt else " · MAX"}</text>'
            f'<rect x="{x - 34:.1f}" y="{y - 64:.1f}" width="68" height="3" rx="1.5" fill="{LINE}"/>'
            f'<rect class="grow" x="{x - 34:.1f}" y="{y - 64:.1f}" width="{68 * max(0, min(1, prog)):.1f}" height="3" rx="1.5" fill="{col}"/></g>'
        )
    css = (".pop{transform-box:fill-box;transform-origin:center;animation:pop .8s cubic-bezier(.2,1.4,.4,1) both}"
           "@keyframes pop{from{opacity:0;transform:scale(.4) rotate(-30deg)}}"
           ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1.4s ease both 1s}@keyframes grow{from{transform:scaleX(0)}}")
    return card(W, H, "ACHIEVEMENTS UNLOCKED", "auto-graded", "".join(out), css)


# --------------------------------------------------------------- repo card
def wrap(text, width):
    words, lines, line = text.split(), [], ""
    for w_ in words:
        if len(line) + len(w_) + 1 > width:
            lines.append(line)
            line = w_
        else:
            line = f"{line} {w_}".strip()
    lines.append(line)
    if len(lines) > 2:
        lines = lines[:2]
        lines[1] = lines[1][: width - 1] + "…"
    return lines


def repo_card(name, r):
    W, H = 600, 170
    desc = wrap(r["description"] or "No description — the code speaks for itself.", 62)
    inner = (
        f'<g class="in">{icon("repo", 26, 66, 16)}'
        f'<text x="52" y="79" font-size="16" font-weight="800" fill="{GREEN}">{escape(name)}</text></g>'
        + "".join(f'<text class="in" style="animation-delay:{.15 + i * .1:.2f}s" x="26" y="{108 + i * 19}" font-size="12.5">{escape(l)}</text>' for i, l in enumerate(desc))
        + f'<g class="in" style="animation-delay:.4s">'
          f'<circle cx="32" cy="{H - 26}" r="6" fill="{r["color"]}"/><text x="46" y="{H - 22}" font-size="12">{escape(r["lang"] or "—")}</text>'
          f'{icon("star", 180, H - 35, 14)}<text x="200" y="{H - 22}" font-size="12">{r["stars"]}</text>'
          f'{icon("fork", 244, H - 35, 14)}<text x="264" y="{H - 22}" font-size="12">{r["forks"]}</text></g>'
    )
    # the card frame puts its header at y=34; repurpose it as a path breadcrumb
    return card(W, H, "~/ops/" + name, "repo", inner)


def followers_badge(n):
    key, val = "OPERATIVES", k(n)
    kw, vw = len(key) * 8.4 + 44, len(val) * 8.4 + 28
    W, H = kw + vw, 32
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H}" viewBox="0 0 {W:.0f} {H}" role="img" aria-label="followers: {val}">
<style>text {{ font-family: {FONT}; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; }}</style>
<rect width="{W:.0f}" height="{H}" rx="6" fill="{BG}" stroke="{GREEN}" stroke-opacity=".5"/>
<path d="M{kw:.1f} 0H{W - 6:.1f}a6 6 0 0 1 6 6v20a6 6 0 0 1-6 6H{kw:.1f}z" fill="{GREEN}"/>
{icon("user", 9, 8, 15)}
<text x="30" y="20.5" fill="{GREEN}">{key}</text>
<text x="{kw + vw / 2:.1f}" y="20.5" fill="{BG}" text-anchor="middle">{val}</text>
</svg>"""


# -------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d = fetch_demo() if a.demo else fetch_live()
    files = {
        "stats.svg": stats_card(d),
        "languages.svg": languages_card(d),
        "streak.svg": streak_card(d),
        "activity.svg": activity_card(d),
        "skyline.svg": skyline_card(d),
        "achievements.svg": achievements_card(d),
    }
    for name in PINNED:
        if name in d["repo_list"]:
            files[f"repo-{name}.svg"] = repo_card(name, d["repo_list"][name])
    for f, svg in files.items():
        (out / f).write_text(svg + "\n", encoding="utf-8")
        print(f"[+] {out}/{f:<32} {len(svg) / 1024:6.1f} KiB")
    (out / "badge-followers.svg").write_text(followers_badge(d["followers"]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
