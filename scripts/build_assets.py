"""Draws the README's space artwork into assets/. No dependencies.

    python scripts/build_assets.py

To change a project planet, a win or a section title, edit the data below and re-run.
The GitHub trophies, achievements and galaxy come from github_universe.py instead.
"""
import math
import random
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

VOID, PANEL, EDGE = "#04050B", "#090C18", "#2A3454"
STAR, CYAN, GOLD, ROSE, MUTE = "#F2F6FF", "#5CE1E6", "#FFD166", "#FF6F91", "#A9B8D6"
HEAD = "'Century Gothic','Avenir Next',Futura,'Segoe UI',Helvetica,Arial,sans-serif"
BODY = "'Segoe UI',-apple-system,'Helvetica Neue',Arial,sans-serif"

# ── Content ────────────────────────────────────────────────────────────────
SECTIONS = ["Home planet", "Worlds I've built", "Hackathon wins", "Instruments",
            "Mission control", "Trophy cabinet", "A year as a galaxy", "Beyond the screen"]

PROJECTS = [  # slug, name, planet, accent, description, tech
    ("recipeos", "RecipeOS", "lava", "#FF9A5C",
     ["Hands-free cook mode, and a menu", "from a photo of your fridge."], "Next.js, TypeScript, Clerk"),
    ("invictors", "Invictors", "ringed", GOLD,
     ["Matches investors with certified advisors", "and fact-checks claims with AI."], "Next.js, Supabase, Clerk, AI"),
    ("zephyr", "Zephyr 2026", "gas", ROSE,
     ["Official site for LTCoE's biggest", "cultural fest, built as lead developer."], "Next.js, React, Tailwind"),
    ("urban2land", "Urban2Land", "earth", "#6EE7A0",
     ["A full shop for growing food on", "terraces and balconies."], "React, TypeScript, Supabase"),
]

WINS = [
    ("aimspark", "1st Prize", "Aimspark", "Innovation", GOLD),
    ("genesis", "1st Prize", "Genesis 1.0", "by GDG", GOLD),
    ("rookery", "1st Prize", "Rookery", "Hackathon", GOLD),
    ("mochatrade", "3rd Prize", "Mochatrade", "Hackathon", "#E8965A"),
]

# Single-stroke letters on a 76 x 100 grid
LETTERS = {
    "A": "M0,100 L31,9 Q38,-7 45,9 L76,100",
    "D": "M0,0 H36 Q76,0 76,40 V60 Q76,100 36,100 H0 Z",
    "R": "M0,100 V0 H48 Q76,0 76,28 Q76,56 48,56 H24 M46,56 L76,100",
    "S": "M74,0 H26 Q0,0 0,25 Q0,50 26,50 H50 Q76,50 76,75 Q76,100 50,100 H2",
    "H": "M0,0 V100 M76,0 V100 M0,50 H76",
    "P": "M0,100 V0 H48 Q76,0 76,29 Q76,58 48,58 H24",
    "L": "M0,0 V74 Q0,100 26,100 H70",
}


# ── Helpers ────────────────────────────────────────────────────────────────
def save(path, w, h, label, body, css=""):
    motion = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(label)}"><style>{TWINKLE}{css}{motion}</style>{body}</svg>\n',
        encoding="utf-8", newline="\n")


