"""Evening pixel-art room for the profile header, drawn once into room-base.png (792x198, two pixels per unit of a 396x99 grid).
Needs numpy. gen.py embeds the PNG and draws the moving parts on top, so this only reruns when the room itself changes.
Two layouts: the wide room (room-base.png) and a taller, narrower one for phones (room-base-m.png) with the same
furniture restacked: window and shelves on top, posters under them, then the desk between the gym corner and the guitar.
Run: python3 room_base.py          (wide)
     python3 room_base.py phone    (phone)"""
import json, math, pathlib, random, struct, sys, zlib
import numpy as np

PHONE = len(sys.argv) > 1 and sys.argv[1] == "phone"
# where each group of furniture sits, as an offset from its place in the wide room
LAYOUT = ({"win": (-122, 0), "shelf": (-239, 0), "frames": (-186, 54), "desk": (-163, 54), "gym": (-135, 54), "guitar": (-247, 54)} if PHONE
          else {k: (0, 0) for k in ("win", "shelf", "frames", "desk", "gym", "guitar")})
S, GW, GH = (2, 150, 153) if PHONE else (2, 396, 99)
SHIFT = (0, 0)
FW, FH = GW * S, GH * S
rnd = random.Random(6)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
img = np.zeros((FH, FW, 3))
ROOM = None   # (src_x, src_y, dst_x, dst_y, k, clip)
def R(x, y, w, h, c, a=1.0):
    cx0, cy0, cx1, cy1 = 0, 0, FW, FH
    if ROOM:
        sx, sy, dx, dy, k, clip = ROOM
        x, y, w, h = dx + (x - sx) * k, dy + (y - sy) * k, max(w * k, P), max(h * k, P)
    x, y = x + SHIFT[0], y + SHIFT[1]
    x0, y0, x1, y1 = max(cx0, round(x * S)), max(cy0, round(y * S)), min(cx1, round((x + w) * S)), min(cy1, round((y + h) * S))
    if x1 > x0 and y1 > y0: img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + (hx(c) if isinstance(c, str) else c) * a
P = 1 / S
def ell(cx, cy, rx, ry, c, a=1.0, ring=0, top_only=False):
    y = cy - ry
    while y <= cy + ry:
        if not (top_only and y >= cy):
            x = cx - rx
            while x <= cx + rx:
                d = ((x + P / 2 - cx) / rx) ** 2 + ((y + P / 2 - cy) / ry) ** 2
                if d <= 1 and (not ring or d >= ((rx - ring) / rx) ** 2): R(x, y, P, P, c, a)
                x += P
        y += P
def line(x0, y0, x1, y1, c, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * S) or 1
    for i in range(n + 1): R(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, w, w, c)
def cut_arch(saved, x, w, h, base):                 # punch an arched opening back to what was behind
    for fy in range(round((base - h) * S), round(base * S)):
        for fx in range(round(x * S), round((x + w) * S)):
            ux, uy = fx / S + P / 2 - (x + w / 2), fy / S + P / 2 - (base - h + w / 2)
            if uy >= 0 or ux * ux + uy * uy <= (w / 2) ** 2: img[fy, fx] = saved[fy, fx]
def sprite(x, y, rows, col, k=1):
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in col and col[ch] is not None: R(x + rx * k, y + ry * k, k, k, col[ch])


G, FL = 84, GH - 22
TINT, LAMP = (0.24, 0.27, 0.43), 0.85
PCX, PCY, PR = 52, 90, 40        # LinkedIn's photo circle on this grid, measured from a screenshot
WALL, WALL2 = "#ece7da", "#e3ddcd"
G1, G2, G3 = "#2f7a3e", "#3f9b4f", "#62c070"

# ---- room: wall, baseboard, floor
R(0, 0, GW, FL, WALL)
for i in range(FL * S): R(0, i / S, GW, P, "#8a7a5a", 0.10 * (1 - i / (FL * S)) ** 2)
for x in range(2, GW, 12): R(x, 0, .5, FL - 4, WALL2)
R(0, FL - 4, GW, 3.5, "#fdfcf8"); R(0, FL - 4.5, GW, .5, "#cfc8b4"); R(0, FL - .5, GW, .5, "#cfc8b4")
R(0, FL, GW, GH - FL, "#ad7a4b")
y = FL; i = 0
while y < GH:
    R(0, y, GW, .5, "#946537")
    for x in range((i % 2) * 22, GW, 44): R(x, y, .5, 4.5, "#946537")
    for _ in range(30): R(rnd.uniform(0, GW), y + rnd.uniform(1, 4), rnd.uniform(2, 6), .5, "#ba8857", 0.6)
    y += 4.5; i += 1
