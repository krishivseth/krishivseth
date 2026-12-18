"""Pixel-studio styled SVG panels for the GitHub profile README.

An evening pixel-art room for the header (drawn by room_base.py, animated here), then flat navy cards with pixel-font labels.
Everything is static SVG with a little CSS animation (GitHub strips scripts and
external fonts), drawn at the width GitHub shows it (about 860 px). Every panel also gets a phone
version (m-*.svg, 320 px wide) that the README swaps in on narrow screens.
Data is real: contributions, commits, languages and New York weather are
fetched when this runs, with the last copies kept in *.json for offline runs.
Run: python3 gen.py
"""
import base64, datetime, hashlib, html, json, math, os, pathlib, random, textwrap, urllib.request

HERE = pathlib.Path(__file__).parent
OUT = HERE / "assets-v10"
USER = "krishivseth"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
BG, BORDER, INSET, LINE2 = "#0d1320", "#1e2638", "#121a2b", "#243049"
TEXT, BODY, MUTED, DIM = "#f0f6fc", "#c9d1d9", "#8b949e", "#5d6675"
GREEN, SGREEN, SBLUE = "#4ade80", "#4ade80", "#79b8ff"
E = lambda s: html.escape(str(s), quote=True)
W, HALF, GUT = 860, 424, 6  # two half cards sit flush in a row; each carries a GUT-wide clear strip on its inner edge
PW, PHALF = 320, 154  # phone layout: the README column is about 290-350 px wide there
# Phone art is used wherever the README column is narrower than about 520 px: phones, and the
# two-column profile layout on small tablets and narrow desktop windows.
PHONE_MQ = "(max-width: 600px), (min-width: 768px) and (max-width: 900px)"

_G = """A 01110 10001 10001 11111 10001 10001 10001|B 11110 10001 10001 11110 10001 10001 11110|C 01111 10000 10000 10000 10000 10000 01111
D 11110 10001 10001 10001 10001 10001 11110|E 11111 10000 10000 11110 10000 10000 11111|F 11111 10000 10000 11110 10000 10000 10000
G 01111 10000 10000 10011 10001 10001 01111|H 10001 10001 10001 11111 10001 10001 10001|I 11111 00100 00100 00100 00100 00100 11111
J 00111 00010 00010 00010 00010 10010 01100|K 10001 10010 10100 11000 10100 10010 10001|L 10000 10000 10000 10000 10000 10000 11111
M 10001 11011 10101 10101 10001 10001 10001|N 10001 11001 10101 10011 10001 10001 10001|O 01110 10001 10001 10001 10001 10001 01110
P 11110 10001 10001 11110 10000 10000 10000|Q 01110 10001 10001 10001 10101 10010 01101|R 11110 10001 10001 11110 10100 10010 10001
S 01111 10000 10000 01110 00001 00001 11110|T 11111 00100 00100 00100 00100 00100 00100|U 10001 10001 10001 10001 10001 10001 01110
V 10001 10001 10001 10001 10001 01010 00100|W 10001 10001 10001 10101 10101 11011 10001|X 10001 10001 01010 00100 01010 10001 10001
Y 10001 10001 01010 00100 00100 00100 00100|Z 11111 00001 00010 00100 01000 10000 11111|0 01110 10001 10011 10101 11001 10001 01110
1 00100 01100 00100 00100 00100 00100 01110|2 01110 10001 00001 00010 00100 01000 11111|3 11110 00001 00001 01110 00001 00001 11110
4 00010 00110 01010 10010 11111 00010 00010|5 11111 10000 11110 00001 00001 10001 01110|6 00110 01000 10000 11110 10001 10001 01110
7 11111 00001 00010 00100 01000 01000 01000|8 01110 10001 10001 01110 10001 10001 01110|9 01110 10001 10001 01111 00001 00010 01100
> 10000 01000 00100 00010 00100 01000 10000|, 00000 00000 00000 00000 00000 00100 01000|. 00000 00000 00000 00000 00000 00000 00100
- 00000 00000 00000 11111 00000 00000 00000|/ 00001 00001 00010 00100 01000 10000 10000|+ 00000 00100 00100 11111 00100 00100 00000
' 00100 00100 00000 00000 00000 00000 00000|! 00100 00100 00100 00100 00100 00000 00100|? 01110 10001 00001 00010 00100 00000 00100"""
FONT = {g.split()[0]: g.split()[1:] for row in _G.splitlines() for g in row.split("|")}
FONT[" "] = ["00000"] * 7


def t(x, y, s, size=12, fill=TEXT, weight="normal", anchor="start", extra="", family=MONO):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{E(s)}</text>'


def cw(s, size):
    return len(s) * size * 0.6


def pix(x, y, s, u=2, fill=GREEN):
    """Text in the 5x7 pixel font; each pixel is u px. Horizontal runs are merged into one rect."""
    out = []
    for i, ch in enumerate(s.upper()):
        for ry, row in enumerate(FONT.get(ch, FONT["?"])):
            cx = 0
            while cx < 5:
                if row[cx] == "1":
                    n = 1
                    while cx + n < 5 and row[cx + n] == "1":
                        n += 1
                    out.append(f'<rect x="{x + (i*6 + cx)*u:g}" y="{y + ry*u:g}" width="{n*u:g}" height="{u:g}"/>')
                    cx += n
                else:
                    cx += 1
    return f'<g fill="{fill}" shape-rendering="crispEdges">{"".join(out)}</g>'


def pw(s, u=2):
    return (len(s) * 6 - 1) * u


def chip(x, y, s, fg=BODY, size=10.5):
    w = int(cw(s, size) + 16)
    return f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="3" fill="{INSET}" stroke="{LINE2}"/>' + t(x + w / 2, y + 15, s, size, fg, "bold", "middle"), w


def card(name, w, h, body, label=None, right=None, style="", lx=20, side=None):
    """side: 'l' or 'r' for a half card, which adds the clear strip on its inner edge."""
    full, off = w + (GUT if side else 0), (GUT if side == "r" else 0)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{full}" height="{h}" viewBox="{-off} 0 {full} {h}" role="img" aria-label="{E(label or name)}">',
           f'<style>{style}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>' if style else "",
           f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="{BG}" stroke="{BORDER}"/>']
    if label:
        svg.append(pix(lx, 18, "> " + label, 2, GREEN))
    if right:
        svg.append(t(w - lx, 30, right, 10.5, MUTED, anchor="end"))
    svg += body + ["</svg>"]
    (OUT / f"{name}.svg").write_text("\n".join(x for x in svg if x))