def text(x, y, s, size, fill, font=BODY, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>')


TWINKLE = ".s{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}"


def stars(n, w, h, seed, big=1.5):
    """Background stars; every fifth one twinkles."""
    rng, out = random.Random(seed), ""
    for i in range(n):
        tw = f' class="s" style="animation-delay:-{rng.uniform(0, 4):.1f}s"' if i % 5 == 0 else ""
        out += (f'<circle{tw} cx="{rng.uniform(4, w - 4):.0f}" cy="{rng.uniform(4, h - 4):.0f}" r="{rng.uniform(.4, big):.1f}" '
                f'fill="{rng.choice([STAR, STAR, STAR, "#BFD8FF", "#FFE3B8"])}" opacity="{rng.uniform(.35, .95):.2f}"/>')
    return out


def panel(w, h, rx=18, n=30, seed=1, sky=None):
    """Card background. `sky` limits the stars to the top part, away from the text."""
    return (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="{PANEL}" stroke="{EDGE}" stroke-width="1.5"/>'
            + stars(n, w, sky or h, seed, 1.1))


# ── Hero: a black hole ─────────────────────────────────────────────────────
def hero():
    w, h, cx, cy = 1200, 520, 900, 236
    rng = random.Random(5)

    def mix(t):  # white-hot inside, ember outside
        stops = [(0, (255, 250, 235)), (.25, (255, 209, 102)), (.6, (240, 112, 62)), (1, (110, 30, 60))]
        for (a, c1), (b, c2) in zip(stops, stops[1:]):
            if t <= b:
                f = (t - a) / (b - a)
                return "#%02x%02x%02x" % tuple(round(p + (q - p) * f) for p, q in zip(c1, c2))

    def disc(front):
        out, sweep = "", 0 if front else 1
        for k in range(46):
            t = k / 45
            rx, ry = 118 + 190 * t, 15 + 37 * t
            dash = f"{rng.randint(30, 170)} {rng.randint(3, 26)}"
            out += (f'<path class="d" style="animation-duration:{14 + 26 * t:.0f}s" d="M{-rx:.0f},0 A{rx:.0f},{ry:.0f} 0 0 {sweep} {rx:.0f},0" '
                    f'stroke="{mix(t)}" stroke-width="{rng.uniform(1.4, 4.6):.1f}" stroke-dasharray="{dash}" opacity="{.95 - .6 * t:.2f}"/>')
        return out

    halo = "".join(f'<circle r="{98 + k * 3.1:.1f}" stroke="{mix(k / 13)}" stroke-width="{3.4 - k * .17:.1f}" opacity="{.95 - k * .068:.2f}"/>'
                   for k in range(13))
    name = ""
    for row, word in enumerate(("ADARSH", "PAL")):
        for i, ch in enumerate(word):
            name += f'<path transform="translate({70 + i * 101} {84 + row * 138})" d="{LETTERS[ch]}"/>'
    body = f'''
<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath>
 <radialGradient id="g"><stop offset="0" stop-color="#F0703E" stop-opacity=".5"/><stop offset=".5" stop-color="#8A2A55" stop-opacity=".2"/><stop offset="1" stop-color="#8A2A55" stop-opacity="0"/></radialGradient>
 <radialGradient id="c"><stop offset="0" stop-color="#1B6C86" stop-opacity=".42"/><stop offset="1" stop-color="#1B6C86" stop-opacity="0"/></radialGradient>
 <linearGradient id="t"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
 <filter id="b" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter></defs>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{VOID}"/>
 <ellipse cx="220" cy="470" rx="520" ry="230" fill="url(#c)"/><ellipse cx="{cx}" cy="{cy}" rx="430" ry="330" fill="url(#g)"/>
 {stars(260, w, h, 11, 1.8)}
 <g transform="translate({cx} {cy}) rotate(-13)" fill="none">
  <g filter="url(#b)" opacity=".75"><circle r="112" stroke="#FFB35C" stroke-width="20"/><ellipse rx="225" ry="36" stroke="#F0703E" stroke-width="26"/></g>
  <g>{disc(False)}</g>{halo}<circle r="96" fill="#000"/><circle r="97" stroke="#FFF6E0" stroke-width="2"/>
  <g>{disc(True)}</g></g>
 <g class="m"><rect x="-130" width="130" height="2" fill="url(#t)"/></g>
 <g fill="none" stroke="{STAR}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round">{name}</g>
 {text(62, 422, "Full-stack developer, Mumbai, Earth", 34, STAR, HEAD, 700)}
 {text(62, 464, "Pulled in by hard problems and good products.", 27, MUTE)}
</g><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="21" fill="none" stroke="{EDGE}" stroke-width="2"/>'''
    css = (".d{animation:sp 30s linear infinite}@keyframes sp{to{stroke-dashoffset:-600}}"
           ".m{transform:translate(1240px,-40px) rotate(155deg);opacity:0;animation:me 11s 2s ease-in infinite}"
           "@keyframes me{0%{opacity:0;transform:translate(760px,-10px) rotate(155deg)}1%{opacity:1}"
           "7%,100%{opacity:0;transform:translate(330px,190px) rotate(155deg)}}")
    save(ASSETS / "hero.svg", w, h, "Adarsh Pal. Full-stack developer, Mumbai, Earth.", body, css)


# ── Section titles: your position in the solar system ──────────────────────
def signs():
    w, h = 850, 76
    looks = [("#B9A48C", 5), ("#E8C27A", 7), ("#5AA9E6", 7), ("#E0704A", 6), ("#E3B58A", 12), ("#EBD59B", 10), ("#8FE3E8", 8), ("#5C7CFA", 8)]
    for i, title in enumerate(SECTIONS):
        orbit = ""
        for k, (color, r) in enumerate(looks):
            x = 520 + k * 42
            if k == i:
                orbit += f'<circle class="o" cx="{x}" cy="38" r="{r + 6}" fill="none" stroke="{CYAN}" stroke-width="2"/>'
            orbit += f'<circle cx="{x}" cy="38" r="{r}" fill="{color}" opacity="{1 if k == i else .38}"/>'
            if k == 5:
                orbit += f'<ellipse cx="{x}" cy="38" rx="17" ry="4.5" fill="none" stroke="{color}" stroke-width="2" opacity="{1 if k == i else .38}" transform="rotate(-18 {x} 38)"/>'
        body = f'''<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="14"/></clipPath>
<radialGradient id="u"><stop offset=".5" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>
{panel(w, h, 14, 46, i + 3)}<g clip-path="url(#r)"><path d="M478,38 H{w}" stroke="{EDGE}" stroke-width="1.5"/><circle cx="478" cy="38" r="22" fill="url(#u)"/>{orbit}</g>
{text(28, 49, title, 32, STAR, HEAD, 700)}'''
        css = f".o{{transform-origin:{520 + i * 42}px 38px;animation:o 2.6s ease-in-out infinite}}@keyframes o{{50%{{transform:scale(1.18);opacity:.5}}}}"
        save(ASSETS / f"sign-{i + 1}.svg", w, h, title, body, css)


# ── Projects as planets ────────────────────────────────────────────────────
def blobs(rng, n, colors, lo, hi, flat=.6):
    """Texture tile 320 wide, drawn twice so it can scroll without a seam."""
    out = ""
    for _ in range(n):
        x, y, r, c = rng.uniform(0, 320), rng.uniform(-80, 80), rng.uniform(lo, hi), rng.choice(colors)
        pts = [(x + math.cos(a) * r * rng.uniform(.6, 1.25), y + math.sin(a) * r * flat * rng.uniform(.6, 1.25))
               for a in (j * math.tau / 9 for j in range(9))]
        mids = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(pts, pts[1:] + pts[:1])]
        for dx in (-320, 0, 320):
            d = f"M{mids[-1][0] + dx:.0f},{mids[-1][1]:.0f} " + " ".join(
                f"Q{p[0] + dx:.0f},{p[1]:.0f} {m[0] + dx:.0f},{m[1]:.0f}" for p, m in zip(pts, mids))
            out += f'<path d="{d}Z" fill="{c}"/>'
    return out


