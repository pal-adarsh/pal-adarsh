"""Draws trophies, achievements and the contribution galaxy from public GitHub data.

    python scripts/github_universe.py

Runs daily in .github/workflows/github-universe.yml. Reads only what any visitor can see.
If GitHub can't be read, it stops before writing, so the last good images stay in place.
"""
import json
import math
import os
import random
import re
import sys
import urllib.request
from datetime import date, timedelta

from build_assets import CYAN, EDGE, GOLD, HEAD, BODY, MUTE, PANEL, ROSE, ROOT, STAR, panel, save, text

USER = "pal-adarsh"
OUT = ROOT / "profile"

# What each GitHub achievement is for. New ones still show up if they aren't listed here.
ACHIEVEMENTS = {
    "Pull Shark": ("Opened pull requests", "that got merged", CYAN),
    "Quickdraw": ("Closed an issue or PR", "within 5 minutes", GOLD),
    "YOLO": ("Merged a pull request", "without a review", ROSE),
    "Starstruck": ("Created a repository", "with 16 or more stars", GOLD),
    "Pair Extraordinaire": ("Co-authored commits", "on merged pull requests", CYAN),
    "Galaxy Brain": ("Had answers accepted", "in discussions", ROSE),
}
ICONS = {
    "Pull Shark": '<path d="M-26,14 Q-18,-26 18,-30 Q6,-8 20,14 Z"/><path d="M-38,22 q9.5,-9 19,0 t19,0 t19,0 t19,0" fill="none" stroke-width="6" stroke-linecap="round"/>',
    "Quickdraw": '<path d="M8,-36 L-22,6 H-3 L-9,36 L23,-8 H4 Z"/>',
    "YOLO": '<path d="M0,-38 Q19,-18 13,14 H-13 Q-19,-18 0,-38 Z M-15,0 L-27,20 L-14,16 Z M15,0 L27,20 L14,16 Z M-7,19 H7 L0,38 Z"/>',
}
DEFAULT_ICON = '<path d="M0,-34 L9,-11 L34,-10 L14,6 L21,30 L0,16 L-21,30 L-14,6 L-34,-10 L-9,-11 Z"/>'


def fetch(url, api=False):
    headers = {"User-Agent": "profile-readme"}
    if api and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode()


def contribution_days(first_year):
    today, days = date.today(), {}
    for year in range(first_year, today.year + 1):
        html = fetch(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31")
        ids = {}
        for td in re.findall(r"<td[^>]*data-date[^>]*>", html):
            ids[re.search(r'\bid="([^"]+)"', td)[1]] = re.search(r'data-date="([^"]+)"', td)[1]
        for cell, tip in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)<', html):
            count = re.match(r"\s*([\d,]+) contribution", tip)
            if cell in ids and date.fromisoformat(ids[cell]) <= today:
                days[date.fromisoformat(ids[cell])] = int(count[1].replace(",", "")) if count else 0
    if len(days) < 300 or not any(days.values()):
        sys.exit("Could not read the contribution calendar; keeping the existing images.")
    return dict(sorted(days.items()))


def longest_streak(days):
    best = run = 0
    for n in days.values():
        run = run + 1 if n else 0
        best = max(best, run)
    return best


# ── Trophies ───────────────────────────────────────────────────────────────
def trophy(slug, label, value, unit, goals, color, seed):
    """An orbit that fills up as the value moves towards the next goal."""
    w, h, gap = 272, 236, 8
    level = sum(value >= g for g in goals)
    top = level == len(goals)
    done = 1 if top else value / goals[level]
    a = math.tau * min(done, .9999) - math.pi / 2
    x, y, r = 136 + 60 * math.cos(a), 82 + 60 * math.sin(a), 60
    arc = f'M136,22 A{r},{r} 0 {int(done > .5)} 1 {x:.1f},{y:.1f}'
    pips = "".join(f'<circle cx="{136 + (k - (len(goals) - 1) / 2) * 15:.1f}" cy="219" r="4" fill="{color if k < level else EDGE}"/>' for k in range(len(goals)))
    body = f'''{panel(w, h, 18, 26, seed, 150)}
<defs><radialGradient id="h"><stop offset="0" stop-color="{color}" stop-opacity=".22"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>
<circle cx="136" cy="82" r="78" fill="url(#h)"/><circle cx="136" cy="82" r="{r}" fill="none" stroke="{EDGE}" stroke-width="5"/>
<path d="{arc}" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{color}" stroke="{PANEL}" stroke-width="3"/>
{text(136, 91 if not unit else 88, f"{value:,}", 34, STAR, HEAD, 700, "middle")}{text(136, 108, unit, 14, MUTE, BODY, 400, "middle") if unit else ""}
{text(136, 176, label, 21, STAR, HEAD, 700, "middle")}
{text(136, 200, "Every goal reached" if top else f"Next goal: {goals[level]:,}", 15, color, BODY, 600, "middle")}{pips}'''
    save(OUT / f"trophy-{slug}.svg", w, h + gap, f"{label}: {value:,} {unit}".strip(), body)