def heading(name, label, w=W, prefix=""):
    h = 40
    x = 4 + pw("> " + label, 3) + 18
    (OUT / f"{prefix}h-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}">'
        + pix(4, 9, "> " + label, 3, GREEN) + f'<line x1="{x}" y1="20" x2="{w - 4}" y2="20" stroke="{LINE2}" stroke-width="2" stroke-dasharray="2 6"/></svg>')


# ================================================================ data
def contributions():
    """Real contribution calendar for the last year. Falls back to the committed copy when offline."""
    cache = HERE / "contrib.json"
    try:
        req = urllib.request.Request(f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last", headers={"User-Agent": "profile-readme"})
        data = json.loads(urllib.request.urlopen(req, timeout=20).read())
        if data.get("contributions"):
            cache.write_text(json.dumps(data))
    except Exception:
        data = json.loads(cache.read_text())
    return data["contributions"]



# ================================================================ pixel room
def fetch(url, cache_name):
    """GET JSON, keeping a committed copy so the panels still build offline."""
    cache = HERE / cache_name
    try:
        headers = {"User-Agent": "profile-readme"}
        if "api.github.com" in url and os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
        data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20).read())
        cache.write_text(json.dumps(data))
        return data
    except Exception:
        return json.loads(cache.read_text()) if cache.exists() else None


