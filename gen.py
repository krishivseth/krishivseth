"""Pixel-studio styled SVG panels for the GitHub profile README.

A pixel-art room for the header, then flat navy cards with pixel-font labels.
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


def languages():
    repos = fetch(f"https://api.github.com/users/{USER}/repos?per_page=100", "repos-all.json") or []
    n = {}
    for r in repos:
        if not r["fork"] and r["language"]:
            n[r["language"]] = n.get(r["language"], 0) + 1
    return sorted(n.items(), key=lambda kv: -kv[1])[:6]


def weather():
    """Today's weather in New York from open-meteo: 'snow', 'rain', 'cloud' or 'clear', plus day/night."""
    d = fetch("https://api.open-meteo.com/v1/forecast?latitude=40.71&longitude=-74.01&current=weather_code,is_day", "weather.json")
    cur = (d or {}).get("current", {})
    code = cur.get("weather_code", 0)
    kind = "snow" if code in (71, 73, 75, 77, 85, 86) else "rain" if (51 <= code <= 67 or 80 <= code <= 82 or code >= 95) else "cloud" if code in (2, 3, 45, 48) else "clear"
    return kind, bool(cur.get("is_day", 0))


LANG_COLORS = {"Qwen-VL": "#a78bfa", "Full-stack": "#f472b6", "AI agents": "#4ade80", "Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Go": "#00ADD8", "HTML": "#e34c26", "Jupyter Notebook": "#DA5B0B", "Processing": "#0096D8", "Java": "#b07219", "Rust": "#dea584", "C++": "#f34b7d"}


ROOM_CROP = (58, 100)  # phone view of the room: first column and width, in room pixels (the desk)


