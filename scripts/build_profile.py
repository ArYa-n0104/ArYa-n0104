#!/usr/bin/env python3
"""Build the space-themed SVGs for the ArYa-n0104 profile README (space version, resume update Dec 2026).

    python scripts/build_profile.py            # render from data/profile.json
    python scripts/build_profile.py --fetch    # refresh data from GitHub first (needs GITHUB_TOKEN)

Standard library only. assets/portrait.svg is made once from the avatar and is not rebuilt here.
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "profile.json"
ASSETS = ROOT / "assets"
LOGIN = "ArYa-n0104"

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
BLUE = "#58a6ff"
GREEN = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

QUERY = """
query($login: String!) {
  user(login: $login) {
    all: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    own: repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, first: 100) {
      nodes { primaryLanguage { name } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def fetch(login):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    u = payload["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    langs = {}
    for n in u["own"]["nodes"]:
        if n["primaryLanguage"]:
            langs[n["primaryLanguage"]["name"]] = langs.get(n["primaryLanguage"]["name"], 0) + 1
    return {
        "login": login,
        "as_of": dt.date.today().isoformat(),
        "source": "GitHub GraphQL API",
        "total": cal["totalContributions"],
        "days": [{"date": d["date"], "count": d["contributionCount"]}
                 for w in cal["weeks"] for d in w["contributionDays"]],
        "public_repos": u["all"]["totalCount"],
        "languages": dict(sorted(langs.items(), key=lambda kv: -kv[1])),
    }


def svg(w, h, label, body, css="", extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{SANS}" role="img" aria-label="{escape(label)}"{extra}>\n'
            f'<style>@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}{css}</style>\n'
            f'{body}\n</svg>\n')


def fmt(d):
    return dt.date.fromisoformat(d).strftime("%b %-d, %Y")


# ---------------------------------------------------------------- banner
def banner():
    w, h = 1280, 360
    rnd = random.Random(104)
    stars = []
    for i in range(140):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.choice([0.6, 0.8, 1.0, 1.3, 1.7])
        delay = rnd.uniform(0, 4)
        cls = ' class="tw"' if i % 3 == 0 else ""
        stars.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#c9d1d9" opacity="{rnd.uniform(.25,.9):.2f}"{cls} '
                     f'style="animation-delay:{delay:.1f}s"/>')
    cx, cy, R = w / 2, h / 2 + 6, 118
    body = f"""
<defs>
  <radialGradient id="sky" cx="50%" cy="50%" r="65%"><stop offset="0" stop-color="#101a2e"/><stop offset="1" stop-color="{BG}"/></radialGradient>
  <radialGradient id="planet" cx="35%" cy="30%" r="80%">
    <stop offset="0" stop-color="#79c0ff"/><stop offset=".35" stop-color="#1f6feb"/><stop offset=".75" stop-color="#0b2a5c"/><stop offset="1" stop-color="#050b18"/>
  </radialGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset=".55" stop-color="#1f6feb" stop-opacity=".45"/><stop offset="1" stop-color="#1f6feb" stop-opacity="0"/></radialGradient>
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#58a6ff" stop-opacity="0"/><stop offset=".25" stop-color="#a5d6ff" stop-opacity=".9"/>
    <stop offset=".75" stop-color="#a5d6ff" stop-opacity=".9"/><stop offset="1" stop-color="#58a6ff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="flare" x1="0" y1="1" x2="1" y2="0">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".85"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="front"><rect x="0" y="{cy}" width="{w}" height="{h}"/></clipPath>
  <clipPath id="back"><rect x="0" y="0" width="{w}" height="{cy}"/></clipPath>
  <pattern id="bands" width="240" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(-18)">
    <rect width="240" height="9" fill="#ffffff" opacity=".05"/>
  </pattern>
</defs>
<rect width="{w}" height="{h}" rx="14" fill="url(#sky)"/>
{''.join(stars)}
<circle cx="{cx}" cy="{cy}" r="{R*1.7}" fill="url(#glow)"/>
<g transform="rotate(-16 {cx} {cy})">
  <ellipse cx="{cx}" cy="{cy}" rx="{R*1.9}" ry="{R*0.42}" fill="none" stroke="url(#ring)" stroke-width="7" clip-path="url(#back)" opacity=".75"/>
</g>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#planet)"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#bands)"/>
<g transform="rotate(-16 {cx} {cy})">
  <ellipse cx="{cx}" cy="{cy}" rx="{R*1.9}" ry="{R*0.42}" fill="none" stroke="url(#ring)" stroke-width="7" clip-path="url(#front)"/>
  <ellipse cx="{cx}" cy="{cy}" rx="{R*2.05}" ry="{R*0.5}" fill="none" stroke="#a5d6ff" stroke-width="1" stroke-opacity=".35" stroke-dasharray="2 10" clip-path="url(#front)"/>
</g>
<g>
  <circle r="9" fill="#d2a8ff"/><circle r="9" fill="url(#planet)" opacity=".25"/>
  <animateMotion dur="16s" repeatCount="indefinite"
    path="M{cx - R*2.3:.0f},{cy + 34} A{R*2.3:.0f},{R*0.62:.0f} -16 1,0 {cx + R*2.3:.0f},{cy - 34} A{R*2.3:.0f},{R*0.62:.0f} -16 1,0 {cx - R*2.3:.0f},{cy + 34}"/>
</g>
<path d="M{cx-230},{cy+150} L{cx+260},{cy-160}" stroke="url(#flare)" stroke-width="1.4" class="fl"/>
<text x="250" y="{cy+14}" text-anchor="middle" font-family="{MONO}" font-size="40" letter-spacing="10" fill="#c9d1d9">ARYAN</text>
<text x="{w-250}" y="{cy+14}" text-anchor="middle" font-family="{MONO}" font-size="40" letter-spacing="10" fill="#c9d1d9">SINGH</text>
<text x="250" y="{cy+44}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{MUTED}">SOFTWARE DEV</text>
<text x="{w-250}" y="{cy+44}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{MUTED}">MUMBAI · IN</text>
"""
    css = """
.tw { animation: tw 4s ease-in-out infinite; }
@keyframes tw { 50% { opacity: .1; } }
.fl { animation: fl 6s ease-in-out infinite; }
@keyframes fl { 0%,100% { opacity: .15; } 50% { opacity: .9; } }
"""
    return svg(w, h, "Banner: Aryan Singh", body, css)


# ---------------------------------------------------------------- tagline
def tagline():
    text = "> Oracle Cloud · Java · Python · AI agents"
    n = len(text)
    size = 22
    cw = size * 0.6
    tw = n * cw
    w, h = int(tw + 60), 44
    x0 = (w - tw) / 2
    body = f"""
<defs><clipPath id="reveal"><rect class="rv" x="{x0}" y="0" width="{tw:.1f}" height="{h}"/></clipPath></defs>
<text x="{x0}" y="30" font-family="{MONO}" font-size="{size}" fill="{TEXT}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs"
  clip-path="url(#reveal)" xml:space="preserve">{escape(text)}</text>
<rect class="cur" x="{x0}" y="10" width="11" height="25" fill="{BLUE}"/>
"""
    css = f"""
.rv {{ transform-box: view-box; transform-origin: {x0}px 0; animation: type 8s steps({n}, end) infinite; }}
@keyframes type {{ 0% {{ transform: scaleX(0); }} 45%, 100% {{ transform: scaleX(1); }} }}
.cur {{ animation: move 8s steps({n}, end) infinite, blink 1s steps(1) infinite; }}
@keyframes move {{ 0% {{ transform: translateX(0); }} 45%, 100% {{ transform: translateX({tw + 4:.1f}px); }} }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
"""
    return svg(w, h, text, body, css)


# ---------------------------------------------------------------- mission log (career timeline)
MISSIONS = [
    ("DEC 2021", "Launch", "BE Computer Engineering", "St John College, Mumbai"),
    ("MAR 2024", "Win", "Competitive coding", "Winner"),
    ("DEC 2024", "Finalist", "Smart India Hackathon", "National finalist"),
    ("2025", "Paper", "BlockArc published", "JETIA journal"),
    ("MAY 2025", "Graduated", "BE, CGPA 8.67", "+ OCI 2025 Foundations"),
    ("MAR 2026", "Now", "Analyst, Deloitte USI", "Oracle Cloud · AI agents"),
]


def mission_log():
    w, h = 1280, 250
    n = len(MISSIONS)
    x0, x1, y = 110, w - 110, 118
    step = (x1 - x0) / (n - 1)
    rnd = random.Random(7)
    stars = "".join(
        f'<circle cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(0, h):.0f}" r="{rnd.choice([0.6, 0.9, 1.2])}" '
        f'fill="#c9d1d9" opacity="{rnd.uniform(.2, .7):.2f}"/>' for _ in range(70))
    colors = ["#79c0ff", "#d2a8ff", "#ffa657", "#7ee787", "#a5d6ff", "#58a6ff"]
    nodes = []
    for i, (when, tag, title, sub) in enumerate(MISSIONS):
        x = x0 + i * step
        c = colors[i % len(colors)]
        last = i == n - 1
        pulse = (f'<circle cx="{x:.0f}" cy="{y}" r="14" fill="none" stroke="{c}" stroke-width="1.5" class="pulse"/>'
                 if last else "")
        nodes.append(f"""
<g>
  {pulse}
  <circle cx="{x:.0f}" cy="{y}" r="{11 if last else 8}" fill="{c}"/>
  <circle cx="{x - 2:.0f}" cy="{y - 3}" r="{3 if last else 2.2}" fill="#ffffff" opacity=".55"/>
  <text x="{x:.0f}" y="{y - 30}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{MUTED}">{escape(when)}</text>
  <text x="{x:.0f}" y="{y - 50}" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{c}">{escape(tag.upper())}</text>
  <text x="{x:.0f}" y="{y + 38}" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="600" fill="{TEXT}">{escape(title)}</text>
  <text x="{x:.0f}" y="{y + 58}" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{escape(sub)}</text>
</g>""")
    body = f"""
<rect width="{w}" height="{h}" rx="14" fill="{BG}" stroke="{BORDER}"/>
{stars}
<line x1="{x0 - 50}" y1="{y}" x2="{x1 + 50}" y2="{y}" stroke="{BORDER}" stroke-width="2"/>
<line x1="{x0 - 50}" y1="{y}" x2="{x1 + 50}" y2="{y}" stroke="{BLUE}" stroke-width="2" stroke-dasharray="4 14" class="flow"/>
<g>
  <path d="M0,-6 L14,0 L0,6 L3,0 Z" fill="#e6edf3"/>
  <animateMotion dur="12s" repeatCount="indefinite" path="M{x0 - 50},{y} L{x1 + 50},{y}"/>
</g>
{''.join(nodes)}
<text x="{w / 2:.0f}" y="{h - 18}" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{MUTED}">MISSION LOG · ARYAN SINGH</text>
"""
    css = """
.flow { animation: flow 3s linear infinite; }
@keyframes flow { to { stroke-dashoffset: -36; } }
.pulse { transform-box: fill-box; transform-origin: center; animation: pulse 2.4s ease-out infinite; }
@keyframes pulse { 0% { transform: scale(1); opacity: .9; } 100% { transform: scale(2.2); opacity: 0; } }
"""
    return svg(w, h, "Mission log: Aryan Singh's timeline from college to Deloitte", body, css)


# ---------------------------------------------------------------- streak stats card
def streaks(days):
    counts = [(dt.date.fromisoformat(d["date"]), d["count"]) for d in days]
    longest, best = 0, (None, None)
    run, start = 0, None
    for date, c in counts:
        if c > 0:
            if run == 0:
                start = date
            run += 1
            if run > longest:
                longest, best = run, (start, date)
        else:
            run = 0
    # current streak: today may still be empty, as on GitHub
    cur, i = 0, len(counts) - 1
    if i >= 0 and counts[i][1] == 0:
        i -= 1
    end = counts[i][0] if i >= 0 else None
    while i >= 0 and counts[i][1] > 0:
        cur += 1
        i -= 1
    last_active = next((d for d, c in reversed(counts) if c > 0), None)
    return cur, end, longest, best, last_active


def stats_card(data):
    w, h = 720, 200
    days = data["days"]
    cur, cur_end, longest, (ls, le), last_active = streaks(days)
    col = w / 3
    if cur:
        cur_sub = f"{(cur_end - dt.timedelta(days=cur-1)).strftime('%b %-d')} – {cur_end.strftime('%b %-d')}"
    else:
        cur_sub = f"last active {last_active.strftime('%b %-d, %Y')}" if last_active else "no activity yet"
    long_sub = f"{ls.strftime('%b %-d')} – {le.strftime('%b %-d, %Y')}" if ls else "—"
    cx, cy = col * 1.5, 82
    body = f"""
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<path d="M{col:.0f} 30 V{h-30} M{col*2:.0f} 30 V{h-30}" stroke="{BORDER}"/>
<g class="in" style="animation-delay:.1s">
  <text x="{col/2:.0f}" y="96" text-anchor="middle" font-size="32" font-weight="700" fill="{TEXT}">{data['total']:,}</text>
  <text x="{col/2:.0f}" y="130" text-anchor="middle" font-size="14" fill="{TEXT}">Total Contributions</text>
  <text x="{col/2:.0f}" y="154" text-anchor="middle" font-size="12" fill="{MUTED}">{fmt(days[0]['date'])} – Present</text>
</g>
<g class="in" style="animation-delay:.3s">
  <circle cx="{cx:.0f}" cy="{cy}" r="38" fill="none" stroke="{BORDER}" stroke-width="5"/>
  <circle cx="{cx:.0f}" cy="{cy}" r="38" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"
          stroke-dasharray="{2*math.pi*38:.1f}" class="ring" transform="rotate(-90 {cx:.0f} {cy})"/>
  <text x="{cx:.0f}" y="{cy+11}" text-anchor="middle" font-size="30" font-weight="700" fill="{TEXT}">{cur}</text>
  <text x="{cx:.0f}" y="148" text-anchor="middle" font-size="14" font-weight="700" fill="{BLUE}">Current Streak</text>
  <text x="{cx:.0f}" y="170" text-anchor="middle" font-size="12" fill="{MUTED}">{escape(cur_sub)}</text>
</g>
<g class="in" style="animation-delay:.5s">
  <text x="{col*2.5:.0f}" y="96" text-anchor="middle" font-size="32" font-weight="700" fill="{TEXT}">{longest}</text>
  <text x="{col*2.5:.0f}" y="130" text-anchor="middle" font-size="14" fill="{TEXT}">Longest Streak</text>
  <text x="{col*2.5:.0f}" y="154" text-anchor="middle" font-size="12" fill="{MUTED}">{escape(long_sub)}</text>
</g>
"""
    circ = 2 * math.pi * 38
    css = f"""
.in {{ opacity: 0; animation: in .6s ease-out forwards; }}
@keyframes in {{ to {{ opacity: 1; }} }}
.ring {{ stroke-dashoffset: {circ:.1f}; animation: ring 1.4s .4s ease-out forwards; }}
@keyframes ring {{ to {{ stroke-dashoffset: 0; }} }}
"""
    return svg(w, h, f"{data['total']} contributions, current streak {cur}, longest streak {longest}", body, css)


# ---------------------------------------------------------------- activity graph (weekly line)
def activity_graph(data):
    w, h = 1000, 320
    days = data["days"]
    weeks = []
    for i in range(0, len(days), 7):
        chunk = days[i:i + 7]
        weeks.append((chunk[0]["date"], sum(d["count"] for d in chunk)))
    peak = max((v for _, v in weeks), default=0) or 1
    left, right, top, bottom = 60, 30, 60, 50
    pw, ph = w - left - right, h - top - bottom
    pts = []
    for i, (_, v) in enumerate(weeks):
        x = left + i * pw / max(1, len(weeks) - 1)
        y = top + ph - v / peak * ph
        pts.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"M{pts[0][0]:.1f},{top+ph} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{pts[-1][0]:.1f},{top+ph} Z"
    grid = []
    for k in range(5):
        y = top + ph * k / 4
        val = round(peak * (1 - k / 4))
        grid.append(f'<path d="M{left} {y:.1f} H{w-right}" stroke="{BORDER}" stroke-dasharray="3 5"/>'
                    f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="{MUTED}">{val}</text>')
    labels, seen = [], None
    for i, (d, _) in enumerate(weeks):
        m = dt.date.fromisoformat(d)
        if m.month != seen and m.day <= 7:
            labels.append(f'<text x="{pts[i][0]:.1f}" y="{h-20}" text-anchor="middle" font-size="11" fill="{MUTED}">{m.strftime("%b")}</text>')
            seen = m.month
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{BG}" stroke="{BLUE}" stroke-width="2"><title>{v} in week of {d}</title></circle>'
                   for (x, y), (d, v) in zip(pts, weeks) if v)
    body = f"""
<defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".45"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<text x="{w/2}" y="34" text-anchor="middle" font-size="16" font-weight="600" fill="{TEXT}">Aryan Singh's contributions per week</text>
{''.join(grid)}
<path d="{area}" fill="url(#fill)" class="in"/>
<polyline points="{line}" fill="none" stroke="{BLUE}" stroke-width="2.2" stroke-linejoin="round" class="draw" pathLength="1"/>
{dots}
{''.join(labels)}
"""
    css = """
.draw { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 2.2s ease-out forwards; }
@keyframes draw { to { stroke-dashoffset: 0; } }
.in { opacity: 0; animation: in 1s 1.2s forwards; }
@keyframes in { to { opacity: 1; } }
"""
    return svg(w, h, f"Weekly contributions over the last year, peak {peak}", body, css)


# ---------------------------------------------------------------- commit activity: snake eats the graph
def commit_activity(data):
    days = data["days"]
    peak = max((d["count"] for d in days), default=0)
    first = dt.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7
    cols = (lead + len(days) + 6) // 7
    cell, gap = 14, 4
    pitch = cell + gap
    left, top = 40, 46
    w = left * 2 + cols * pitch - gap
    h = top + 7 * pitch - gap + 30

    def centre(r, c):
        return left + c * pitch + cell / 2, top + r * pitch + cell / 2

    seg_n = 6
    lead_in = seg_n + 1
    # serpentine path, row by row, with a lead-in and lead-out outside the grid
    x0, y0 = centre(0, 0)
    pts = [(x0 - lead_in * pitch, y0)]
    for r in range(7):
        a, b = (0, cols - 1) if r % 2 == 0 else (cols - 1, 0)
        pts.append(centre(r, a))
        pts.append(centre(r, b))
    xe, ye = pts[-1]
    pts.append((xe + lead_in * pitch * (1 if 6 % 2 == 0 else -1), ye))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    step = 0.055  # seconds per cell
    dur = length / pitch * step

    def arrival(r, c):
        dist = lead_in * pitch + r * ((cols - 1) * pitch + pitch)
        dist += (c if r % 2 == 0 else cols - 1 - c) * pitch
        return dist / length

    def level(n):
        if n <= 0 or peak <= 0:
            return 0
        q = n / peak
        return 1 if q <= .25 else 2 if q <= .5 else 3 if q <= .75 else 4

    cells, seen, labels, last_label = [], None, [], None
    for i, dd in enumerate(days):
        idx = lead + i
        c, r = divmod(idx, 7)
        x, y = left + c * pitch, top + r * pitch
        lv = level(dd["count"])
        date = dt.date.fromisoformat(dd["date"])
        if r == 0 and date.month != seen:
            if last_label is None or c - last_label >= 3:
                labels.append(f'<text x="{x}" y="{top-12}" font-size="11" fill="{MUTED}">{date.strftime("%b")}</text>')
                last_label = c
            seen = date.month
        if lv:
            f = arrival(r, c)
            cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{GREEN[lv]}">'
                         f'<title>{dd["count"]} on {dd["date"]}</title>'
                         f'<animate attributeName="fill" values="{GREEN[lv]};{PANEL};{GREEN[lv]}" keyTimes="0;{f:.4f};0.995" '
                         f'calcMode="discrete" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>')
        else:
            cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{PANEL}"/>')
    snake = []
    shades = ["#7ee787", "#56d364", "#3fb950", "#2ea043", "#238636", "#196c2e"]
    for k in range(seg_n):
        size = cell - 2 - k * 0.6
        begin = k * step  # trailing segments start a little later
        snake.append(f'<rect x="{-size/2:.1f}" y="{-size/2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{4 if k else 5}" fill="{shades[k]}">'
                     f'<animateMotion dur="{dur:.2f}s" begin="{begin:.3f}s" repeatCount="indefinite" path="{d}"/></rect>')
    snake.reverse()  # head drawn last, on top
    body = f"""
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{BORDER}"/>
<defs><clipPath id="grid"><rect x="{left-4}" y="{top-4}" width="{cols*pitch}" height="{7*pitch}"/></clipPath></defs>
{''.join(labels)}
{''.join(cells)}
<g clip-path="url(#grid)">{''.join(snake)}</g>
<text x="{left}" y="{h-12}" font-size="12" fill="{MUTED}">{data['total']:,} contributions in the last year</text>
"""
    return svg(w, h, "Contribution grid with a snake that eats each contribution", body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--user", default=LOGIN)
    a = ap.parse_args()
    if a.fetch:
        data = fetch(a.user)
        DATA.write_text(json.dumps(data, indent=1) + "\n")
    else:
        data = json.loads(DATA.read_text())
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "banner.svg").write_text(banner())
    (ASSETS / "tagline.svg").write_text(tagline())
    (ASSETS / "mission-log.svg").write_text(mission_log())
    (ASSETS / "stats-card.svg").write_text(stats_card(data))
    (ASSETS / "activity-graph.svg").write_text(activity_graph(data))
    (ASSETS / "commit-activity.svg").write_text(commit_activity(data))
    print(f"built 6 SVGs · {data['total']} contributions")


if __name__ == "__main__":
    main()
