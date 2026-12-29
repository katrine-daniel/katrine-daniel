"""Draw the last year of GitHub contributions as a pixel city and a navy heatmap.

Usage: python scripts/contribution_city.py assets/contributions.svg
Needs GITHUB_TOKEN and GITHUB_USER, or a saved API response as a second argument.
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
LEVELS = {"NONE": "#101f47", "FIRST_QUARTILE": "#1f48a8", "SECOND_QUARTILE": "#3b7bff",
          "THIRD_QUARTILE": "#38d5ff", "FOURTH_QUARTILE": "#c4f5ff"}
SANS = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""
PALETTE = {"H": "#6b4560", "h": "#8f6080", "S": "#f3c19d", "P": "#ee9aa0", "R": "#c65d6b", "K": "#0a1230", "C": "#38d5ff", "W": "#dfe8ff", "w": "#a9bbea", "B": "#3b7bff", "J": "#2f58c9", "F": "#ffffff", "L": "#59e0a7", "l": "#2ea77d"}
SPRITES = {
    "hero": [
        "....CCCCCCCC....",
        "...CHHhhHHHHC...",
        "..CHHhhHHHHHHC..",
        "..HHHHHHHHHHHH..",
        "..HHHSSSSSSHHH..",
        ".CCHSSSSSSSSHCC.",
        ".CCHSKSSSSKSHCC.",
        ".CCHSKSSSSKSHCC.",
        "..HHPSSSSSSPHH..",
        "..HHSSSRRSSSHH..",
        "..HHHSSSSSSHHH..",
        "..HHWWWSSWWWHH..",
        "..HWWWWWWWWWWH..",
        "..HWWWBWWBWWWH..",
        "...WWWwWWwWWW...",
        "...SWWWWWWWWS...",
        "....JJJJJJJJ....",
        "....JJJ..JJJ....",
        "....JJJ..JJJ....",
        "...FFFF..FFFF..."
    ],
    "hero2": [
        "....CCCCCCCC....",
        "...CHHhhHHHHC...",
        "..CHHhhHHHHHHC..",
        "..HHHHHHHHHHHH..",
        "..HHHSSSSSSHHH..",
        ".CCHSSSSSSSSHCC.",
        ".CCHSKSSSSKSHCC.",
        ".CCHSKSSSSKSHCC.",
        "..HHPSSSSSSPHH..",
        "..HHSSSRRSSSHH..",
        "..HHHSSSSSSHHH..",
        "..HHWWWSSWWWHH..",
        "..HWWWWWWWWWWH..",
        "..HWWWBWWBWWWH..",
        "...WWWwWWwWWW...",
        "...SWWWWWWWWS...",
        "....JJJJJJJJ....",
        "...JJJ....JJJ...",
        "..FFFF....JJJ...",
        "..........FFFF.."
    ],
    "slime": [
        ".....LLLL.....",
        "...LLFFLLLL...",
        "..LLFLLLLLLL..",
        ".LLLLLLLLLLLL.",
        ".LLKKLLLLKKLL.",
        "LLLKKLLLLKKLLL",
        "LLLLLLKKLLLLLL",
        "LLLLLLLLLLLLLL",
        ".llllllllllll."
    ]
}


def fetch():
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding="utf-8") as f:
            data = json.load(f)
    else:
        body = json.dumps({"query": QUERY, "variables": {"login": os.environ["GITHUB_USER"]}}).encode()
        req = urllib.request.Request("https://api.github.com/graphql", body, {
            "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


def text(x, y, s, size, fill, extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" {SANS} {extra}>{s}</text>'


def sprite(name, x, floor, u, cls=""):
    rows = SPRITES[name]
    cells = "".join(rect(c, r, 1, 1, PALETTE[k]) for r, row in enumerate(rows) for c, k in enumerate(row) if k != ".")
    return f'<g transform="translate({x:g} {floor - len(rows) * u:g}) scale({u:g})"><g class="{cls}">{cells}</g></g>'


def moon(cx, cy, r, u):
    out = ""
    for j in range(-r, r):
        half = int((r * r - (j + .5) ** 2) ** .5 + .5)
        out += rect(cx - half * u, cy + j * u, 2 * half * u, u, "#cfe2ff")
    return out + rect(cx - 3 * u, cy - 4 * u, 3 * u, 2 * u, "#a9c6f5") + rect(cx + u, cy + u, 3 * u, 3 * u, "#a9c6f5")


def draw(cal):
    W, H, LEFT, PITCH, CELL, ROAD, GRID = 1200, 470, 88, 20, 16, 252, 300
    rng = random.Random(5)
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    top = max(totals) or 1
    best = max(days, key=lambda d: d["contributionCount"])
    date = lambda s: dt.date.fromisoformat(s)

    b = rect(0, 0, W, H, "url(#sky)")
    for _ in range(60):
        cls = 'class="tw"' if rng.random() < .4 else 'opacity=".6"'
        b += rect(rng.randrange(W), rng.randrange(ROAD - 60), 2, 2, rng.choice(["#dfe8ff", "#7fb4ff"]), cls)
    b += moon(130, 128, 8, 4)
    b += text(36, 48, f'{cal["totalContributions"]:,} contributions in the last year', 25, "#ffffff", 'font-weight="700"')
    if best["contributionCount"]:
        d = date(best["date"])
        b += text(W - 36, 48, f'Busiest day: {best["contributionCount"]} on {d.day} {d:%b}', 18, "#9db6ee", 'text-anchor="end"')

    # one building per week; height follows that week's total
    for i, n in enumerate(totals):
        x = LEFT + i * PITCH
        if not n:
            b += rect(x, ROAD - 8, CELL + 2, 8, "#0d1d47")
            continue
        h = 20 + round((n / top) ** .5 * 130 / 4) * 4
        name = f'Week of {weeks[i]["contributionDays"][0]["date"]}: {n}'
        b += f'<g><title>{name}</title>' + rect(x, ROAD - h, CELL + 2, h, "#15367c") + rect(x, ROAD - h, CELL + 2, 3, "#4f8dff")
        lit = .35 + .6 * n / top
        for y in range(ROAD - h + 8, ROAD - 6, 9):
            for wx in (x + 3, x + 11):
                b += rect(wx, y, 4, 5, rng.choice(["#ffd257", "#ffd257", "#38d5ff"]) if rng.random() < lit else "#0d2456")
        if h > 100:
            b += rect(x + 8, ROAD - h - 12, 2, 12, "#4f8dff") + rect(x + 7, ROAD - h - 15, 4, 4, "#ff5d7a", 'class="tw"')
        b += "</g>"
    b += rect(0, ROAD, W, 3, "#4f8dff") + rect(0, ROAD + 3, W, 5, "#234a9e")
    b += '<g class="walk">' + sprite("slime", 0, ROAD, 2, "hop") + sprite("hero", 46, ROAD, 2, "f1") + sprite("hero2", 46, ROAD, 2, "f2") + "</g>"

    # daily heatmap
    last_x, prev = -99, None
    for i, w in enumerate(weeks):
        x = LEFT + i * PITCH
        m = date(w["contributionDays"][0]["date"])
        if m.month != prev and x - last_x > 44 and i < len(weeks) - 1:
            b += text(x, GRID - 11, f"{m:%b}", 14, "#9db6ee")
            last_x = x
        prev = m.month
        for d in w["contributionDays"]:
            y = GRID + (date(d["date"]).isoweekday() % 7) * PITCH
            b += rect(x, y, CELL, CELL, LEVELS[d["contributionLevel"]], 'rx="3"')
    for row, s in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b += text(LEFT - 12, GRID + row * PITCH + 13, s, 14, "#9db6ee", 'text-anchor="end"')
    b += text(W - 194, H - 14, "Less", 14, "#9db6ee", 'text-anchor="end"')
    for i, c in enumerate(LEVELS.values()):
        b += rect(W - 184 + i * 20, H - 27, CELL, CELL, c, 'rx="3"')
    b += text(W - 78, H - 14, "More", 14, "#9db6ee")
    b += f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="14" fill="none" stroke="#2f58c9" stroke-width="3"/>'

    css = """.tw{animation:tw 3s ease-in-out infinite}.f1{animation:a .6s steps(1) infinite}.f2{opacity:0;animation:b .6s steps(1) infinite}
.hop{animation:hop 1.1s ease-in-out infinite}.walk{animation:walk 28s linear infinite}
@keyframes tw{0%,100%{opacity:.95}50%{opacity:.25}}@keyframes a{0%{opacity:1}50%{opacity:0}}@keyframes b{0%{opacity:0}50%{opacity:1}}
@keyframes hop{0%,55%,100%{transform:translateY(0)}28%{transform:translateY(-3px)}}
@keyframes walk{from{transform:translateX(-90px)}to{transform:translateX(1210px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""
    label = f'{cal["totalContributions"]} GitHub contributions in the last year, shown as a night city and a daily heatmap'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">'
            f'<title>{label}</title><style>{css}</style><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#050a1c"/><stop offset=".53" stop-color="#0f2658"/><stop offset=".56" stop-color="#081230"/>'
            f'<stop offset="1" stop-color="#081230"/></linearGradient><clipPath id="k"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>'
            f'<g clip-path="url(#k)" shape-rendering="crispEdges">{b}</g></svg>\n')


if __name__ == "__main__":
    svg = draw(fetch())
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