SHIFT = LAYOUT["desk"]
R(206, 87, 100, 9, "#2c5f48"); R(206, 88.5, 100, .5, "#e9dfc0"); R(206, 94, 100, .5, "#e9dfc0"); R(206, 87, 100, .5, "#3a7a5c")
SHIFT = LAYOUT["win"]

# ---- window, bike, plants
wx, wy, ww, wh = 134, 9, 54, 40
R(wx - 3.5, wy - 3.5, ww + 7, wh + 7, "#c9c1ab"); R(wx - 3, wy - 3, ww + 6, wh + 6, "#fbf7ee")
SKY = ["#0a0f26", "#0c1230", "#0f163a", "#131a44", "#181e4e", "#1f2258", "#292661", "#352a69", "#44306f", "#573672", "#6d3d74", "#874674", "#a55270", "#c5626a", "#e27a62"]
LIT = []
for i in range(wh * S): R(wx, wy + i / S, ww, P, SKY[min(len(SKY) - 1, i * len(SKY) // (wh * S))])
ell(wx + 12, wy + 8, 3.5, 3.5, "#f5ecc8"); ell(wx + 13.5, wy + 7, 3, 3, "#0d1332")
for cx, cy, ln in []:
    for dx, r in [(0, 2), (ln * .3, 3), (ln * .65, 2.6), (ln, 1.8)]: ell(cx + dx, cy, r * 1.5, r, "#ffffff", 0.95)
def wt(x, w, h, c, lit=None, p=0.45):
    x1 = min(x + w, wx + ww); R(x, wy + wh - h, x1 - x, h, c); R(x1 - .5, wy + wh - h, .5, h, "#000000", 0.12)
    if lit:
        yy_ = wy + wh - h + 1.5
        while yy_ < wy + wh - 1:
            xx_ = x + 1
            while xx_ < x1 - 1:
                if rnd.random() < p: R(xx_, yy_, .5, 1, lit); LIT.append((xx_, yy_, c))
                xx_ += 1.5
            yy_ += 2.5
x = wx
while x < wx + ww:
    w = rnd.randint(6, 10); wt(x, w, rnd.randint(7, 15), "#3b2f63"); x += w
ex = wx + 35
wt(ex, 10, 20, "#231d47", "#ffd98a"); R(ex + 1.5, wy + wh - 24, 7, 4, "#231d47"); R(ex + 3, wy + wh - 27, 4, 3, "#231d47"); R(ex + 4.75, wy + wh - 35, .5, 8, "#231d47")
x = wx
while x < wx + ww:
    w = rnd.randint(5, 8); wt(x, w, rnd.randint(4, 11), "#12142e", "#ffe9a8"); x += w + rnd.choice([0, 1])
glass = img.copy()
R(wx + ww / 2 - 1, wy, 2, wh, "#fbf7ee"); R(wx, wy + wh / 2 - 1, ww, 2, "#fbf7ee"); R(wx + ww / 2 + 1, wy, .5, wh, "#000000", 0.08)
R(wx - 6, wy + wh + 3, ww + 12, 2.5, "#fbf7ee"); R(wx - 6, wy + wh + 5.5, ww + 12, .5, "#c9c1ab")
for i in range(40): 
    xs = wx + 6 + i * .9; pass
# small plant on the window sill
R(140, 47, 8, 5, "#c8643c"); R(139.5, 46.5, 9, 1.5, "#dd7a4e")
for cx, cy, rx_, ry_, c in [(141, 44, 3, 1.8, G2), (146.5, 43, 3, 1.8, G1), (143.5, 40.5, 2.6, 2, G3)]: ell(cx, cy, rx_, ry_, c)
SHIFT = (0, 0)
base = img.copy()
ROOM = None
def unpaint(x, y, w, h):                             # put the background back (used to trim a shape)
    sx, sy, dx, dy, k, _ = ROOM
    dx, dy = dx + SHIFT[0], dy + SHIFT[1]
    x0, y0, x1, y1 = round((dx + (x - sx) * k) * S), round((dy + (y - sy) * k) * S), round((dx + (x - sx + w) * k) * S), round((dy + (y - sy + h) * k) * S)
    img[y0:y1, x0:x1] = base[y0:y1, x0:x1]
# ---- desk block: posters, trophies, desk, monitors, chair, camera, dumbbell
ROOM = (272, 8, 192, 8, 1, (0, 0, GW, GH)); SHIFT = LAYOUT["desk"]
WOOD, WOOD_D = "#9a6638", "#74491f"
# desk, three small computers under it
DT = 60
R(298, DT, 76, 3, WOOD); R(298, DT + 3, 76, .5, WOOD_D); R(298, DT, 76, .5, "#b98552"); R(300, DT + 3.5, 3, G - DT - 3.5, WOOD_D); R(369, DT + 3.5, 3, G - DT - 3.5, WOOD_D)
R(350, DT + 3.5, 19, 11, "#86562c"); R(356, DT + 8, 7, 1.5, "#e0b98a")
for i in range(3):
    y = G - 4.5 - i * 4.5; R(306, y, 16, 4, "#dfe3e8"); R(306, y + 3.5, 16, .5, "#aab1bb"); R(306, y, 16, .5, "#f4f6f9"); R(319.5, y + 1.5, .5, .5, "#4ade80")
# lamp, chai
R(300, DT - 2, 8, 2, "#3b4048"); R(303.5, DT - 15, 1, 13, "#3b4048"); R(303.5, DT - 15.5, 6, 1, "#3b4048"); R(307, DT - 17, 9, 2, "#f4c542"); R(305.5, DT - 15, 12, 3, "#f4c542"); R(307, DT - 12, 9, .5, "#fff3c4")
R(311, DT - 5, 3.5, 5, "#c98a4b"); R(311, DT - 5, 3.5, .5, "#e9c08a"); R(310.5, DT - 5.5, 4.5, .5, "#f4f6f9", 0.8)
# monitors
R(318, 37, 34, 20, "#2b3038"); R(319.5, 38.5, 31, 17, "#0f1b22"); R(332.5, 57, 5, 2, "#2b3038"); R(328, 59, 14, 1, "#1d2128")
R(354, 42, 19, 15, "#2b3038"); R(355.5, 43.5, 16, 12, "#0f1b22"); R(362, 57, 3, 2, "#2b3038"); R(359, 59, 9, 1, "#1d2128")
R(326, DT - 1.5, 18, 1.5, "#d9dde3"); R(326.5, DT - 1.5, 17, .5, "#f4f6f9")
# chair, camera, dumbbell
NAVY = "#262b52"
R(326, 64, 18, 11, NAVY); ell(335, 64, 9, 3, NAVY, top_only=True); R(327.5, 65.5, 15, .5, "#3a4078"); R(324.5, 75, 21, 2.5, "#1c2040"); R(334, 77.5, 2, 4, "#1d2128"); R(328, 81.5, 14, 1, "#1d2128"); R(327.5, 82.5, 2, 1.5, "#1d2128"); R(340.5, 82.5, 2, 1.5, "#1d2128")

ROOM = None; SHIFT = LAYOUT["frames"]

# ---- five matching frames above the desk: Mumbai, Jaipur, NYU, security, SpaceGunner
GATE = [".#...#...#.", "###########", "###########", "####...####", "#.##...##.#", "#.#.....#.#", "#.#.....#.#", "###.....###"]
HAWA = [".....#.....", "....###....", "...#.#.#...", "..#######..", "..#.#.#.#..", ".#########.", ".#.#.#.#.#.", "###########", "#.#.#.#.#.#", "###########"]
TORCH = ["....#....", "...##....", "...###...", "..####...", "..#####..", ".######..", ".#######.", "..#####..", ".........", "#########", ".#######.", "..#####..", "...###...", "...###...", "...###..."]
SHIELD = ["#########", "#########", "###...###", "###.#.###", "##.....##", "##..#..##", "##.....##", ".#######.", ".#######.", "..#####..", "...###..."]
ALIEN = ["..#.....#..", "...#...#...", "..#######..", ".##.###.##.", "###########", "#.#######.#", "#.#.....#.#", "...##.##..."]
FX0, FY0, FWD, FGAP = 206, 8, 16, 5
for i, (art, bg, c, gnd) in enumerate([(GATE, "#ffd9a0", "#b9843f", "#8fc7d9"), (HAWA, "#bfe0ea", "#d9596a", "#9cc48a"), (TORCH, "#57068c", "#ffffff", None), (SHIELD, "#153a26", "#3fcf7a", None), (ALIEN, "#10162c", "#7dd3fc", None)]):
    fx = FX0 + i * (FWD + FGAP)
    R(fx, FY0, FWD, 22, "#4a3524"); R(fx, FY0, FWD, .5, "#6e4a30"); R(fx + 1.5, FY0 + 1.5, 13, 19, "#fbf7ee"); R(fx + 2.5, FY0 + 2.5, 11, 17, bg)
    w = len(art[0])
    if gnd:
        R(fx + 2.5, FY0 + 15.5, 11, 4, gnd); ell(fx + 10.5, FY0 + 6, 1.8, 1.8, "#fff3c4"); sprite(fx + 2.5, FY0 + 18.5 - len(art), art, {"#": c}, 1)
    else:
        sprite(fx + 2.5 + (11 - w) / 2, FY0 + 2.5 + (17 - len(art)) / 2, art, {"#": c, ".": None} if art is not SHIELD else {"#": c, ".": "#f4fff8"}, 1)

# ---- right bay: two matching shelves (trophies above, camera below), guitar as the bookend
ROOM = (302, 18, 327, 16, 1, (0, 0, GW, GH)); SHIFT = LAYOUT["shelf"]

# trophy shelf
R(302, 32, 56, 2, WOOD); R(302, 34, 56, .5, WOOD_D); R(305, 34.5, 1.5, 3, WOOD_D); R(353.5, 34.5, 1.5, 3, WOOD_D)
for i in range(5):
    x = 305 + i * 10.5
    ell(x + 4, 24, 4, 5.5, "#f2b417"); unpaint(x, 18.5, 8, 5.5); R(x, 23.5, 8, 1, "#f2b417")
    ell(x + 4, 25.5, 5.5, 2.5, "#f2b417", ring=1); R(x + 1, 22.5, 6, 3, "#f2b417")
    R(x + 3.25, 29, 1.5, 1.5, "#c4860a"); R(x + 1.5, 30.5, 5, 1.5, "#c4860a"); R(x + 1.5, 24, 1, 3, "#ffe9a0")
ROOM = None
R(327, 52, 56, 2, WOOD); R(327, 54, 56, .5, WOOD_D); R(330, 54.5, 1.5, 3, WOOD_D); R(378.5, 54.5, 1.5, 3, WOOD_D)
ROOM = (376, 61.5, 349, 52, 1, (0, 0, GW, GH))

R(376, 53.5, 12, 8, "#2b3038"); R(376.5, 53, 11, .5, "#2b3038"); R(380, 50.5, 5, 3, "#2b3038"); R(380.5, 50, 4, .5, "#2b3038"); R(377, 52, 2, 1.5, "#8a909a")
R(376, 54, 12, .5, "#59606c"); R(376, 54.5, 2, 7, "#1d2128"); R(386.5, 55, .5, .5, "#e2552f"); R(381.5, 51, 2, 1, "#15181d")
ell(382.5, 57.5, 3.4, 3.4, "#15181d"); ell(382.5, 57.5, 2.7, 2.7, "#8a909a"); ell(382.5, 57.5, 2.1, 2.1, "#1f3f5c"); ell(382.5, 57.5, 1.2, 1.2, "#2a6fa0"); ell(381.8, 56.8, .5, .5, "#dff1ff")
ROOM = None
for i, (c, bh) in enumerate([("#2c5f48", 13), ("#e8a33a", 11), ("#d9583f", 12), ("#3a6ea5", 10)]):     # a few books
    R(331 + i * 3.5, 52 - bh, 3, bh, c); R(331 + i * 3.5, 52 - bh + 2, 3, .5, "#ffffff", 0.5); R(333.5 + i * 3.5, 52 - bh, .5, bh, "#000000", 0.2)
R(370, 47, 8, 5, "#c8643c"); R(369.5, 46.5, 9, 1.5, "#dd7a4e")
for cx, cy, rx_, ry_, c in [(371, 44, 3, 1.8, G2), (376.5, 43, 3, 1.8, G1), (373.5, 40.5, 2.6, 2, G3)]: ell(cx, cy, rx_, ry_, c)

# a dumbbell rack and a protein tub, under the window
ROOM = (333, 0, 138, 0, 1, (0, 0, GW, GH)); SHIFT = LAYOUT["gym"]
R(332, 86, 47, .5, "#8f633a", 0.6)
ST, ST2 = "#3b4048", "#59606c"
def dumbbell(x, y, hw, hh):                       # side view: head, handle, head; y is the bottom
    for hx_ in (x, x + hw + 5):
        R(hx_, y - hh, hw, hh, "#23272e"); R(hx_ + .5, y - hh - .5, hw - 1, .5, "#23272e"); R(hx_ + .5, y, hw - 1, .5, "#23272e")
        R(hx_, y - hh, hw, 1, "#4a515c"); R(hx_ + hw - 1, y - hh, 1, hh, "#15181d"); R(hx_ + 1, y - hh / 2 - .25, hw - 2, .5, "#8a909a")
    R(x + hw, y - hh / 2 - 1, 5, 2, "#c3c9d1"); R(x + hw, y - hh / 2 - 1, 5, .5, "#eef1f4")
    for k in (1, 2, 3, 4): R(x + hw + k - .25, y - hh / 2 - .5, .5, 1.5, "#8a909a")
RX0, RX1 = 333, 365
for lx in (RX0, RX1 - 2): R(lx, 61, 2, 25, ST); R(lx, 61, .5, 25, ST2); R(lx - .5, 85.5, 3, 1, "#23272e")
for ty in (70, 81): R(RX0, ty, RX1 - RX0, 1.5, ST); R(RX0, ty, RX1 - RX0, .5, ST2)
dumbbell(336.5, 70, 3, 5); dumbbell(350.5, 70, 3, 5)
dumbbell(335.5, 81, 3.5, 7); dumbbell(349.5, 81, 3.5, 7)
tx0 = 366.5                                         # protein tub: wide jug, ridged black lid, big WHEY label
R(tx0, 66, 12.5, 20, "#16181d"); R(tx0 + .5, 65.5, 11.5, .5, "#16181d"); R(tx0, 66, 1.5, 20, "#343a44"); R(tx0 + 11, 66, 1.5, 20, "#0a0b0e")
R(tx0 - .5, 61, 13.5, 5, "#23272e"); R(tx0 - .5, 61, 13.5, 1, "#4a515c"); R(tx0 - .5, 65.5, 13.5, .5, "#0a0b0e")
for k in range(7): R(tx0 + .5 + k * 2, 62.5, .5, 3, "#0a0b0e")
R(tx0, 69, 12.5, 14, "#d92f2f"); R(tx0, 69, 12.5, 1, "#f2b417"); R(tx0, 82, 12.5, 1, "#f2b417"); R(tx0 + 11, 69, 1.5, 14, "#000000", 0.25); R(tx0, 69, 1.5, 14, "#ffffff", 0.18)
W35 = {"W": ["#.#", "#.#", "#.#", "###", "#.#"], "H": ["#.#", "#.#", "###", "#.#", "#.#"], "E": ["###", "#..", "##.", "#..", "###"], "Y": ["#.#", "#.#", ".#.", ".#.", ".#."]}
for i_, ch in enumerate("WHEY"): sprite(tx0 + 2.5 + i_ * 2, 71.5, W35[ch], {"#": "#ffffff"}, .5)
R(tx0 + 2.5, 75, 7.5, .5, "#ffffff", 0.7)
for dy_, row in enumerate(["..###..", ".#####.", "#######", "#######", ".##.##."]):   # flexed-arm blob as the logo
    for dx_, ch in enumerate(row):
        if ch == "#": R(tx0 + 4.5 + dx_ * .5, 76.5 + dy_ * .75, .5, .75, "#f2b417")
sx0 = 359                                           # shaker bottle in front
R(sx0, 80, 5.5, 10, "#e8ecf0"); R(sx0 + .5, 90, 4.5, .5, "#c3c9d1"); R(sx0, 84.5, 5.5, 5.5, "#c9a27a"); R(sx0, 84.5, 5.5, .5, "#e0c4a0"); R(sx0, 80, 1, 10, "#ffffff", 0.5); R(sx0 + 4.5, 80, 1, 10, "#000000", 0.12)
for k in range(4): R(sx0 + 3, 81.5 + k * 2, 1.5, .5, "#8a909a")
R(sx0 - .5, 77.5, 6.5, 2.5, "#16181d"); R(sx0 - .5, 77.5, 6.5, .5, "#4a515c"); R(sx0 + 1.5, 76, 3, 1.5, "#16181d"); R(sx0 + 4, 75, 1.5, 1, "#16181d")

ROOM = None; SHIFT = LAYOUT["guitar"]
gx_ = 388.5
R(gx_ - 1, 24, 2, 40, "#5a351d"); R(gx_ - 2, 18.5, 4, 6, "#2a1a10"); ell(gx_, 74, 7, 7.5, "#d0802c"); ell(gx_, 64, 5, 4.5, "#d0802c"); ell(gx_ - 2, 71, 2.5, 3, "#e39a48", 0.7)
ell(gx_, 68, 2, 2, "#2a1a10"); R(gx_ - .25, 24, .5, 42, "#f4f6f9", 0.7); R(gx_ - 3, 76, 6, 1.5, "#2a1a10")

SHIFT = (0, 0)

# what gives off its own light at night: the sky through the glass, both screens, the lamp shade
E = np.zeros((FH, FW), bool)
gy0, gy1, gx0, gx1 = [round(v * S) for v in (wy + LAYOUT["win"][1], wy + wh + LAYOUT["win"][1], wx + LAYOUT["win"][0], wx + ww + LAYOUT["win"][0])]
E[gy0:gy1, gx0:gx1] = (img[gy0:gy1, gx0:gx1] == glass[gy0:gy1, gx0:gx1]).all(2)
for ex_, ey_, ew_, eh_ in [(239.5, 38.5, 31, 17), (275.5, 43.5, 16, 12), (225.5, 45, 12, 3), (227, 43, 9, 2), (227, 48, 9, .5)]:
    ex_, ey_ = ex_ + LAYOUT["desk"][0], ey_ + LAYOUT["desk"][1]
    E[round(ey_ * S):round((ey_ + eh_) * S), round(ex_ * S):round((ex_ + ew_) * S)] = True
# soft drop shadows behind everything that is not background
mask = (np.abs(img - base).sum(axis=2) > 24)
sh = np.zeros_like(mask); o = 3
sh[o:, o:] = mask[:-o, :-o]
sh &= ~mask
img[sh] = img[sh] * 0.87
yy, xx = np.mgrid[0:FH, 0:FW]
vig = 1 - 0.10 * np.clip(np.hypot((xx - FW / 2) / (FW / 2), (yy - FH / 2) / (FH / 2)) - 0.85, 0, 1)
img = img * vig[..., None]

# evening: dim everything to a cool blue, then let the desk lamp and the screens light what is near them
ux, uy = xx / S - LAYOUT["desk"][0], yy / S - LAYOUT["desk"][1]
night = img * np.array(TINT)
L = np.floor(LAMP * np.exp(-(np.hypot(ux - 231.5, uy - 54) / 29) ** 2) * 12) / 12        # stepped, so the glow stays pixel art
img2 = night + (img * np.array([1.0, 0.9, 0.72]) - night) * L[..., None]
M = np.floor(np.exp(-(np.hypot(ux - 262, uy - 48) / 22) ** 2) * 6) / 6
img2 += np.array([6, 16, 26]) * M[..., None]
for i in range(0 if PHONE else 40):                                                                 # moonlight across the floor
    xs = wx + 6 + i * .9; y0 = round((FL + i * .55) * S); img2[y0:y0 + 1, round(xs * S):round(min(xs + 70, 230) * S)] += np.array([5, 8, 16])
img = np.where(E[..., None], img, img2)
HERE = pathlib.Path(__file__).parent
(HERE / ("room-base-m.json" if PHONE else "room-base.json")).write_text(json.dumps({"lit": LIT, "size": [GW, GH], "layout": LAYOUT}))
out = str(HERE / ("room-base-m.png" if PHONE else "room-base.png"))
U = 1

big = np.clip(img, 0, 255).astype(np.uint8).repeat(U, 0).repeat(U, 1)
rows = b"".join(b"\x00" + r.tobytes() for r in big)
def chunk(tag, data): return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
open(out, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", FW * U, FH * U, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