# ── Achievements ───────────────────────────────────────────────────────────
def achievements(names):
    w, h, tile = 846, 236, 282
    rows = math.ceil(len(names) / 3)
    body = ""
    for i, name in enumerate(names):
        in_row = min(3, len(names) - i // 3 * 3)
        x = (w - in_row * tile) / 2 + (i % 3) * tile
        a, b, color = ACHIEVEMENTS.get(name, ("Unlocked on GitHub", "", CYAN))
        body += f'''<g transform="translate({x + 5:.0f} {i // 3 * (h + 8)})">{panel(272, h, 18, 26, i + 60, 148)}
<circle cx="136" cy="80" r="56" fill="{color}" opacity=".14"/><circle cx="136" cy="80" r="56" fill="none" stroke="{color}" stroke-width="3"/>
<circle class="o" cx="136" cy="80" r="65" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="3 10" stroke-linecap="round" style="transform-origin:136px 80px"/>
<g transform="translate(136 80)" fill="{color}" stroke="{color}" stroke-width="1">{ICONS.get(name, DEFAULT_ICON)}</g>
{text(136, 176, name, 22, STAR, HEAD, 700, "middle")}{text(136, 200, a, 16, MUTE, BODY, 400, "middle")}{text(136, 220, b, 16, MUTE, BODY, 400, "middle")}</g>'''
    save(OUT / "achievements.svg", w, rows * (h + 8), "GitHub achievements: " + ", ".join(names), body,
         ".o{animation:o 40s linear infinite}@keyframes o{to{transform:rotate(360deg)}}")


# ── Galaxy: every star is a day ────────────────────────────────────────────
def galaxy(days):
    w, h, cx, cy = 900, 520, 588, 236
    today = max(days)
    year = [(d, n) for d, n in days.items() if d > today - timedelta(days=365)]
    top_day, top = max(year, key=lambda p: p[1])
    rng = random.Random(2)

    def at(t, arm, spread=0.0):  # t: 0 = a year ago (centre), 1 = today (edge)
        angle, r = t * math.tau * 1.25 + math.pi * arm + 2.2, 26 + 262 * t ** .8
        r, angle = r + rng.gauss(0, spread), angle + rng.gauss(0, spread / 300)
        px, py = r * math.cos(angle), r * math.sin(angle) * .62
        tilt = -.2
        return cx + px * math.cos(tilt) - py * math.sin(tilt), cy + px * math.sin(tilt) + py * math.cos(tilt)

    dust = "".join('<circle cx="{:.0f}" cy="{:.0f}" r="{:.1f}" fill="{}" opacity="{:.2f}"/>'.format(
        *at(rng.random(), rng.random() < .5, 24), rng.uniform(.5, 1.7), rng.choice(["#4B7BB5", "#7A5AA6", "#3A8FA3", "#A65A7E"]), rng.uniform(.25, .7)) for _ in range(1300))
    lit = ""
    for i, (d, n) in enumerate(year):
        x, y = at(i / (len(year) - 1), i % 2, 0 if d == today else 8)
        if not n:
            lit += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="#5B6B8F"/>'
            continue
        s = math.log1p(n) / math.log1p(top)
        color = GOLD if s > .6 else STAR if s > .36 else CYAN
        tw = f' class="s" style="animation-delay:-{i % 9 * .45:.1f}s"' if s > .5 else ""
        if s > .5:
            lit += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{8 + 20 * s:.1f}" fill="url(#{'y' if color == GOLD else 'w'})"/>'
        lit += f'<circle{tw} cx="{x:.1f}" cy="{y:.1f}" r="{.9 + 7 * s ** 1.4:.1f}" fill="{color}"/>'
    ex, ey = at(1, (len(year) - 1) % 2)
    total, active = sum(n for _, n in year), sum(1 for _, n in year if n)
    glow = "".join(f'<radialGradient id="{k}"><stop offset="0" stop-color="{c}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                   for k, c in (("y", GOLD), ("w", STAR)))
    body = f'''<defs>{glow}<clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<radialGradient id="c"><stop offset="0" stop-color="#FFF3D6"/><stop offset=".12" stop-color="#FFD9A0" stop-opacity=".8"/><stop offset=".45" stop-color="#8A4B8F" stop-opacity=".28"/><stop offset="1" stop-color="#1B3C6E" stop-opacity="0"/></radialGradient></defs>
{panel(w, h, 18, 150, 77)}<g clip-path="url(#r)"><ellipse cx="{cx}" cy="{cy}" rx="330" ry="215" fill="url(#c)" transform="rotate(-11 {cx} {cy})"/>{dust}{lit}
<circle class="n" cx="{ex:.1f}" cy="{ey:.1f}" r="13" fill="none" stroke="{ROSE}" stroke-width="2.5"/></g>
{text(32, 74, f"{total:,}", 54, STAR, HEAD, 700)}{text(34, 102, "contributions this past year", 18, MUTE)}
{text(32, 160, active, 34, CYAN, HEAD, 700)}{text(34, 184, "days with a contribution", 18, MUTE)}
{text(32, 240, top, 34, GOLD, HEAD, 700)}{text(34, 264, f"on the busiest day, {top_day.day} {top_day:%b}", 18, MUTE)}
{text(32, 452, "Each star is one day. Bigger and warmer means more.", 17, STAR, BODY, 600)}
{text(32, 478, "Centre: a year ago. Outer edge, circled: today.", 17, MUTE)}'''
    save(OUT / "galaxy.svg", w, h, f"The past year as a spiral galaxy: {total:,} contributions over {active} active days", body,
         f".n{{transform-origin:{ex:.1f}px {ey:.1f}px;animation:n 2.4s ease-in-out infinite}}@keyframes n{{50%{{transform:scale(1.4);opacity:.4}}}}")
    return top


def main():
    profile = json.loads(fetch(f"https://api.github.com/users/{USER}", api=True))
    repos = json.loads(fetch(f"https://api.github.com/users/{USER}/repos?per_page=100", api=True))
    days = contribution_days(int(profile["created_at"][:4]))
    page = fetch(f"https://github.com/{USER}?tab=achievements")
    names = list(dict.fromkeys(re.findall(r'alt="Achievement: ([^"]+)"', page)))
    languages = {r["language"] for r in repos if r["language"] and not r["fork"]}

    trophy("contributions", "Contributions", sum(days.values()), "all time", [100, 250, 500, 1000, 2500, 5000], CYAN, 51)
    trophy("streak", "Longest streak", longest_streak(days), "days", [7, 30, 50, 100, 200, 365], GOLD, 52)
    trophy("active", "Active days", sum(1 for n in days.values() if n), "all time", [30, 100, 200, 365, 500, 1000], ROSE, 53)
    trophy("busiest", "Busiest day", max(days.values()), "in one day", [5, 10, 20, 30, 50, 100], GOLD, 54)
    trophy("repos", "Public repos", profile["public_repos"], "", [1, 5, 10, 20, 50, 100], CYAN, 55)
    trophy("languages", "Languages", len(languages), "across repos", [1, 3, 5, 8, 10, 15], ROSE, 56)
    if names:
        achievements(names)
    galaxy(days)
    print(f"{sum(days.values())} contributions, streak {longest_streak(days)}, {len(languages)} languages, achievements: {names}")


if __name__ == "__main__":
    main()