def recent_commits(limit=10):
    """Latest commit subjects from the most recently pushed public repos."""
    cache = HERE / "commits.json"
    try:
        repos = fetch(f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=8", "repos.json") or []
        out = []
        for r in [r for r in repos if not r["fork"] and r["name"] != USER][:3]:
            req = urllib.request.Request(f"https://api.github.com/repos/{USER}/{r['name']}/commits?per_page=4", headers={"User-Agent": "profile-readme"})
            for c in json.loads(urllib.request.urlopen(req, timeout=20).read()):
                out.append(f"{r['name']}: {c['commit']['message'].splitlines()[0]}")
        if out:
            cache.write_text(json.dumps(out))
            return out[:limit]
    except Exception:
        pass
    return json.loads(cache.read_text())[:limit] if cache.exists() else ["no recent public commits"]


def weather():
    """Today's weather in New York from open-meteo: 'snow', 'rain', 'cloud' or 'clear', plus day/night."""
    d = fetch("https://api.open-meteo.com/v1/forecast?latitude=40.71&longitude=-74.01&current=weather_code,is_day", "weather.json")
    cur = (d or {}).get("current", {})
    code = cur.get("weather_code", 0)
    kind = "snow" if code in (71, 73, 75, 77, 85, 86) else "rain" if (51 <= code <= 67 or 80 <= code <= 82 or code >= 95) else "cloud" if code in (2, 3, 45, 48) else "clear"
    return kind, bool(cur.get("is_day", 0))


LANG_COLORS = {"Qwen-VL": "#a78bfa", "Full-stack": "#f472b6", "AI agents": "#4ade80", "Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Go": "#00ADD8", "HTML": "#e34c26", "Jupyter Notebook": "#DA5B0B", "Processing": "#0096D8", "Java": "#b07219", "Rust": "#dea584", "C++": "#f34b7d"}


ROOM_VIEW = (118, 278)  # the part of the wide room that is shown: first column and width, in room units
TORCH = ["....#....", "...##....", "...###...", "..####...", "..#####..", ".######..", ".#######.", "..#####..", ".........", "#########", ".#######.", "..#####..", "...###...", "...###...", "...###..."]
TORCH2 = [".....#...", "....##...", "...###...", "...####..", "..#####..", "..######.", ".#######.", "..#####.."]
ALIEN = ["..#.....#..", "...#...#...", "..#######..", ".##.###.##.", "###########", "#.#######.#", "#.#.....#.#"]


def night_room():
    """The header: the evening room from room_base.py (a PNG, embedded) with everything that moves drawn on top.

    Units are the room's own grid. Each group of furniture is drawn at its place in the wide room and moved by
    the layout's offset, so the same animation fits the wide room and the restacked phone room. Live parts: today's New York weather in the window, and the
    monitor, where every bar is one word of a real recent commit message.
    """
    lit = json.loads((HERE / "room-base.json").read_text())["lit"]
    rnd = random.Random(7)
    kind, _ = weather()
    commits = recent_commits()
    o = []
    R = lambda x, y, w, h, fill, extra="": o.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{(" " + extra) if extra else ""}/>')
    an = lambda cls, delay=None, **v: f'class="{cls}" style="' + (f"animation-delay:{delay:.2f}s;" if delay is not None else "") + "".join(f"--{k}:{val};" for k, val in v.items()) + '"'

    def sprite(x, y, rows, fill, k=1, extra=""):
        o.append(f'<g fill="{fill}"{(" " + extra) if extra else ""}>')
        for ry, row in enumerate(rows):
            cx = 0
            while cx < len(row):
                if row[cx] == "#":
                    n = 1
                    while cx + n < len(row) and row[cx + n] == "#":
                        n += 1
                    o.append(f'<rect x="{x + cx*k:g}" y="{y + ry*k:g}" width="{n*k:g}" height="{k:g}"/>'); cx += n
                else:
                    cx += 1
        o.append("</g>")

    o.append("<g transform=\"translate({win})\">")
    # ---- window: stars, a shooting star, a plane, city lights going on and off, today's weather
    wx, wy, ww, wh = 134, 9, 54, 40
    o.append('<clipPath id="panes"><rect x="134" y="9" width="25" height="19"/><rect x="161" y="9" width="27" height="19"/><rect x="134" y="30" width="25" height="19"/><rect x="161" y="30" width="27" height="19"/></clipPath>'
             '<clipPath id="pane1"><rect x="134" y="9" width="25" height="19"/></clipPath><clipPath id="pane2"><rect x="161" y="9" width="27" height="19"/></clipPath>')
    n = 0
    while n < 16:
        sx, sy = rnd.randint(270, 373) / 2, rnd.randint(20, 52) / 2
        if 158 <= sx <= 161.5 or (140 <= sx <= 152 and sy <= 22) or (171 <= sx <= 177 and sy >= 13):  # mullion, moon, spire
            continue
        R(sx, sy, .5, .5, "#e6ecff", an("tw", rnd.uniform(0, 4))); n += 1
    o.append('<g clip-path="url(#pane1)"><g class="shoot"><rect x="133" y="12" width="2.5" height=".5" fill="#fff"/><rect x="131" y="11.5" width="2" height=".5" fill="#fff" opacity=".5"/></g></g>')
    o.append('<g clip-path="url(#pane2)"><g class="plane"><rect x="160" y="12" width=".5" height=".5" fill="#ff5a5a" class="blink"/></g></g>')
    flick = [w for w in lit if not (139 <= w[0] <= 150 and w[1] >= 37) and not 158.5 <= w[0] <= 161.5 and not 26.5 <= w[1] <= 30
             and (w[2] != "#231d47" or w[1] + 1 <= 38)]
    for x, y, c in rnd.sample(flick, min(14, len(flick))):
        R(x, y, .5, 1, c, an("win", -rnd.uniform(0, 20), d=f"{rnd.uniform(9, 20):.1f}s"))
    o.append('<g clip-path="url(#panes)">')
    if kind in ("cloud", "rain", "snow"):
        for cx, cy, cl in [(128, 13, 12), (150, 18, 16), (112, 22, 10)]:
            o.append(f'<g class="drift" style="animation-delay:-{cx % 37}s" fill="#3a3560" opacity=".9"><rect x="{cx}" y="{cy}" width="{cl}" height="2"/><rect x="{cx + 2}" y="{cy - 1.5}" width="{cl - 5}" height="1.5"/></g>')
    if kind in ("rain", "snow"):
        for _ in range(22):
            px, d = rnd.randint(268, 375) / 2, rnd.uniform(0, 3)
            if kind == "rain":
                R(px, 6, .5, 2, "#8fd3ff", f'opacity=".7" class="fall" style="animation-delay:-{d:.2f}s;animation-duration:{rnd.uniform(0.7, 1.1):.2f}s"')
            else:
                R(px, 7, .5, .5, "#f8fafc", f'class="fall" style="animation-delay:-{d:.2f}s;animation-duration:{rnd.uniform(3.5, 6):.2f}s"')
    o.append("</g>")

    o.append("</g><g transform=\"translate({frames})\">")
    # ---- posters: the torch flame flickers, a scan line checks the shield, the invader descends and gets shot
    R(250.5, 10.5, 11, 17, "#3a0a5e")
    sprite(251.5, 11.5 + 8, TORCH[8:], "#e9e3f5")
    sprite(251.5, 11.5, TORCH[:8], "#ffd27a", extra='class="fl1"'); sprite(251.5, 11.5, TORCH2, "#ff9d4d", extra='class="fl2"')
    o.append('<clipPath id="shield"><rect x="272.5" y="13.5" width="9" height="11"/></clipPath><g clip-path="url(#shield)"><rect class="scan" x="272.5" y="12.5" width="9" height="1" fill="#c8ffe0" opacity=".75"/></g>')
    R(292.5, 10.5, 11, 17, "#070b1c")
    for sx, sy in [(294, 12), (301.5, 14.5), (296.5, 24), (302.5, 21)]:
        R(sx, sy, .5, .5, "#5b6aa8")
    o.append('<g class="inv">'); sprite(292.5, 11.5, ALIEN, "#7dd3fc")
    sprite(292.5, 18.5, ["...##.##..."], "#7dd3fc", extra='class="legA"'); sprite(292.5, 18.5, ["..##...##.."], "#7dd3fc", extra='class="legB"'); o.append("</g>")
    R(297.5, 26, 1, 1, "#4ade80"); R(297.75, 24.5, .5, 1.5, "#fef08a", 'class="shot"')

    o.append("</g><g transform=\"translate({desk})\">")
    # ---- desk: lamp breathing, chai steam, real commits on the big screen, agents passing work on the small one
    o.append('<ellipse class="glow" cx="231.5" cy="54" rx="24" ry="18" fill="url(#lampg)"/>')
    for i, (sx, d) in enumerate([(232, 0), (233, .8), (232.5, 1.6)]):
        R(sx, 53.5, .5, 1, "#ffffff", an("steam", d))
    scr = (239.5, 38.5, 31, 17)
    rows = []
    for msg in commits:
        repo, _, text = msg.partition(": ")
        col = ["#4ade80", "#79b8ff", "#fbbf24", "#f472b6"][sum(map(ord, repo)) % 4]
        x, segs = 1.5, [(0, 1.5, "#fbbf24")]
        for word in text.split():
            ln = min(7, max(1, round(len(word) / 2) / 1.0 * .5 + .5))
            if x + ln > scr[2] - 2.5:
                break
            segs.append((x + 1, ln, col if len(segs) > 1 else "#f0f6fc")); x += ln + 1
        rows.append(segs)
    pitch, nrow = 1.5, len(rows)
    o.append(f'<clipPath id="scr"><rect x="{scr[0] + 1}" y="{scr[1] + 3}" width="{scr[2] - 2}" height="{scr[3] - 4.5}"/></clipPath>')
    R(scr[0] + 1.5, scr[1] + 1.5, 2, .5, "#fbbf24"); R(scr[0] + 4.5, scr[1] + 1.5, 9, .5, "#fbbf24")
    o.append(f'<g clip-path="url(#scr)"><g class="scroll">')
    for rep_ in range(2):
        for i, segs in enumerate(rows):
            for x, ln, col in segs:
                R(scr[0] + 1.5 + x, scr[1] + 3.5 + (rep_ * nrow + i) * pitch, ln, .5, col)
    o.append("</g></g>")
    R(scr[0] + 1.5, scr[1] + scr[3] - 1.5, 1.5, .5, "#4ade80"); R(scr[0] + 3.5, scr[1] + scr[3] - 1.5, .5, .5, "#ffffff", 'class="blink"')
    hub = (283.5, 49.5)
    nodes = [(278, 46, "#4ade80"), (289, 46, "#79b8ff"), (277.5, 53, "#fbbf24"), (289.5, 53, "#fb7185"), (283.5, 45, "#a78bfa")]
    for nx, ny, _ in nodes:
        o.append(f'<line x1="{hub[0] + .5}" y1="{hub[1] + .5}" x2="{nx + .5}" y2="{ny + .5}" stroke="#2f4a55" stroke-width=".5"/>')
    for i, (nx, ny, c) in enumerate(nodes):
        R(hub[0] + .25, hub[1] + .25, .5, .5, c, an("pkt", i * 1.2, dx=f"{nx - hub[0]:g}px", dy=f"{ny - hub[1]:g}px"))
        R(nx, ny, 1, 1, c, an("node", i * 1.2))
    R(hub[0] - .25, hub[1] - .25, 1.5, 1.5, "#ffffff")
    for i in range(3):  # the three small computers under the desk hand a job down the stack
        R(239.5, 72 + i * 4.5, .5, .5, "#aaffc8", an("led", i * .5))

    o.append("</g><g transform=\"translate({shelf})\">")
    # ---- shelves: a glint runs along the trophies, the camera takes a photo, the guitar gets plucked
    for i in range(5):
        R(331.5 + i * 10.5, 22, 1, 3, "#fff6c8", an("glint", i * .35))
    R(359.5, 45.5, .5, .5, "#ff4d3a", 'class="blink"')
    o.append('<g class="flash"><circle cx="351" cy="43.2" r="5" fill="url(#flashg)"/><rect x="350" y="42.5" width="2" height="1.5" fill="#fff"/></g>')
    o.append("</g><g transform=\"translate({guitar})\">")
    R(388.25, 24, .5, 42, "#f4f6f9", 'class="pluck" opacity=".8"')
    for i, (nx, d) in enumerate([(382, 0), (384.5, 1.1)]):
        o.append(f'<g {an("note", d)} fill="#c4b5fd"><rect x="{nx + 1.5}" y="40" width=".5" height="3"/><rect x="{nx + 1.5}" y="40" width="1.5" height=".5"/><rect x="{nx}" y="42.5" width="2" height="1.5"/></g>')

    o.append("</g>")
    nscroll = nrow * pitch
    style = (".tw{animation:tw 3.6s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}"
             ".blink{animation:bl 1.2s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
             ".win{opacity:0;animation:win var(--d) steps(1) infinite}@keyframes win{35%{opacity:1}70%{opacity:0}}"
             ".shoot{opacity:0;animation:shoot 13s linear infinite}@keyframes shoot{0%,88%{opacity:0;transform:translate(0,0)}89%{opacity:1}96%{opacity:1}97%,100%{opacity:0;transform:translate(26px,13px)}}"
             ".plane{animation:plane 34s linear infinite}@keyframes plane{from{transform:translate(0,0)}60%,100%{transform:translate(30px,-3px)}}"
             f".fall{{animation:fall 1s linear infinite}}@keyframes fall{{to{{transform:translateY(46px)}}}}"
             ".drift{animation:drift 46s linear infinite}@keyframes drift{from{transform:translateX(0)}to{transform:translateX(80px)}}"
             ".fl1{animation:bl .9s steps(1) infinite}.fl2{animation:bl .9s steps(1) infinite;animation-delay:-.45s}"
             ".scan{animation:scan 5s ease-in-out infinite}@keyframes scan{0%,20%{transform:translateY(0);opacity:0}25%{opacity:.75}60%{transform:translateY(12px);opacity:.75}65%,100%{transform:translateY(12px);opacity:0}}"
             ".inv{animation:inv 7s steps(1) infinite}@keyframes inv{0%{transform:translateY(0);opacity:1}18%{transform:translateY(1.5px)}36%{transform:translateY(3px)}54%{transform:translateY(4.5px)}72%{transform:translateY(4.5px);opacity:.3}76%{transform:translateY(4.5px);opacity:1}80%{transform:translateY(4.5px);opacity:.3}84%,100%{transform:translateY(4.5px);opacity:0}}"
             ".legA{animation:bl 1s steps(1) infinite}.legB{animation:bl 1s steps(1) infinite;animation-delay:-.5s}"
             ".shot{opacity:0;animation:shot 7s linear infinite}@keyframes shot{0%,63%{opacity:0;transform:translateY(0)}64%{opacity:1;transform:translateY(0)}72%{opacity:1;transform:translateY(-3.5px)}73%,100%{opacity:0;transform:translateY(-3.5px)}}"
             ".glow{animation:glow 4.5s ease-in-out infinite}@keyframes glow{0%,100%{opacity:.25}50%{opacity:.6}}"
             ".steam{opacity:0;animation:steam 2.4s ease-out infinite}@keyframes steam{0%{opacity:0;transform:translateY(0)}30%{opacity:.7}100%{opacity:0;transform:translate(.5px,-5px)}}"
             f".scroll{{animation:scroll {nrow*1.4:.1f}s steps({nrow}) infinite}}@keyframes scroll{{to{{transform:translateY(-{nscroll:g}px)}}}}"
             ".pkt{opacity:0;animation:pkt 6s ease-in-out infinite}@keyframes pkt{0%{opacity:1;transform:translate(0,0)}12%{opacity:1;transform:translate(var(--dx),var(--dy))}13%,100%{opacity:0;transform:translate(var(--dx),var(--dy))}}"
             ".node{animation:node 6s steps(1) infinite}@keyframes node{0%,11%{opacity:.45}12%{opacity:1}30%,100%{opacity:.45}}"
             ".led{opacity:0;animation:led 2.4s steps(1) infinite}@keyframes led{0%{opacity:1}20%,100%{opacity:0}}"
             ".glint{opacity:0;animation:glint 6s steps(1) infinite}@keyframes glint{0%{opacity:1}5%,100%{opacity:0}}"
             ".flash{opacity:0;animation:flash 11s linear infinite}@keyframes flash{0%,90%{opacity:0}91%{opacity:1}93%{opacity:.2}94%{opacity:.9}97%,100%{opacity:0}}"
             ".pluck{opacity:0;animation:pluck 8s linear infinite}@keyframes pluck{0%,2%,4%,6%,8%{opacity:.8;transform:translateX(.5px)}1%,3%,5%,7%{opacity:.8;transform:translateX(-.5px)}9%,100%{opacity:0;transform:translateX(0)}}"
             ".note{opacity:0;animation:note 8s ease-out infinite}@keyframes note{0%{opacity:0;transform:translate(0,0)}4%{opacity:1}30%{opacity:0;transform:translate(-3px,-14px)}100%{opacity:0;transform:translate(-3px,-14px)}}"
             "@media (prefers-reduced-motion: reduce){*{animation:none!important}}")

    def frame(base, view=None):
        """One layout of the room: its picture from room_base.py, with the moving parts shifted to match."""
        meta = json.loads((HERE / f"{base}.json").read_text())
        gw, gh = meta["size"]
        vx, vw = view or (0, gw)
        png = base64.b64encode((HERE / f"{base}.png").read_bytes()).decode()
        moving = "".join(o).format(**{k: f"{dx} {dy}" for k, (dx, dy) in meta["layout"].items()})
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw * 4}" height="{gh * 4}" viewBox="{vx} 0 {vw} {gh}" role="img" aria-label="A pixel-art room in the evening">'
                f'<style>{style}</style><defs><clipPath id="room"><rect x="{vx}" width="{vw}" height="{gh}" rx="1.5"/></clipPath>'
                '<radialGradient id="lampg"><stop offset="0" stop-color="#ffd27a" stop-opacity=".35"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>'
                '<radialGradient id="flashg"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
                f'<g clip-path="url(#room)"><image href="data:image/png;base64,{png}" width="{gw}" height="{gh}" style="image-rendering:pixelated"/>'
                f'<g shape-rendering="crispEdges">{moving}</g></g>'
                f'<rect x="{vx + .12}" y=".12" width="{vw - .25}" height="{gh - .25}" rx="1.5" fill="none" stroke="#1e2638" stroke-width=".25"/></svg>')
    (OUT / "room.svg").write_text(frame("room-base", ROOM_VIEW))
    (OUT / "m-room.svg").write_text(frame("room-base-m"))
    return kind, len(commits)