def bands(rng, colors):
    out, y = "", -82
    while y < 82:
        t, c = rng.uniform(8, 20), rng.choice(colors)
        bend = rng.choice([-6, 6])
        wave = f" q40,{bend} 80,0 q40,{-bend} 80,0" * 6
        out += f'<path d="M-320,{y:.0f}{wave} v{t + 8:.0f} h-960 Z" fill="{c}"/>'
        y += t
    return out


def planet(kind):
    rng = random.Random({"lava": 4, "ringed": 9, "gas": 3, "earth": 12}[kind])
    if kind == "lava":
        base, tex = "#5A1A12", blobs(rng, 40, ["#FF7A2F", "#FFB347", "#D9431E", "#7A2115"], 8, 26)
    elif kind == "earth":
        base = "#1565A8"
        tex = blobs(rng, 15, ["#2FA866", "#5BC46F", "#1F8553"], 18, 40, .8) + blobs(rng, 9, ["#FFFFFFB0"], 10, 26, .22)
    elif kind == "gas":
        base = "#C2496F"
        tex = bands(rng, ["#F2A7B5", "#D9587E", "#A83562", "#FFD3C8", "#8C2B59"]) + "".join(
            f'<ellipse cx="{x}" cy="26" rx="25" ry="13" fill="#FFE1D2"/><ellipse cx="{x}" cy="26" rx="15" ry="7" fill="#C2496F"/>' for x in (-250, 70, 390))
    else:
        base, tex = "#C99A3B", bands(rng, ["#FFE2A0", "#E8B95A", "#B98030", "#F6D084"])
    ring = "".join(f'<path d="M-{r},0 A{r},{r * .24:.0f} 0 0 {{}} {r},0" stroke="{c}" stroke-width="{s}"/>'
                   for r, c, s in ((112, "#FFE2A0", 9), (127, "#B98030", 6), (139, "#F6D084", 3)))
    wrap = lambda sweep: f'<g transform="rotate(-16)" fill="none" opacity=".9">{ring.replace("{}", sweep)}</g>' if kind == "ringed" else ""
    r = 64 if kind == "ringed" else 78
    return (f'{wrap("1")}<g clip-path="url(#p)"><g transform="scale({r / 78:.2f}) rotate(-12)"><rect x="-100" y="-100" width="200" height="200" fill="{base}"/>'
            f'<g class="t">{tex}</g></g></g><circle r="{r}" fill="url(#k)"/>{wrap("0")}', r)