def pixel_room():
    U = 4  # one "pixel"
    gw, gh = 215, 105
    w, h = gw * U, gh * U
    o = []
    R = lambda x, y, ww, hh, fill, extra="": o.append(f'<rect x="{x*U:g}" y="{y*U:g}" width="{ww*U:g}" height="{hh*U:g}" fill="{fill}"{(" " + extra) if extra else ""}/>')
    rnd = random.Random(11)
    kind, day = weather()
    commits, langs = recent_commits(), languages()

    # wall and floor
    R(0, 0, gw, 82, "#1b1a2e")
    for x in range(0, gw, 8):
        R(x, 0, 1, 82, "#161528")
    R(0, 80, gw, 2, "#262544")
    R(0, 82, gw, 23, "#2a1d14")
    for i, y in enumerate(range(82, 105, 5)):
        R(0, y, gw, 0.5, "#1c130d")
        for x in range((i % 2) * 14, gw, 28):
            R(x, y, 0.5, 5, "#1c130d")
    R(66, 87, 88, 12, "#2a2350"); R(66, 89, 88, 1, "#3d3470"); R(66, 96, 88, 1, "#3d3470")  # rug

    # window: today's New York sky
    R(8, 10, 52, 44, "#2a2d45"); R(10, 12, 48, 40, "#07101d" if not day else "#3b6ea5")
    o.append(f'<clipPath id="glass"><rect x="{10*U}" y="{12*U}" width="{48*U}" height="{40*U}"/></clipPath><g clip-path="url(#glass)">')
    if not day:
        for _ in range(16):
            sx, sy = rnd.randint(11, 56), rnd.randint(13, 30)
            R(sx, sy, 0.5, 0.5, "#dbeafe", f'class="tw" style="animation-delay:{rnd.uniform(0, 4):.1f}s"')
        R(47, 16, 5, 5, "#f5ecc8"); R(49, 16, 3, 3, "#07101d")  # crescent moon
    else:
        R(46, 15, 6, 6, "#fde68a")
    bx = 10
    while bx < 58:  # skyline with lit windows
        bw, bh = rnd.choice([4, 5, 6, 7]), rnd.randint(8, 24)
        R(bx, 52 - bh, bw, bh, "#0f1a2e" if not day else "#22344f")
        for wy in range(52 - bh + 2, 51, 3):
            for wx in range(bx + 1, bx + bw - 1, 2):
                if rnd.random() < 0.45:
                    R(wx, wy, 1, 1, "#fbbf24", f'class="tw" style="animation-delay:{rnd.uniform(0, 5):.1f}s"' if rnd.random() < 0.3 else 'opacity="0.85"')
        bx += bw + rnd.choice([0, 1])
    if kind in ("cloud", "rain", "snow"):
        for cx, cy, cl in [(14, 15, 14), (30, 19, 18), (4, 23, 12)]:
            o.append(f'<g class="drift" style="animation-delay:-{cx}s">'); R(cx, cy, cl, 2, "#55606e"); R(cx + 2, cy - 2, cl - 6, 2, "#55606e"); o.append("</g>")
    if kind in ("rain", "snow"):
        for _ in range(26):
            px, d = rnd.randint(10, 57), rnd.uniform(0, 3)
            if kind == "rain":
                R(px, 8, 0.5, 2, "#7dd3fc", f'class="fall" style="animation-delay:-{d:.2f}s;animation-duration:{rnd.uniform(0.7, 1.1):.2f}s"')
            else:
                R(px, 8, 1, 1, "#f8fafc", f'class="fall" style="animation-delay:-{d:.2f}s;animation-duration:{rnd.uniform(3, 5):.2f}s"')
    o.append("</g>")
    R(33, 12, 2, 40, "#2a2d45"); R(10, 31, 48, 2, "#2a2d45"); R(6, 54, 56, 2, "#3a3d5c")

    # name board in a pixel font
    name = "KRISHIV SETH"
    R(66, 7, 83, 15, "#1a130c"); R(67, 8, 81, 13, "#e8dcc0")
    for i, ch in enumerate(name):
        for ry, row in enumerate(FONT[ch]):
            for cx, bit in enumerate(row):
                if bit == "1":
                    R(72 + i * 6 + cx, 11 + ry, 1, 1, "#1a130c")

    # clock with a ticking second hand
    ccx, ccy = 172 * U, 15 * U
    o.append(f'<circle cx="{ccx}" cy="{ccy}" r="{6.5*U}" fill="#1a130c"/><circle cx="{ccx}" cy="{ccy}" r="{5.5*U}" fill="#e8dcc0"/>'
             f'<line x1="{ccx}" y1="{ccy}" x2="{ccx}" y2="{ccy - 3.5*U}" stroke="#1a130c" stroke-width="{U}"/><line x1="{ccx}" y1="{ccy}" x2="{ccx + 3*U}" y2="{ccy + 1.5*U}" stroke="#1a130c" stroke-width="{U}"/>'
             f'<line class="tick" style="transform-origin:{ccx}px {ccy}px" x1="{ccx}" y1="{ccy}" x2="{ccx}" y2="{ccy - 4.5*U}" stroke="#ef4444" stroke-width="{U/2}"/>')

    # monitor scrolling the real git log
    R(78, 26, 56, 32, "#20262b"); R(80, 28, 52, 28, "#06120c"); R(103, 58, 6, 4, "#20262b"); R(96, 61, 20, 1, "#2c343a")
    lines = ["$ git log --oneline"] + commits
    lh, n = 14, len(lines)
    o.append(f'<clipPath id="scr"><rect x="{80*U + 4}" y="{28*U + 4}" width="{52*U - 8}" height="{28*U - 8}"/></clipPath><g clip-path="url(#scr)"><g class="scroll">')
    for rep_ in range(2):
        for i, ln in enumerate(lines):
            y = 28 * U + 16 + (rep_ * n + i) * lh
            o.append(t(80 * U + 8, y, ln[:33], 9.5, "#fbbf24" if i == 0 else SGREEN))
    o.append("</g></g>")
    R(80, 28, 52, 28, "url(#glare)")

    # lamp with a breathing glow
    o.append(f'<polygon class="glow" points="{66*U},{44*U} {76*U},{44*U} {88*U},{62*U} {58*U},{62*U}" fill="#f4c542" opacity="0.12"/>')
    R(66, 38, 10, 6, "#f4c542"); R(68, 36, 6, 2, "#f4c542"); R(70.5, 44, 1, 16, "#3a3a3a"); R(68, 60, 6, 2, "#3a3a3a")
    # desk, keyboard, mug with steam, chair
    R(62, 62, 92, 3, "#7a4a2a"); R(62, 65, 92, 1, "#5a351d"); R(64, 66, 3, 16, "#5a351d"); R(149, 66, 3, 16, "#5a351d"); R(132, 66, 17, 11, "#6a3f23"); R(138, 70, 5, 1, "#c79a6a")
    R(94, 60, 22, 2, "#2c343a"); R(95, 60.5, 20, 0.5, "#4b5563")
    R(140, 57, 5, 5, "#e5e7eb"); R(145, 58, 1.5, 3, "#e5e7eb")
    for i in range(3):
        R(141 + i, 53 - i, 1, 1, "#9ca3af", f'class="steam" style="animation-delay:{i*0.7:.1f}s"')
    R(110, 70, 16, 3, "#1f2937"); R(124, 53, 3, 17, "#1f2937"); R(117, 73, 2, 6, "#111827"); R(111, 79, 14, 2, "#111827")

    # shelf of books, one per language, taller for more repos
    R(156, 44, 42, 2, "#7a4a2a"); R(158, 46, 2, 3, "#5a351d"); R(194, 46, 2, 3, "#5a351d")
    top = max(c for _, c in langs) if langs else 1
    for i, (lang, c) in enumerate(langs):
        bh = 8 + round(8 * c / top)
        R(158 + i * 5, 44 - bh, 4, bh, LANG_COLORS.get(lang, "#8b949e")); R(158 + i * 5, 44 - bh + 2, 4, 1, "#ffffff", 'opacity="0.35"')
    R(189, 38, 8, 6, "#111827"); R(191, 36, 3, 2, "#111827"); o.append(f'<circle cx="{193*U}" cy="{41*U}" r="{2*U}" fill="#374151" stroke="#9ca3af" stroke-width="2"/>')  # camera
    # shelf of trophies, one per hackathon win
    R(156, 66, 42, 2, "#7a4a2a"); R(158, 68, 2, 3, "#5a351d"); R(194, 68, 2, 3, "#5a351d")
    for i in range(5):
        x = 158 + i * 8
        R(x, 57, 6, 4, "#fbbf24"); R(x - 1, 58, 1, 2, "#fbbf24"); R(x + 6, 58, 1, 2, "#fbbf24"); R(x + 2.5, 61, 1, 3, "#d97706"); R(x + 1, 64, 4, 2, "#d97706")
        R(x + 1, 58, 1, 2, "#fef3c7", f'class="tw" style="animation-delay:{i*0.9:.1f}s"')
    # guitar, plant, dumbbell
    R(205.5, 30, 2, 36, "#5a351d"); R(204.5, 27, 4, 4, "#1a130c"); R(201, 64, 11, 16, "#b45309"); R(202, 62, 9, 2, "#b45309"); R(203, 80, 7, 1, "#b45309")
    o.append(f'<circle cx="{206.5*U}" cy="{71*U}" r="{2*U}" fill="#1a130c"/>'); R(206.25, 31, 0.5, 44, "#e5e7eb", 'opacity="0.6"')
    R(22, 72, 10, 10, "#9a4a2a"); R(21, 71, 12, 2, "#b55a36"); R(26.5, 58, 1, 13, "#166534")
    for lx, ly, lw in [(22, 62, 5), (27, 60, 6), (23, 66, 4), (27, 65, 5), (25, 56, 4)]:
        R(lx, ly, lw, 2, GREEN)
    R(38, 92, 12, 1, "#6b7280"); R(37, 90, 2, 5, "#374151"); R(49, 90, 2, 5, "#374151")
    # a robot vacuum doing laps
    o.append('<g class="vac">'); R(0, 100, 14, 3, "#4b5563"); R(1, 99, 12, 1, "#6b7280"); R(6, 99, 2, 1, GREEN, 'class="tw"'); o.append("</g>")

    o.append(t(w - 12, h - 10, "krishivseth.com", 10, "#6b5a4a", anchor="end"))
    style = (".tw{animation:tw 3.6s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"
             f".scroll{{animation:scroll {n*1.6:.0f}s linear infinite}}@keyframes scroll{{to{{transform:translateY(-{n*lh}px)}}}}"
             ".glow{animation:glow 4s ease-in-out infinite}@keyframes glow{0%,100%{opacity:.09}50%{opacity:.17}}"
             ".tick{animation:tick 60s steps(60) infinite}@keyframes tick{to{transform:rotate(360deg)}}"
             ".steam{animation:steam 2.1s ease-out infinite}@keyframes steam{0%{opacity:0;transform:translateY(0)}30%{opacity:.8}100%{opacity:0;transform:translateY(-14px)}}"
             f".fall{{animation:fall 1s linear infinite}}@keyframes fall{{to{{transform:translateY({46*U}px)}}}}"
             f".drift{{animation:drift 40s linear infinite}}@keyframes drift{{from{{transform:translateX(-{20*U}px)}}to{{transform:translateX({50*U}px)}}}}"
             f".vac{{animation:vac 18s ease-in-out infinite alternate}}@keyframes vac{{from{{transform:translateX({56*U}px)}}to{{transform:translateX({178*U}px)}}}}"
             "@media (prefers-reduced-motion: reduce){*{animation:none!important}}")
    def frame(vx, vw):
        """The room seen through a window vw px wide starting at vx: the whole room, or a crop for phones."""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{h}" viewBox="{vx} 0 {vw} {h}" role="img" aria-label="A pixel-art room: Krishiv Seth\'s desk, with his latest commits on the monitor">'
                f'<style>{style}</style><defs><clipPath id="room"><rect x="{vx}" width="{vw}" height="{h}" rx="6"/></clipPath>'
                '<linearGradient id="glare" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.07"/><stop offset="0.5" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
                f'<g clip-path="url(#room)" shape-rendering="crispEdges">{"".join(o)}</g>'
                f'<rect x="{vx + 0.5}" y="0.5" width="{vw-1}" height="{h-1}" rx="6" fill="none" stroke="#1e2638"/></svg>')
    (OUT / "room.svg").write_text(frame(0, w))
    (OUT / "m-room.svg").write_text(frame(ROOM_CROP[0] * U, ROOM_CROP[1] * U))
    return kind, day, langs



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
    print("room:", pixel_room())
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