# ================================================================ about, stats, buttons
def streaks(days):
    counts = [d["count"] for d in days]
    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    tail = counts[:-1] if counts[-1] == 0 else counts  # today may not have happened yet
    cur = 0
    for n in reversed(tail):
        if not n:
            break
        cur += 1
    return sum(counts), sum(1 for n in counts if n), max(counts), longest, cur


def about():
    w, h = W, 172
    user = fetch(f"https://api.github.com/users/{USER}", "user.json") or {}
    body = [t(22, 78, "Krishiv Seth", 25, TEXT, "bold", family=SANS),
            t(22, 104, "Software & security engineer, AI builder.", 12.5, BODY),
            t(22, 124, "CS @ NYU Courant '27, Data Science minor. Security software engineering at Clear Street.", 12.5, BODY),
            t(22, 150, f"New York · OSIRIS Lab · 5x hackathon winner · {user.get('public_repos', 30)} repositories", 10.5, MUTED)]
    av = base64.b64encode((HERE / "avatar.png").read_bytes()).decode()
    body.append(f'<rect x="{w - 122}" y="38" width="96" height="96" fill="#fff"/><rect x="{w - 120}" y="40" width="92" height="92" fill="{BG}"/>'
                f'<image href="data:image/png;base64,{av}" x="{w - 118}" y="42" width="88" height="88" style="image-rendering:pixelated"/>')
    card("about", w, h, body, "ABOUT")

    sub = f"New York · OSIRIS Lab · 5x hackathon winner · {user.get('public_repos', 30)} repositories"
    body = [f'<rect x="16" y="46" width="68" height="68" fill="#fff"/><rect x="18" y="48" width="64" height="64" fill="{BG}"/>'
            f'<image href="data:image/png;base64,{av}" x="20" y="50" width="60" height="60" style="image-rendering:pixelated"/>',
            t(98, 70, "Krishiv Seth", 21, TEXT, "bold", family=SANS)]
    for i, ln in enumerate(textwrap.wrap("Software & security engineer, AI builder.", 30)):
        body.append(t(98, 90 + i * 15, ln, 11.5, BODY))
    y = 138
    for ln in textwrap.wrap("CS @ NYU Courant '27, Data Science minor. Security software engineering at Clear Street.", 41):
        body.append(t(16, y, ln, 11.5, BODY)); y += 16
    y += 6
    for ln in textwrap.wrap(sub, 45):
        body.append(t(16, y, ln, 10.5, MUTED)); y += 15
    card("m-about", PW, y, body, "ABOUT", lx=16)