def cards():
    w, h, gap = 420, 356, 8
    for i, (slug, name, kind, accent, lines, tech) in enumerate(PROJECTS):
        art, r = planet(kind)
        body = f'''<defs><clipPath id="p"><circle r="{r}"/></clipPath>
<radialGradient id="k" cx=".32" cy=".3" r=".85"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".4" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#02030A" stop-opacity=".93"/></radialGradient>
<radialGradient id="h"><stop offset=".5" stop-color="{accent}" stop-opacity=".38"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient></defs>
{panel(w, h, 18, 70, i + 20, 214)}<circle cx="210" cy="112" r="124" fill="url(#h)"/>
<g transform="translate(210 112)">{art}</g>
{text(24, 246, name, 28, STAR, HEAD, 700)}{text(396, 245, "Land here ↗", 17, accent, BODY, 700, "end")}
{text(24, 275, lines[0], 17, MUTE)}{text(24, 297, lines[1], 17, MUTE)}{text(24, 331, tech, 15, STAR, BODY, 700)}'''
        css = ".t{animation:t 36s linear infinite}@keyframes t{to{transform:translateX(-320px)}}"
        # The texture tile repeats every 320px, so start one tile to the right
        save(ASSETS / f"project-{slug}.svg", w, h + gap, f"{name}: {' '.join(lines)}", body, css)


# ── Hackathon trophies ─────────────────────────────────────────────────────
def wins():
    w, h, gap = 204, 232, 6
    for i, (slug, prize, a, b, color) in enumerate(WINS):
        body = f'''{panel(w, h, 18, 26, i + 40, 140)}
<defs><radialGradient id="h"><stop offset="0" stop-color="{color}" stop-opacity=".45"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>
<circle cx="102" cy="78" r="80" fill="url(#h)"/>
<g fill="none" stroke="{color}" stroke-width="7"><path d="M76,42 H56 Q54,76 84,80 M128,42 H148 Q150,76 120,80"/></g>
<path d="M72,30 H132 V58 Q132,92 108,98 V112 H122 Q128,112 128,120 V126 H76 V120 Q76,112 82,112 H96 V98 Q72,92 72,58 Z" fill="{color}"/>
<path class="s" d="M102,42 l5,12 13,1 -10,8 3,13 -11,-7 -11,7 3,-13 -10,-8 13,-1 Z" fill="{PANEL}"/>
{text(102, 160, prize, 17, color, BODY, 700, "middle")}{text(102, 188, a, 21, STAR, HEAD, 700, "middle")}{text(102, 211, b, 15, MUTE, BODY, 400, "middle")}'''
        save(ASSETS / f"win-{slug}.svg", w, h + gap, f"{prize}, {a} {b}", body)


# ── Footer: Earth from orbit ───────────────────────────────────────────────
def footer():
    w, h = 1200, 260
    body = f'''<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath>
<radialGradient id="e" gradientUnits="userSpaceOnUse" cx="600" cy="1300" r="1180"><stop offset=".93" stop-color="#061327"/><stop offset=".985" stop-color="#0F4C81"/><stop offset="1" stop-color="{CYAN}"/></radialGradient>
<radialGradient id="a" gradientUnits="userSpaceOnUse" cx="600" cy="1300" r="1260"><stop offset=".93" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient></defs>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{VOID}"/>{stars(150, w, 150, 31, 1.7)}
<circle cx="600" cy="1300" r="1260" fill="url(#a)"/><circle cx="600" cy="1300" r="1172" fill="url(#e)"/>
{text(600, 212, "The universe is big. Let's build something in it.", 32, STAR, HEAD, 700, "middle")}</g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="21" fill="none" stroke="{EDGE}" stroke-width="2"/>'''
    save(ASSETS / "footer.svg", w, h, "The universe is big. Let's build something in it.", body)


if __name__ == "__main__":
    for draw in (hero, signs, cards, wins, footer):
        draw()