def stats(days):
    w, h = W, 76
    total, active, best, longest, cur = streaks(days)
    items = [(f"{total:,}", "CONTRIBUTIONS"), ("5", "HACKATHON WINS"), ("6", "INTERNSHIPS"), (f"{longest}D", "BEST STREAK")]
    body = []
    for i, (v, k) in enumerate(items):
        x = 24 + i * (w - 48) / 4
        body.append(pix(x, 16, v, 3, TEXT)); body.append(pix(x, 46, k, 2, MUTED))
    card("stats", w, h, body)
    body = []
    for i, (v, k) in enumerate(items):
        x, y = 20 + (i % 2) * 146, 18 + (i // 2) * 58
        body.append(pix(x, y, v, 3, TEXT)); body.append(pix(x, y + 30, k, 1.5, MUTED))
    card("m-stats", PW, 132, body)


def button(name, label, key, color):
    w = int(cw(key, 11) + cw(label, 12) + 46)
    (OUT / f"btn-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="38" viewBox="0 0 {w} 38" role="img" aria-label="{E(label)}">'
        f'<rect x="0.5" y="0.5" width="{w-1}" height="37" rx="4" fill="{BG}" stroke="{LINE2}"/><rect x="13" y="16" width="6" height="6" fill="{color}"/>'
        + t(28, 23, key, 11, DIM) + t(28 + cw(key, 11) + 8, 23, label, 12, color, "bold") + "</svg>")


def button_m(name, key, color):
    w = int(cw(key, 12) + 40)
    (OUT / f"m-btn-{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="38" viewBox="0 0 {w} 38" role="img" aria-label="{E(key)}">'
        f'<rect x="0.5" y="0.5" width="{w-1}" height="37" rx="4" fill="{BG}" stroke="{LINE2}"/><rect x="13" y="16" width="6" height="6" fill="{color}"/>'
        + t(28, 23, key, 12, color, "bold") + "</svg>")


# ================================================================ projects
def identicon(x, y, size, seed, hue=("#12305a", "#3b82f6", "#60a5fa")):
    """A symmetric 7x7 pixel emblem, fixed per project name."""
    bits = hashlib.sha256(seed.encode()).digest()
    u = size / 9
    out = [f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="4" fill="{hue[0]}"/>']
    for r in range(7):
        for c in range(4):
            b = bits[r * 4 + c]
            if b % 5 < 3:
                for cc in {c, 6 - c}:
                    out.append(f'<rect x="{x + (cc + 1)*u:.2f}" y="{y + (r + 1)*u:.2f}" width="{u + 0.3:.2f}" height="{u + 0.3:.2f}" fill="{hue[1] if b % 2 else hue[2]}"/>')
    return f'<g shape-rendering="crispEdges">{"".join(out)}</g>'


PROJECTS = [
    ("rewind", "Rewind", "Time-travel debugger for coding-agent sessions. Every step is checkpointed as a Git commit with the exact messages the model saw, so you can scrub back, fork with a different model or prompt, and diff the branches.", "live demo", "TypeScript"),
    ("orchard", "Orchard", "Distributed inference and federated fine-tuning across 10+ Apple Silicon devices. Wrote the cluster manager, peer discovery and shard transport.", "top 10% of YC applicants", "Python"),
    ("eventlake", "Eventlake", "Append-only point-in-time store over 7 market and macro feeds. Every row records when it could first have been known.", "Kalshi, Polymarket, FRED", "Python"),
    ("ouroboros", "Ouroboros", "Runtime detection for MCP tool calls. Catches tool poisoning, cross-server shadowing and rug-pulls before they run.", "MCP security", "Python"),
    ("rent", "What The Rent?!", "Chrome extensions for StreetEasy and Zillow that surface the hidden costs of a rental in NYC and SF.", "2x grand prize", "TypeScript"),
    ("trevor", "Trevor AI", "Call a phone number: a voice agent fans out sub-agents for portfolio analysis, research and trades while you talk.", "multi-agent", "TypeScript"),
    ("plop", "Plop", "Turns any room into 2D and 3D interior designs with Qwen-VL and real, swappable products. Built in three hours.", "YC Startup School grand prize", "Qwen-VL"),
    ("yieldly", "Yieldly", "Farms upload what they have; farm-to-table restaurants get AI-priced menus from the produce available nearby.", "Antler grand prize", "Full-stack"),
    ("nutrimap", "NutriMap", "An agent over scraped NYC menus that picks breakfast, lunch and dinner near you from your macros.", "HackNYU people's choice", "AI agents"),
]


def project(slug, name, desc, note, lang, wide=False, side=None):
    w, h = (W if wide else HALF), 124
    body = [identicon(14, 14, 68, name), t(96, 30, name, 13, TEXT, "bold")]
    lines = textwrap.wrap(desc, 108 if wide else 46)
    if len(lines) > 3:
        lines = lines[:3]; lines[-1] = lines[-1][:-1].rstrip() + "…"
    for i, ln in enumerate(lines):
        body.append(t(96, 50 + i * 15, ln, 10.5, "#9aa4b2"))
    body.append(pix(96, h - 23, "+", 1.5, GREEN)); body.append(t(110, h - 14, note, 10.5, GREEN, "bold"))
    lw = cw(lang, 10.5)
    body.append(f'<rect x="{w - 30 - lw:.0f}" y="{h - 23}" width="9" height="9" fill="{LANG_COLORS.get(lang, "#8b949e")}"/>')
    body.append(t(w - 16, h - 14, lang, 10.5, MUTED, anchor="end"))
    card(slug, w, h, body, side=side)


# Phone tiles are half the README column, so they carry a short tagline and note instead.
PHONE = {
    "orchard": ("Distributed inference on Apple Silicon", "top 10% at YC"),
    "eventlake": ("Point-in-time store for market and macro data", "7 data feeds"),
    "ouroboros": ("Runtime detection for MCP tool calls", "MCP security"),
    "rent": ("Hidden rental costs in NYC and SF", "2x grand prize"),
    "trevor": ("Phone-callable multi-agent trading assistant", "multi-agent"),
    "plop": ("Rooms into 2D and 3D interior designs", "YC grand prize"),
    "yieldly": ("Farm-to-table supply platform", "Antler grand prize"),
    "nutrimap": ("Meal-picking agent over NYC menus", "people's choice"),
}


def project_m(slug, name, desc, note, lang, wide=False, side=None):
    sq = lambda w, y: f'<rect x="{w - 23}" y="{y}" width="9" height="9" fill="{LANG_COLORS.get(lang, "#8b949e")}"/>'
    if wide:
        w = PW
        body = [identicon(14, 14, 44, name), t(70, 32, name, 14, TEXT, "bold"), t(70, 50, note, 10.5, GREEN, "bold"),
                sq(w, 21) , t(w - 28, 30, lang, 10, MUTED, anchor="end")]
        lines = textwrap.wrap(desc, 43)
        for i, ln in enumerate(lines):
            body.append(t(16, 82 + i * 15, ln, 11, "#9aa4b2"))
        card("m-" + slug, w, 82 + len(lines) * 15 + 4, body)
        return
    w, h = PHALF, 142
    tag, short = PHONE[slug]
    body = [identicon(12, 12, 30, name), sq(w, 12), t(12, 62, name, 12.5, TEXT, "bold")]
    for i, ln in enumerate(textwrap.wrap(tag, 20)[:3]):
        body.append(t(12, 80 + i * 14, ln, 11, "#9aa4b2"))
    body.append(pix(12, h - 21, "+", 1.5, GREEN)); body.append(t(25, h - 12, short, 10, GREEN, "bold"))
    card("m-" + slug, w, h, body, side=side)


# ================================================================ experience
ROLES = [
    ("Jun-Aug 2026", "Clear Street", "Security Software Engineering Intern", "Go log pipeline on Kinesis (3 TB/day, 80% lower latency); Neo4j asset service at 50K lookups/sec; AI code review harness with 45% fewer false positives than Claude Code."),
    ("Jan-May 2026", "Forkast (Antler '25)", "Forward Deployed Engineering Intern", "Competitor pricing app over containerized Claude Code agents (40+ sources, 96% field accuracy); XGBoost demand forecasts at 14.2% MAPE."),
    ("Jun-Dec 2025", "Exar North Group", "Software Engineering Intern", "Equity and credit research platform delivering 300+ company write-ups a week; agentic screening that shortlists 25 of 3,000+ companies."),
    ("Aug-Sep 2025", "GoTrust", "AI Engineering Intern", "GraphRAG NL-to-SQL on Llama 3.2 3B across a 200+ table schema: 92% accuracy at 80% lower inference cost."),
    ("Jan-May 2025", "Kanlet Inc.", "Software Engineering Intern", "Full-stack competitor tracking in the CRM: FastAPI over 15 sources, React lead view, 300+ qualified leads."),
    ("Jun-Aug 2024", "Ambee", "Data Science & Engineering Intern", "Time-series illness risk models on AWS from 20 years of GIS data: 0.91 F1, 0.94 R²."),
]


def experience():
    w, rows, y = W, [], 72
    for when, co, role, hl in ROLES:
        lines = textwrap.wrap(hl, 96)[:2]
        rows.append((y, when, co, role, lines))
        y += 30 + len(lines) * 16 + 10
    h = y
    body = [f'<line x1="130" y1="58" x2="130" y2="{h-20}" stroke="{LINE2}" stroke-width="2" stroke-dasharray="2 4"/>']
    for y, when, co, role, lines in rows:
        body.append(t(114, y, when, 10.5, MUTED, anchor="end"))
        body.append(f'<rect x="126" y="{y-9}" width="8" height="8" fill="{GREEN}" shape-rendering="crispEdges"/>')
        body.append(t(150, y, co, 13, TEXT, "bold"))
        body.append(t(150 + cw(co, 13) + 12, y, role, 11, SBLUE))
        for j, ln in enumerate(lines):
            body.append(t(150, y + 19 + j * 16, ln, 11, "#9aa4b2"))
    card("experience", w, h, body, "EXPERIENCE", right="6 internships · 2024 - 2026")

    rows, y = [], 66
    for when, co, role, hl in ROLES:
        lines = textwrap.wrap(hl, 41)
        rows.append((y, when, co, role, lines))
        y += 51 + len(lines) * 15 + 14
    h = y - 8
    body = [f'<line x1="19" y1="54" x2="19" y2="{h-16}" stroke="{LINE2}" stroke-width="2" stroke-dasharray="2 4"/>']
    for y, when, co, role, lines in rows:
        body.append(f'<rect x="15" y="{y-10}" width="8" height="8" fill="{GREEN}" shape-rendering="crispEdges"/>')
        body.append(t(34, y, co, 13.5, TEXT, "bold")); body.append(t(34, y + 17, role, 11, SBLUE)); body.append(t(34, y + 32, when, 10.5, MUTED))
        for j, ln in enumerate(lines):
            body.append(t(34, y + 51 + j * 15, ln, 11, "#9aa4b2"))
    card("m-experience", PW, h, body, "EXPERIENCE", right="2024 - 2026", lx=16)


# ================================================================ skills, research, hackathons, activity
def skills(name, w, cols, pad):
    groups = [("LANGUAGES", ["Python", "Go", "TypeScript", "SQL", "Java", "C++", "Rust", "Bash"]),
              ("BACKEND + INFRA", ["PostgreSQL", "Neo4j", "Kinesis", "Spark", "FastAPI", "AWS", "Kubernetes", "Docker", "Terraform"]),
              ("AI + ML", ["LLM agents", "MCP", "RAG", "LLM evals", "PyTorch", "Apple MLX", "LoRA", "XGBoost"]),
              ("SECURITY", ["AppSec", "DevSecOps", "MCP security", "detections"])]
    gap = 20
    colw, per, body, ends = (w - 2 * pad + gap) / cols, math.ceil(len(groups) / cols), [], []
    for ci in range(cols):
        x0, y = pad + ci * colw, 54
        for k, items in groups[ci * per:(ci + 1) * per]:
            body.append(pix(x0, y, k, 1.5, SBLUE)); y += 20
            x = x0
            for it in items:
                wd = int(cw(it, 10.5) + 16)
                if x + wd > x0 + colw - gap:
                    x = x0; y += 27
                ch, _ = chip(round(x), y, it); body.append(ch); x += wd + 6
            y += 40
        ends.append(y)
    card(name, w, max(ends) - 4, body, "SKILLS", lx=pad if cols == 1 else 20)


def research(name, w, cols, pad):
    items = [("OSIRIS Lab, NYU", "lead · 2025 - now", "Consensus dynamics in decentralized AI training: a Bittensor testnet subnet to study how Yuma Consensus weights honest and adversarial miners."),
             ("AI in Education VIP, NYU", "lead · 2026", "LoRA DeBERTa-v3 detector for AI-written text. Cut false positives on human prose from 60% to 24%."),
             ("Harvard Business School & NYU", "2024 - 2025", "GNNs and NLP models for group behavior research across 20M+ X profiles."),
             ("NYU Langone Health", "2024 - 2025", "Data infrastructure for neuroscience research.")]
    gap, stack = 24, cols == 1  # on one column the dates go under the title so long titles never collide
    colw = (w - 2 * pad + gap) / cols
    chars = int((colw - gap - 14) / 6.4)
    body, y = [], 68
    for r in range(0, len(items), cols):
        row = [(k, when, textwrap.wrap(v, chars)) for k, when, v in items[r:r + cols]]
        n = max(len(lines) for _, _, lines in row)
        top = 17 + (15 if stack else 0)
        for ci, (k, when, lines) in enumerate(row):
            x = pad + ci * colw
            body.append(f'<rect x="{x:g}" y="{y-11}" width="3" height="{top + len(lines)*15}" fill="{GREEN}" shape-rendering="crispEdges"/>')
            body.append(t(x + 14, y, k, 12, TEXT, "bold"))
            body.append(t(x + 14, y + 15, when, 10, MUTED) if stack else t(x + colw - gap, y, when, 10, MUTED, anchor="end"))
            for j, ln in enumerate(lines):
                body.append(t(x + 14, y + top + j * 15, ln, 10.5 if not stack else 11, "#9aa4b2"))
        y += top + 13 + n * 15 + 12
    card(name, w, y - 16, body, "RESEARCH", lx=pad if cols == 1 else 20)


def trophy(x, y, u=3):
    R = lambda a, b, c, d, f: f'<rect x="{x + a*u}" y="{y + b*u}" width="{c*u}" height="{d*u}" fill="{f}"/>'
    return ('<g shape-rendering="crispEdges">' + R(1, 0, 6, 4, "#fbbf24") + R(0, 1, 1, 2, "#fbbf24") + R(7, 1, 1, 2, "#fbbf24") + R(2, 1, 1, 2, "#fef3c7")
            + R(3.5, 4, 1, 2, "#d97706") + R(2, 6, 4, 1.5, "#d97706") + "</g>")


def awards():
    w, h = W, 150
    wins = [("GRAND PRIZE", "YC Startup School", "Plop"), ("GRAND PRIZE", "Antler", "Yieldly"), ("GRAND PRIZE", "Microsoft x Musa", "What The Rent?!"),
            ("GRAND PRIZE", "Khosla x ForgeHacks", "What The Rent?!"), ("PEOPLE'S CHOICE", "Google x HackNYU", "NutriMap")]
    body, colw = [], (w - 40 + 10) / 5
    for i, (k, v, p) in enumerate(wins):
        x = 20 + i * colw
        body.append(f'<rect x="{x:.0f}" y="52" width="{colw-10:.0f}" height="80" rx="4" fill="{INSET}" stroke="{LINE2}"/>')
        body.append(trophy(x + colw - 46, 62)); body.append(pix(x + 12, 64, k, 1.5 if len(k) < 12 else 1.1, "#fbbf24"))
        body.append(t(x + 12, 100, v, 11.5, TEXT, "bold")); body.append(t(x + 12, 118, p, 10.5, MUTED))
    card("awards", w, h, body, "HACKATHONS", right="5 wins")

    body = []
    for i, (k, v, p) in enumerate(wins):
        y = 50 + i * 50
        body.append(f'<rect x="16" y="{y}" width="{PW - 32}" height="42" rx="4" fill="{INSET}" stroke="{LINE2}"/>')
        body.append(trophy(26, y + 10)); body.append(t(62, y + 18, v, 12, TEXT, "bold")); body.append(t(62, y + 33, p, 10.5, MUTED))
        body.append(pix(PW - 26 - pw(k, 1.1), y + 25, k, 1.1, "#fbbf24"))
    card("m-awards", PW, 50 + 5 * 50 + 8, body, "HACKATHONS", right="5 wins", lx=16)


def activity(days):
    w, h = W, 196
    cell, step, x0, y0 = 9, 11, 22, 66
    lead = (datetime.date.fromisoformat(days[0]["date"]).weekday() + 1) % 7  # GitHub weeks start on Sunday
    lv = ["#151d2e", "#14532d", "#166534", "#16a34a", "#4ade80"]
    body, last_month = [f'<g shape-rendering="crispEdges">'], None
    for i, d in enumerate(days):
        c, r = divmod(i + lead, 7)
        date = datetime.date.fromisoformat(d["date"])
        if r == 0 and date.month != last_month:
            if last_month is not None and c < 50:
                body.append(pix(x0 + c * step, y0 - 14, date.strftime("%b"), 1, DIM))
            last_month = date.month
        body.append(f'<rect x="{x0 + c*step}" y="{y0 + r*step}" width="{cell}" height="{cell}" fill="{lv[min(int(d["level"]), 4)]}"/>')
    body.append("</g>")
    total, active, best, longest, cur = streaks(days)
    x = x0 + 53 * step + 22
    for i, (k, v) in enumerate([("THIS YEAR", f"{total:,}"), ("BEST STREAK", f"{longest} days"), ("ACTIVE DAYS", f"{active}"), ("BEST DAY", f"{best}")]):
        cx, cy = x + (i % 2) * 112, 62 + (i // 2) * 56
        body.append(pix(cx, cy, k, 1.5, MUTED)); body.append(t(cx, cy + 32, v, 17, TEXT, "bold", family=SANS))
    body.append(t(x0, h - 14, f"real contribution data · updated {datetime.date.fromisoformat(days[-1]['date']).strftime('%b %-d, %Y').lower()}", 10, DIM))
    card("activity", w, h, body, "ACTIVITY", right="last 52 weeks")

    weeks = 26  # a phone fits half a year of columns at a readable size
    first = (len(days) - 1 + lead) // 7 - weeks + 1
    px0 = (PW - (weeks * step - 2)) // 2
    body, last_month = [f'<g shape-rendering="crispEdges">'], None
    for i, d in enumerate(days):
        c, r = divmod(i + lead, 7)
        c -= first
        date = datetime.date.fromisoformat(d["date"])
        if r == 0 and date.month != last_month:
            if last_month is not None and 0 <= c < weeks - 2:
                body.append(pix(px0 + c * step, y0 - 14, date.strftime("%b"), 1, DIM))
            last_month = date.month
        if c >= 0:
            body.append(f'<rect x="{px0 + c*step}" y="{y0 + r*step}" width="{cell}" height="{cell}" fill="{lv[min(int(d["level"]), 4)]}"/>')
    body.append("</g>")
    sy = y0 + 7 * step + 20
    for i, (k, v) in enumerate([("THIS YEAR", f"{total:,}"), ("BEST STREAK", f"{longest} days"), ("ACTIVE DAYS", f"{active}"), ("BEST DAY", f"{best}")]):
        cx, cy = px0 + (i % 2) * 146, sy + (i // 2) * 54
        body.append(pix(cx, cy, k, 1.5, MUTED)); body.append(t(cx, cy + 32, v, 17, TEXT, "bold", family=SANS))
    ph = sy + 2 * 54 + 22
    body.append(t(px0, ph - 13, f"real data · updated {datetime.date.fromisoformat(days[-1]['date']).strftime('%b %-d, %Y').lower()}", 10, DIM))
    card("m-activity", PW, ph, body, "ACTIVITY", right="last 26 weeks", lx=16)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.svg"):
        f.unlink()
    days = contributions()
    print("room:", night_room())
    about(); stats(days)
    heading("projects", "PROJECTS"); heading("projects", "PROJECTS", PW, "m-")
    for i, p in enumerate(PROJECTS):
        side = None if i == 0 else "lr"[(i - 1) % 2]
        project(*p, wide=(i == 0), side=side); project_m(*p, wide=(i == 0), side=side)
    experience(); awards(); activity(days)
    skills("skills", W, 2, 22); skills("m-skills", PW, 1, 16)
    research("research", W, 2, 22); research("m-research", PW, 1, 16)
    button("web", "krishivseth.com", "web", GREEN)
    button("linkedin", "in/krishiv-seth", "linkedin", SBLUE)
    button("email", "ks7118@nyu.edu", "email", TEXT)
    button_m("web", "website", GREEN); button_m("linkedin", "linkedin", SBLUE); button_m("email", "email", TEXT)
    print("generated", len(list(OUT.glob("*.svg"))), "->", OUT)
