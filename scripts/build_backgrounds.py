"""Generate layered SVG backgrounds (far, mid, near) for every setting in
scenes/scenes.json, following reference/style-guide.md:
  far  = sky + distant silhouettes, no outline       (parallax 0.25)
  mid  = buildings / walls / furniture, 2 px at 70%  (parallax 0.5)
  near = ground + foreground props, 3 px outline     (parallax 0.8)
Every layer is 2400x1080, so the centre 1920 px is the frame and the extra
240 px each side leaves room to pan. Actors stand with feet at y ~1010.

Usage: python3 scripts/build_backgrounds.py
"""

import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "backgrounds"
W, H = 2400, 1080
GY = 860  # where the ground starts
INK = "#2B2433"

# style-guide tokens
T = dict(
    ink=INK, paper="#FFF9F0", mist="#EDE7F2", stone="#D9D2C7", asphalt="#6E6A78", lane="#F4F1EA",
    apricot="#F2B48C", lilac="#C8B6E2", seafoam="#A8D8C8", leaf="#6FA86A", leaf_dark="#4E8550", sun="#FFD36E",
    plum="#5B3B6E", clay="#D9825B", wood="#8A5A3C",
    n1="#161A2E", n2="#262B4A", n3="#3A3F63", glow="#FFC94D", pink="#FF5FA2", cyan="#4FE3E0",
    brand="#2F6FDE", warm="#FF8A3D", headline="#E0662B", muted="#7C7486",
)
FONT = "Inter, system-ui, sans-serif"


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def svg(body, defs=""):
    d = f"<defs>{defs}</defs>" if defs else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{d}{body}</svg>\n'


# stroke presets by depth
def st(depth, extra=""):
    """Depth stroke attributes, minus any attribute that `extra` sets itself."""
    import re
    base = _st(depth)
    for attr in re.findall(r' ([a-z-]+)=', extra):
        base = re.sub(rf' {attr}="[^"]*"', "", base)
    return base + extra


def _st(depth):
    return {
        "far": "",
        "mid": f' stroke="{INK}" stroke-opacity="0.7" stroke-width="2" stroke-linejoin="round"',
        "near": f' stroke="{INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"',
    }[depth]


def R(x, y, w, h, fill, depth="near", rx=0, extra=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}"{st(depth, extra)}/>'


def C(cx, cy, r, fill, depth="near", extra=""):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}"{st(depth, extra)}/>'


def E(cx, cy, rx, ry, fill, depth="near", extra=""):
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{st(depth, extra)}/>'


def P(d, fill, depth="near", extra=""):
    return f'<path d="{d}" fill="{fill}"{st(depth, extra)}/>'


def poly(pts, fill, depth="near", extra=""):
    return P("M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts) + " Z", fill, depth, extra)


def L(x1, y1, x2, y2, col=INK, w=3, extra=""):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{col}" stroke-width="{f(w)}" stroke-linecap="round"{extra}/>'


def TXT(x, y, s, size, fill, weight=800, anchor="middle", extra=""):
    return f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{s}</text>'


def union(shapes_fn, fill, sw):
    """shapes_fn(fill, extra) -> svg string. Draws fat ink outline first, then fill."""
    return shapes_fn(INK, f' stroke="{INK}" stroke-width="{sw * 2}" stroke-linejoin="round"') + shapes_fn(fill, "")


def sky(top, bottom, gid, horizon=GY):
    defs = f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    return defs, f'<rect width="{W}" height="{horizon + 40}" fill="url(#{gid})"/>'


def cloud(x, y, s=1.0, col="#FFFFFF", op=0.9):
    parts = [(0, 0, 60), (60, -26, 70), (130, 0, 56), (60, 18, 60)]
    return f'<g opacity="{op}">' + "".join(C(x + dx * s, y + dy * s, r * s, col, "far") for dx, dy, r in parts) + "</g>"


def skyline(seed, base, col, x0=-40, x1=W + 40, hmin=120, hmax=280, spire_at=None, windows=None):
    rnd = random.Random(seed)
    o, x = [], x0
    while x < x1:
        w = rnd.randint(80, 190)
        h = rnd.randint(hmin, hmax)
        o.append(R(x, base - h, w, h + 60, col, "far"))
        kind = rnd.random()
        if kind < 0.35:
            o.append(poly([(x, base - h), (x + w / 2, base - h - w * 0.45), (x + w, base - h)], col, "far"))
        elif kind < 0.5:
            o.append(R(x + w * 0.35, base - h - 40, w * 0.3, 40, col, "far"))
        if windows:
            for wy in range(int(base - h + 20), int(base) - 10, 34):
                for wx in range(int(x + 14), int(x + w - 20), 28):
                    if rnd.random() < windows[1]:
                        o.append(R(wx, wy, 12, 16, windows[0], "far", extra=' opacity="0.75"'))
        x += w + rnd.randint(-10, 14)
    if spire_at:
        sx = spire_at
        o.append(R(sx - 40, base - 360, 80, 420, col, "far"))
        o.append(poly([(sx - 48, base - 360), (sx, base - 560), (sx + 48, base - 360)], col, "far"))
    return "".join(o)


def dots(y, col=T["brand"], step=240, start=120):
    return "".join(
        "".join(C(x + dx, y, 6, col, "far", ' opacity="0.55"') for dx in (-18, 0, 18)) for x in range(start, W, step)
    )


def pavement(y, col, line_col, tiles=160):
    o = [R(-10, y, W + 20, H - y + 10, col, "near")]
    for x in range(0, W, tiles):
        o.append(L(x, y + 4, x - 60, H, line_col, 2))
    o.append(L(0, y + 70, W, y + 70, line_col, 2))
    return "".join(o)


def tree(x, base, s=1.0):
    o = [R(x - 16 * s, base - 260 * s, 32 * s, 262 * s, T["wood"], "near", 8)]
    crown = [(0, -330, 120), (-90, -270, 90), (90, -270, 95), (-40, -400, 85), (60, -390, 80)]
    fn = lambda fill, extra: "".join(f'<circle cx="{f(x + dx * s)}" cy="{f(base + dy * s)}" r="{f(r * s)}" fill="{fill}"{extra}/>' for dx, dy, r in crown)
    o.append(union(fn, T["leaf"], 3))
    o.append(f'<circle cx="{f(x + 50 * s)}" cy="{f(base - 270 * s)}" r="{f(60 * s)}" fill="{T["leaf_dark"]}" opacity="0.5"/>')
    return "".join(o)


def lamp(x, base, h=330, col=T["n3"], lit=False):
    o = [R(x - 7, base - h, 14, h, col, "near", 6), R(x - 22, base - 14, 44, 16, col, "near", 6)]
    o.append(P(f"M{f(x)},{f(base - h)} q0,-40 40,-40", "none", "near", ' stroke-width="10"'))
    o.append(R(x + 22, base - h - 50, 40, 34, col, "near", 8))
    o.append(R(x + 28, base - h - 24, 28, 14, T["glow"] if lit else T["paper"], "near", 4))
    return "".join(o)


def bench(x, base, col=T["wood"]):
    return (
        R(x, base - 90, 220, 20, col, "near", 6) + R(x, base - 140, 220, 20, col, "near", 6)
        + R(x + 20, base - 70, 16, 70, T["n3"], "near", 4) + R(x + 184, base - 70, 16, 70, T["n3"], "near", 4)
    )


def plant(x, base, s=1.0, pot=T["clay"]):
    leaves = "".join(
        E(x + math.sin(math.radians(a)) * 50 * s, base - 120 * s - math.cos(math.radians(a)) * 50 * s, 18 * s, 54 * s, T["leaf"] if i % 2 else T["leaf_dark"], "near", f' transform="rotate({a} {f(x + math.sin(math.radians(a)) * 50 * s)} {f(base - 120 * s - math.cos(math.radians(a)) * 50 * s)})"')
        for i, a in enumerate(range(-60, 61, 30))
    )
    return leaves + poly([(x - 50 * s, base - 100 * s), (x + 50 * s, base - 100 * s), (x + 38 * s, base), (x - 38 * s, base)], pot, "near")


def window(x, y, w, h, frame, glass, depth="mid", arched=False):
    o = []
    if arched:
        d = f"M{f(x)},{f(y + h)} L{f(x)},{f(y + w / 2)} A{f(w / 2)},{f(w / 2)} 0 0 1 {f(x + w)},{f(y + w / 2)} L{f(x + w)},{f(y + h)} Z"
        o.append(P(d, glass, depth))
    else:
        o.append(R(x, y, w, h, glass, depth, 8))
    o.append(L(x + w / 2, y + (w / 2 if arched else 0) + 4, x + w / 2, y + h - 4, frame, 4))
    o.append(L(x + 4, y + h * 0.55, x + w - 4, y + h * 0.55, frame, 4))
    return "".join(o)


def floor_wood(col="#C9A27A", line="#A9825A", y=GY):
    o = [R(-10, y, W + 20, H - y + 10, col, "near")]
    for i, yy in enumerate(range(y + 40, H, 44)):
        o.append(L(0, yy, W, yy, line, 2))
        for x in range((i % 2) * 150, W, 300):
            o.append(L(x, yy - 44, x, yy, line, 2))
    return "".join(o)


def floor_tiles(col, line, y=GY, size=150):
    o = [R(-10, y, W + 20, H - y + 10, col, "near")]
    for yy in range(y + 50, H, 70):
        o.append(L(0, yy, W, yy, line, 2))
    for x in range(0, W + 400, size):
        o.append(L(x, y, x - (x - W / 2) * 0.35, H, line, 2))
    return "".join(o)


def wall(col, skirting=T["paper"], y=GY):
    return R(-10, -10, W + 20, y + 10, col, "far") + R(-10, y - 26, W + 20, 26, skirting, "mid")


# ---------------------------------------------------------------------------
# Locations. Each returns {layer_name: svg_string}
def canal_street():
    defs, s = sky(T["mist"], "#F7F2EA", "sky-canal")
    far = s + C(1900, 190, 110, T["sun"], "far", ' opacity="0.25"') + C(1900, 190, 70, T["sun"], "far")
    far += cloud(420, 170, 1.1) + cloud(1200, 120, 0.9) + cloud(2100, 260, 0.8)
    far += skyline(3, 600, "#DCD3E6", spire_at=1480)
    rnd = random.Random(7)
    cols = [T["apricot"], T["lilac"], T["seafoam"], "#F6D8A8", "#F2C4C4"]
    mid, x, i = [], -30, 0
    while x < W + 30:
        w, h = rnd.randint(210, 280), rnd.randint(300, 420)
        base = 790
        col = cols[i % len(cols)]
        mid.append(R(x, base - h, w, h, col, "mid"))
        roof = i % 3
        if roof == 0:
            mid.append(poly([(x - 10, base - h), (x + w / 2, base - h - 120), (x + w + 10, base - h)], "#B9663F", "mid"))
        elif roof == 1:
            steps, pts = 4, [(x, base - h)]
            for sI in range(steps):
                y1 = base - h - (sI + 1) * 34
                pts += [(x + sI * w / (2 * steps), y1 + 34), (x + sI * w / (2 * steps), y1)]
            pts += [(x + w / 2 - 20, base - h - steps * 34 - 30), (x + w / 2 + 20, base - h - steps * 34 - 30)]
            for sI in reversed(range(steps)):
                y1 = base - h - (sI + 1) * 34
                pts += [(x + w - sI * w / (2 * steps), y1), (x + w - sI * w / (2 * steps), y1 + 34)]
            pts += [(x + w, base - h)]
            mid.append(poly(pts, col, "mid"))
        else:
            mid.append(R(x - 8, base - h - 22, w + 16, 22, T["paper"], "mid", 4))
        for r_ in range(3):
            for c_ in range(3):
                wx, wy = x + 30 + c_ * (w - 60) / 3, base - h + 40 + r_ * 100
                if wy + 70 < base - 20:
                    mid.append(window(wx, wy, 46, 66, INK, T["paper"], "mid"))
        if i % 2 == 0:
            mid.append(R(x + w / 2 - 30, base - 110, 60, 110, T["wood"], "mid", 26))
        x += w
        i += 1
    mid.append(R(-10, 788, W + 20, 18, "#C9C0B4", "mid"))
    near = [R(-10, 800, W + 20, 60, "#8CC7C9", "near")]
    for wx in range(40, W, 160):
        near.append(P(f"M{wx},828 q20,-10 40,0 q20,10 40,0", "none", "near", ' stroke="#FFFFFF" stroke-width="3" opacity="0.7"'))
    near.append(pavement(856, T["stone"], "#C2B9AC"))
    near.append(dots(980))
    for px in range(60, W, 140):
        near.append(R(px - 6, 790, 12, 72, T["n3"], "near", 4))
    near.append(R(-10, 784, W + 20, 12, T["n3"], "near", 6))
    near.append(tree(170, 870, 1.05) + tree(2230, 870, 1.0) + lamp(620, 872) + lamp(1780, 872) + bench(1900, 900))
    return {"far": svg(far, defs), "mid": svg("".join(mid)), "near": svg("".join(near))}


def study_room():
    far = wall("#E3F1EC")
    far += R(1460, 170, 460, 340, "#CFE3F5", "mid", 10)
    far += skyline(11, 520, "#B9C9DA", 1460, 1920, 60, 150)
    far += R(1460, 170, 460, 340, "none", "mid", 10, ' stroke-width="14" stroke="#FFF9F0" stroke-opacity="1"')
    far += L(1690, 176, 1690, 504, T["paper"], 10) + L(1466, 340, 1914, 340, T["paper"], 10)
    far += P("M1420,150 q40,200 0,400 L1500,550 q-30,-200 0,-400 Z", T["lilac"], "mid") + P("M1960,150 q-40,200 0,400 L1880,550 q30,-200 0,-400 Z", T["lilac"], "mid")
    far += R(1400, 140, 580, 16, T["wood"], "mid", 6)
    far += R(470, 210, 380, 260, "#D9A86C", "mid", 12)
    for i, (dx, dy, c) in enumerate([(30, 30, T["sun"]), (140, 50, T["paper"]), (250, 26, T["seafoam"]), (60, 140, T["apricot"]), (190, 150, T["lilac"])]):
        far += R(470 + dx, 210 + dy, 90, 80, c, "mid", 4, f' transform="rotate({(-4, 3, -2, 5, -3)[i]} {470 + dx + 45} {210 + dy + 40})"')
        far += C(470 + dx + 45, 210 + dy + 10, 6, T["headline"], "mid")
    far += R(980, 220, 220, 280, T["paper"], "mid", 6)
    far += poly([(1000, 470), (1070, 330), (1120, 400), (1150, 360), (1180, 470)], T["seafoam"], "mid") + C(1140, 290, 24, T["sun"], "mid")
    mid = R(120, 300, 300, 560, T["wood"], "mid", 8)
    rnd = random.Random(5)
    for sy in (330, 470, 610, 750):
        mid += R(136, sy + 110, 268, 14, "#6E4630", "mid", 3)
        x = 146
        while x < 380:
            w = rnd.randint(22, 38)
            h = rnd.randint(70, 104)
            mid += R(x, sy + 110 - h, w, h, rnd.choice([T["brand"], T["warm"], T["seafoam"], T["sun"], T["lilac"], T["clay"]]), "mid", 3)
            x += w + 3
    mid += R(1980, 560, 460, 300, T["paper"], "mid", 16) + R(1960, 460, 40, 400, T["wood"], "mid", 10)
    mid += R(1980, 700, 460, 160, T["seafoam"], "mid", 14) + R(2010, 600, 180, 80, "#FFFFFF", "mid", 30)
    mid += L(1820, 860, 1820, 520, T["n3"], 8) + P("M1770,520 L1870,520 L1845,450 L1795,450 Z", T["sun"], "mid")
    near = floor_wood() + E(1000, 960, 520, 70, T["lilac"], "near", ' opacity="0.85"')
    desk = R(1420, 700, 640, 34, T["wood"], "near", 8) + R(1440, 734, 26, 330, "#6E4630", "near", 6) + R(1900, 734, 150, 330, "#A06A46", "near", 8)
    desk += R(1916, 760, 118, 70, "#B57B52", "near", 6) + R(1916, 850, 118, 70, "#B57B52", "near", 6) + C(1975, 795, 6, INK) + C(1975, 885, 6, INK)
    desk += R(1250, 620, 120, 30, T["brand"], "near", 10) + R(1270, 650, 18, 220, T["n3"], "near", 6) + R(1220, 860, 180, 24, T["n3"], "near", 10)
    laptop = (
        R(1540, 470, 330, 216, T["n3"], "near", 14) + R(1556, 486, 298, 184, "#FFFFFF", "near", 6)
        + R(1556, 486, 298, 36, T["brand"], "near", 6) + TXT(1705, 511, "STUDY PORTAL", 18, "#FFFFFF")
        + "".join(R(1574, 536 + i * 30, 262, 22, "#EDE7F2", "near", 5) + C(1590, 547 + i * 30, 6, T["leaf"], "near") for i in range(4))
        + R(1730, 640, 108, 22, T["warm"], "near", 11) + TXT(1784, 656, "Apply", 14, "#FFFFFF")
        + poly([(1510, 700), (1900, 700), (1880, 686), (1530, 686)], "#8C90AE", "near")
        + R(1950, 640, 50, 60, T["paper"], "near", 8) + P("M2000,655 q24,4 0,28", "none", "near")
    )
    docs = (
        "".join(R(1480 + i * 46, 560 - (i % 2) * 20, 40, 140 + (i % 2) * 20, c, "near", 5) + R(1488 + i * 46, 600 - (i % 2) * 20, 24, 40, T["paper"], "near", 3)
                for i, c in enumerate([T["brand"], T["warm"], T["seafoam"], T["sun"]]))
        + "".join(R(1700 + i * 6, 672 - i * 8, 220, 24, T["paper"], "near", 3) for i in range(4))
        + R(1960, 610, 60, 90, T["n3"], "near", 8) + R(1945, 585, 90, 30, T["headline"], "near", 8)
        + R(1700, 520, 180, 120, T["paper"], "near", 6) + "".join(L(1716, 548 + i * 22, 1760, 548 + i * 22, T["muted"], 3) + P(f"M1772,{544 + i * 22} l8,8 l16,-16", "none", "near", f' stroke="{T["leaf"]}" stroke-width="4"') for i in range(4))
    )
    near += desk
    return {
        "far": svg(far), "mid": svg(mid),
        "near": svg(near + laptop + plant(300, 1050, 0.9)),
        "near-documents": svg(near + docs + plant(300, 1050, 0.9)),
    }


def classroom():
    far = wall("#F6E7D7")
    far += R(560, 150, 1280, 470, T["wood"], "mid", 14) + R(584, 174, 1232, 422, "#35584A", "mid", 6)
    far += TXT(1200, 290, "Hallo!  ·  Hello!", 72, "#F4F1EA", 700, extra=' opacity="0.92"')
    far += TXT(1200, 400, "Ich lerne Deutsch.", 56, "#F4F1EA", 500, extra=' opacity="0.85"')
    far += TXT(1200, 500, "A1 → A2 → B1 → B2", 48, T["sun"], 700, extra=' opacity="0.9"')
    far += R(640, 590, 1120, 14, "#6E4630", "mid", 4)
    for i, ch in enumerate("ABCÄÖÜß"):
        far += R(640 + i * 160, 60, 110, 70, [T["apricot"], T["seafoam"], T["lilac"], T["sun"]][i % 4], "mid", 10) + TXT(695 + i * 160, 112, ch, 46, INK)
    far += C(2090, 230, 80, T["paper"], "mid") + L(2090, 230, 2090, 180, INK, 6) + L(2090, 230, 2130, 250, INK, 6)
    far += window(100, 180, 300, 380, T["paper"], "#CFE3F5", "mid")
    mid = ""
    for x in (150, 1950):
        mid += R(x, 690, 300, 26, T["clay"], "mid", 6) + R(x + 20, 716, 18, 150, T["n3"], "mid") + R(x + 262, 716, 18, 150, T["n3"], "mid")
        mid += R(x + 90, 640, 120, 50, T["paper"], "mid", 4) + R(x + 60, 620, 60, 30, T["brand"], "mid", 4)
    near = floor_tiles("#D9D2C7", "#C4BBB0") + dots(1000)
    near += R(1940, 840, 160, 220, T["wood"], "near", 8) + C(2020, 760, 74, "#A8D8F0", "near") + P("M1980,730 q30,-20 60,10 q-10,40 -50,30 Z", T["leaf"], "near") + L(2020, 834, 2020, 840, INK, 8)
    near += plant(150, 1060, 1.0)
    return {"far": svg(far), "mid": svg(mid), "near": svg(near)}


def courtyard():
    d1, s1 = sky("#CFE6F7", "#F4F7EE", "sky-court-sun")
    d2, s2 = sky("#F7B98B", "#FBE3C3", "sky-court-gold")
    def far_for(s, sun, sun_xy, silhouette):
        return (s + C(*sun_xy, 110, sun, "far", ' opacity="0.3"') + C(*sun_xy, 70, sun, "far")
                + cloud(300, 200, 0.9, op=0.8) + cloud(1600, 140, 1.1, op=0.8) + skyline(21, 640, silhouette, hmin=100, hmax=220, spire_at=2050))
    far_sunny = far_for(s1, T["sun"], (480, 170), "#D3DCE6")
    far_golden = far_for(s2, "#FFE7A8", (1950, 460), "#E8B895")
    m = []
    m.append(R(200, 380, 460, 440, "#EADFCC", "mid") + R(1740, 380, 460, 440, "#EADFCC", "mid"))
    for wx in (240, 400, 540, 1780, 1940, 2080):
        for wy in (430, 600):
            m.append(window(wx, wy, 80, 130, INK, "#CFE3F5", "mid", arched=True))
    m.append(R(180, 360, 500, 28, "#6E6A78", "mid", 4) + R(1720, 360, 500, 28, "#6E6A78", "mid", 4))
    m.append(R(640, 300, 1120, 520, "#F3EBDD", "mid"))
    m.append(poly([(600, 300), (1200, 120), (1800, 300)], "#F3EBDD", "mid") + poly([(680, 288), (1200, 150), (1720, 288)], "#EADFCC", "mid"))
    m.append(C(1200, 230, 44, T["paper"], "mid") + L(1200, 230, 1200, 200, INK, 5) + L(1200, 230, 1222, 240, INK, 5))
    m.append(R(620, 290, 1160, 22, "#D9CBB2", "mid", 4))
    for i in range(7):
        x = 700 + i * 160
        m.append(R(x, 330, 44, 420, T["paper"], "mid", 6) + R(x - 10, 320, 64, 20, "#D9CBB2", "mid", 4) + R(x - 10, 740, 64, 20, "#D9CBB2", "mid", 4))
    for i in range(6):
        m.append(window(770 + i * 160, 420, 70, 150, INK, "#CFE3F5", "mid", arched=True))
    m.append(R(1110, 600, 180, 220, T["wood"], "mid", 90))
    for i in range(4):
        m.append(R(600 - i * 30, 760 + i * 20, 1200 + i * 60, 20, "#E3DACB", "mid", 3))
    for x, c in ((740, T["brand"]), (1620, T["warm"])):
        m.append(R(x, 340, 60, 200, c, "mid") + poly([(x, 540), (x + 30, 510), (x + 60, 540)], "#F3EBDD", "mid"))
    near = [pavement(840, "#E3DACB", "#CFC4B4", 200)]
    near.append(R(-10, 840, 420, 60, "#8FC27E", "near", 20) + R(1990, 840, 420, 60, "#8FC27E", "near", 20))
    near.append(dots(990))
    near.append(tree(200, 880, 1.1) + tree(2210, 880, 1.05) + bench(1880, 920) + lamp(520, 900))
    return {"far": svg(far_sunny, d1), "far-golden": svg(far_golden, d2), "mid": svg("".join(m)), "near": svg("".join(near))}


def office_counter():
    def far_for(wall_col, title, sub, poster):
        o = wall(wall_col)
        o += R(-10, -10, W + 20, 90, T["paper"], "far")
        o += R(860, 120, 680, 130, T["n3"], "mid", 16) + TXT(1200, 196, title, 64, "#FFFFFF") + TXT(1200, 234, sub, 26, T["sun"], 600)
        o += R(1760, 140, 340, 110, T["n1"], "mid", 12) + TXT(1930, 182, "NOW SERVING", 22, T["muted"], 700) + TXT(1930, 232, "A-042", 46, T["glow"])
        o += R(260, 110, 340, 250, T["paper"], "mid", 10) + poster
        o += C(2250, 360, 60, T["paper"], "mid") + L(2250, 360, 2250, 322, INK, 5) + L(2250, 360, 2280, 372, INK, 5)
        return o
    bank_poster = TXT(430, 160, "Blocked account", 28, INK) + C(430, 245, 56, T["sun"], "mid") + TXT(430, 268, "€", 62, INK) + TXT(430, 342, "Proof of finances", 22, T["muted"], 600)
    visa_poster = TXT(430, 160, "Student visa", 28, INK) + R(380, 182, 100, 160, T["plum"], "mid", 12) + C(430, 238, 26, "none", "mid", ' stroke="#FFD36E" stroke-width="5"') + TXT(430, 312, "VISA", 22, T["sun"])
    far_bank = far_for("#DCE6F5", "BANK", "Accounts · Payments", bank_poster)
    far_visa = far_for("#ECE4F4", "VISA OFFICE", "Student visas", visa_poster)
    mid = R(300, 380, 1800, 260, "#CFE3F5", "mid", 6, ' fill-opacity="0.35"')
    for x in (300, 900, 1500, 2100):
        mid += R(x - 8, 370, 16, 280, T["n3"], "mid", 4)
    mid += R(260, 640, 1880, 30, T["paper"], "mid", 8) + R(280, 670, 1840, 190, T["clay"], "mid")
    for x in range(300, 2100, 300):
        mid += R(x + 20, 690, 260, 150, "#C96F48", "mid", 10)
    mid += R(560, 580, 200, 60, T["paper"], "mid", 4) + R(1460, 560, 80, 80, T["n3"], "mid", 8) + R(1440, 540, 120, 26, T["headline"], "mid", 8)
    mid += R(1050, 560, 300, 80, T["n3"], "mid", 6) + TXT(1200, 612, "Schalter 3 · Desk 3", 26, "#FFFFFF", 700)
    near = floor_tiles(T["stone"], "#C4BBB0")
    for x in (140, 2260):
        near += R(x - 10, 820, 20, 200, "#B8B3C2", "near", 8) + C(x, 812, 18, "#B8B3C2", "near") + R(x - 40, 1010, 80, 20, "#B8B3C2", "near", 8)
    near += P("M150,850 q160,70 320,0", "none", "near", f' stroke="{T["brand"]}" stroke-width="12"') + R(460, 820, 20, 200, "#B8B3C2", "near", 8)
    near += P("M1930,850 q160,70 320,0", "none", "near", f' stroke="{T["brand"]}" stroke-width="12"') + R(1920, 820, 20, 200, "#B8B3C2", "near", 8)
    near += plant(80, 1070, 1.2)
    return {"far": svg(far_bank), "far-visa": svg(far_visa), "mid": svg(mid), "near": svg(near)}


def old_town():
    defs, s = sky("#CFE3F2", "#F6F1E6", "sky-old")
    far = s + cloud(500, 160, 1.0) + cloud(1800, 210, 0.8)
    far += P(f"M-10,620 Q400,470 900,600 T1800,560 T{W + 10},600 L{W + 10},{GY} L-10,{GY} Z", "#B9CDB4", "far")
    far += R(1100, 260, 70, 360, "#C9C3D6", "far") + R(1250, 260, 70, 360, "#C9C3D6", "far") + R(1100, 420, 220, 200, "#C9C3D6", "far")
    far += poly([(1094, 260), (1135, 120), (1176, 260)], "#C9C3D6", "far") + poly([(1244, 260), (1285, 120), (1326, 260)], "#C9C3D6", "far")
    rnd = random.Random(31)
    mid, x, i = [], -40, 0
    while x < W + 40:
        w, h, base = rnd.randint(230, 300), rnd.randint(330, 430), 800
        if 980 < x < 1240:
            mid.append(R(x, base - 470, 340, 470, T["apricot"], "mid"))
            pts = [(x, base - 470)]
            for k in range(5):
                pts += [(x + k * 34, base - 470 - k * 40), (x + (k + 1) * 34, base - 470 - k * 40)]
            pts += [(x + 170, base - 680)]
            for k in reversed(range(5)):
                pts += [(x + 340 - (k + 1) * 34, base - 470 - k * 40), (x + 340 - k * 34, base - 470 - k * 40)]
            mid.append(poly(pts, T["apricot"], "mid"))
            mid.append(C(x + 170, base - 560, 46, T["paper"], "mid") + L(x + 170, base - 560, x + 170, base - 590, INK, 5) + L(x + 170, base - 560, x + 192, base - 548, INK, 5))
            for wx in (x + 40, x + 140, x + 240):
                mid.append(window(wx, base - 400, 60, 100, INK, "#CFE3F5", "mid", arched=True))
            mid.append(R(x + 120, base - 160, 100, 160, T["wood"], "mid", 50))
            x += 340
            continue
        mid.append(R(x, base - h, w, h, "#FFF4E0", "mid"))
        for k in range(4):
            bx = x + k * w / 3
            mid.append(L(bx, base - h, bx, base, "#7A4A2A", 10))
        for yy in (base - h + h / 3, base - h + 2 * h / 3):
            mid.append(L(x, yy, x + w, yy, "#7A4A2A", 10))
        for k in range(3):
            bx = x + k * w / 3
            mid.append(L(bx + 6, base - h / 3 + 6, bx + w / 3 - 6, base - 6, "#7A4A2A", 7) + L(bx + w / 3 - 6, base - h / 3 + 6, bx + 6, base - 6, "#7A4A2A", 7))
        for k in range(3):
            mid.append(window(x + 20 + k * w / 3, base - h + 30, w / 3 - 40, h / 3 - 60, INK, "#CFE3F5", "mid"))
            mid.append(R(x + 14 + k * w / 3, base - h + h / 3 - 26, w / 3 - 28, 16, "#E0662B", "mid", 4))
        mid.append(poly([(x - 14, base - h), (x + w / 2, base - h - 200), (x + w + 14, base - h)], "#C25A3C", "mid"))
        x += w
        i += 1
    near = [R(-10, 820, W + 20, 270, "#CFC4B4", "near")]
    rnd = random.Random(4)
    for yy in range(840, H, 34):
        off = rnd.randint(0, 40)
        for xx in range(-off, W, 80):
            near.append(f'<ellipse cx="{xx}" cy="{yy}" rx="34" ry="13" fill="#D9CFBF" stroke="#B5A995" stroke-width="2"/>')
    near.append(E(2080, 930, 220, 50, "#B5A995") + R(1880, 860, 400, 70, "#C9BEAE", "near", 20) + R(2060, 700, 40, 170, "#C9BEAE", "near", 10))
    near.append(P("M2080,700 q-80,40 -140,160 M2080,700 q80,40 140,160", "none", "near", f' stroke="{T["seafoam"]}" stroke-width="10"'))
    near.append(lamp(360, 880) + plant(640, 900, 0.7, "#8A5A3C") + plant(1720, 900, 0.7, "#8A5A3C"))
    return {"far": svg(far, defs), "mid": svg("".join(mid)), "near": svg("".join(near))}


def countryside_train():
    defs, s = sky("#CFE8F7", "#F3F7EC", "sky-train", 700)
    far = s + cloud(300, 120, 1.0) + cloud(1300, 90, 0.8) + cloud(2100, 160, 1.1)
    far += P(f"M-10,380 Q300,300 700,370 T1500,340 T{W + 10},360 L{W + 10},700 L-10,700 Z", "#BFD8B0", "far")
    for x in (500, 1350, 2050):
        far += L(x, 380, x, 250, "#FFFFFF", 6) + "".join(L(x, 250, x + 70 * math.cos(math.radians(a)), 250 + 70 * math.sin(math.radians(a)), "#FFFFFF", 5) for a in (-90, 30, 150))
    far += P(f"M-10,440 Q400,400 900,440 T1800,430 T{W + 10},440 L{W + 10},700 L-10,700 Z", "#8FC27E", "far")
    far += P(f"M600,470 Q1000,450 1400,470 L1400,700 L600,700 Z", "#E6D27A", "far")
    for x in range(100, W, 260):
        far += C(x, 450, 26, T["leaf_dark"], "far") + C(x + 30, 440, 22, T["leaf_dark"], "far")
    windows = [(300, 520, 440, 210), (860, 520, 440, 210), (1420, 520, 440, 210), (1980, 520, 440, 210)]
    mid = ""
    for x, y, w, h in windows:
        mid += R(x, y, w, h, "#F4E6D2", "mid")
        for k in range(2):
            mid += R(x + 40 + k * 220, y + 100, 150, 110, T["brand"], "mid", 18) + R(x + 40 + k * 220, y + 80, 150, 36, T["seafoam"], "mid", 12)
        mid += R(x, y, w, 30, "#E9D7BE", "mid")
    holes = " ".join(f"M{x},{y} h{w} v{h} h{-w} Z" for x, y, w, h in windows)
    body = f"M-20,470 H{W + 20} V900 H-20 Z " + holes
    near = f'<path d="{body}" fill="{T["paper"]}" fill-rule="evenodd" stroke="{INK}" stroke-width="3"/>'
    near += R(-20, 470, W + 40, 34, T["n3"], "near") + R(-20, 760, W + 40, 44, T["brand"], "near") + R(-20, 804, W + 40, 12, T["warm"], "near")
    for x, y, w, h in windows:
        near += R(x, y, w, h, "none", "near", 16, ' stroke-width="8"')
    for x in (800, 1360, 1920):
        near += R(x - 42, 530, 84, 350, T["lane"], "near", 10) + L(x, 540, x, 870, INK, 3)
    near += R(-20, 900, W + 40, 60, T["n2"], "near")
    for x in range(120, W, 520):
        near += C(x, 930, 34, T["asphalt"], "near") + C(x + 110, 930, 34, T["asphalt"], "near")
    near += R(-10, 960, W + 20, 130, "#9C948A", "near") + R(-10, 958, W + 20, 12, "#6E6A78", "near")
    return {"far": svg(far, defs), "mid": svg(mid), "near": svg(near)}


def airport():
    defs, s = sky("#D6E8F7", "#F2F6FA", "sky-air", 600)
    far = s + R(-10, -10, W + 20, 120, "#E9E6EF", "far")
    far += P("M1500,600 L1620,380 L1700,380 L1660,600 Z", T["brand"], "far") + P("M1580,500 L1690,500 L1680,540 L1570,540 Z", T["warm"], "far")
    far += P("M300,300 l120,-30 l20,10 l-110,40 Z", "#FFFFFF", "far") + L(330, 300, 380, 330, "#FFFFFF", 6)
    far += R(-10, 600, W + 20, 60, "#9C948A", "far")
    for x in range(0, W + 1, 300):
        far += L(x, 110, x, 660, INK, 6, ' opacity="0.35"')
    far += L(0, 350, W, 350, INK, 4, ' opacity="0.25"')
    mid = R(-10, 660, W + 20, 200, "#E9E6EF", "mid")
    mid += R(760, 150, 880, 300, T["n2"], "mid", 16) + TXT(1200, 210, "Ankunft · Arrivals", 40, "#FFFFFF")
    for i, (city, t, st_) in enumerate([("Mumbai", "10:40", "Landed"), ("Delhi", "11:05", "Landed"), ("Bengaluru", "11:30", "On time"), ("Chennai", "12:15", "On time")]):
        y = 260 + i * 46
        mid += TXT(800, y, t, 28, T["glow"], 700, "start") + TXT(930, y, city, 28, T["glow"], 700, "start") + TXT(1600, y, st_, 28, T["cyan"], 700, "end")
    mid += R(1010, 500, 380, 360, "#E3EEF5", "mid", 8) + L(1200, 500, 1200, 860, INK, 3, ' opacity="0.6"')
    mid += R(1040, 470, 320, 30, T["leaf"], "mid", 6) + TXT(1200, 493, "Ausgang · Exit →", 22, "#FFFFFF", 700)
    mid += R(270, 170, 410, 80, T["warm"], "mid", 40) + TXT(475, 221, "Willkommen in Deutschland!", 24, "#FFFFFF")
    for x in (700, 1700):
        mid += R(x - 30, 110, 60, 750, "#F4F1EA", "mid", 6)
    near = floor_tiles("#E6E2EC", "#D2CCDA", 860, 200)
    for x in range(80, W, 200):
        near += L(x, 880, x, 1060, "#FFFFFF", 6, ' opacity="0.5"')
    near += L(-10, 845, W + 10, 845, "#B8B3C2", 10) + "".join(R(x - 8, 845, 16, 50, "#B8B3C2", "near", 4) for x in range(100, W, 300))
    near += R(2020, 830, 240, 30, "#B8B3C2", "near", 8) + R(2040, 690, 120, 140, T["warm"], "near", 14) + R(2160, 730, 90, 100, T["brand"], "near", 14) + C(2060, 900, 24, T["n3"], "near") + C(2230, 900, 24, T["n3"], "near") + L(2260, 830, 2300, 700, "#B8B3C2", 10)
    near += plant(220, 1060, 1.1)
    return {"far": svg(far, defs), "mid": svg(mid), "near": svg(near)}


def lantern_string(y0, sag, x0, x1, step, r, seed):
    rnd = random.Random(seed)
    cols = [T["glow"], T["pink"], T["cyan"], T["warm"]]
    o = [P(f"M{x0},{y0} Q{(x0 + x1) / 2},{y0 + sag * 2} {x1},{y0}", "none", "near", f' stroke="{INK}" stroke-width="3"')]
    for x in range(int(x0) + step // 2, int(x1), step):
        t = (x - x0) / (x1 - x0)
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * (y0 + sag * 2) + t * t * y0
        c = cols[rnd.randrange(4)]
        o.append(C(x, y + r + 4, r * 2.2, c, "far", ' opacity="0.22"') + E(x, y + r + 4, r, r * 1.2, c, "near"))
    return "".join(o)


def night_market():
    defs, s = sky(T["n1"], T["n2"], "sky-night")
    rnd = random.Random(9)
    far = s + "".join(C(rnd.randint(0, W), rnd.randint(0, 500), rnd.choice([2, 2, 3]), "#FFFFFF", "far", f' opacity="{rnd.choice([0.5, 0.8])}"') for _ in range(140))
    far += C(1880, 170, 60, "#FFF4D6", "far") + C(1905, 155, 54, T["n1"], "far")
    far += skyline(13, 640, "#2E3352", hmin=140, hmax=320, windows=(T["glow"], 0.35))
    stalls = [(T["warm"], "Brezeln"), (T["cyan"], "Chai"), (T["pink"], "Bücher"), (T["sun"], "Kaffee"), (T["seafoam"], "Musik")]
    mid = ""
    for i, (c, label) in enumerate(stalls):
        x, w = 40 + i * 470, 420
        mid += R(x + 20, 520, 20, 330, T["wood"], "mid") + R(x + w - 40, 520, 20, 330, T["wood"], "mid")
        stripes = "".join(R(x + k * 42, 440, 42, 90, c if k % 2 == 0 else T["paper"], "mid") for k in range(10))
        mid += stripes + P(f"M{x},530 " + " ".join(f"q21,30 42,0" for _ in range(10)) + f" L{x + w},440 L{x},440 Z", "none", "mid")
        mid += "".join(C(x + 21 + k * 42, 530, 21, c if k % 2 == 0 else T["paper"], "mid") for k in range(10))
        mid += R(x + 90, 380, 240, 60, T["n1"], "mid", 10) + TXT(x + 210, 422, label, 32, c)
        mid += R(x + 10, 700, w - 20, 150, T["wood"], "mid", 8) + R(x, 690, w, 22, "#A06A46", "mid", 6)
        for k in range(5):
            mid += C(x + 70 + k * 70, 670, 22, [T["glow"], T["clay"], T["apricot"], T["sun"], T["warm"]][(k + i) % 5], "mid")
    mid += lantern_string(260, 50, -20, 1200, 90, 16, 1) + lantern_string(250, 60, 1200, W + 20, 90, 16, 2)
    near = R(-10, 850, W + 20, 240, T["n3"], "near")
    for x in range(0, W, 180):
        near += L(x, 852, x - 80, H, "#4A4F75", 2)
    near += lantern_string(30, 30, -40, 1300, 220, 22, 3) + lantern_string(40, 24, 1100, W + 40, 220, 22, 4)
    near += lamp(160, 880, 420, T["n1"], True) + lamp(2240, 880, 420, T["n1"], True)
    near += R(1960, 900, 140, 100, T["wood"], "near", 8) + R(2000, 860, 110, 60, "#A06A46", "near", 8)
    return {"far": svg(far, defs), "mid": svg(mid), "near": svg(near)}


def rooftop():
    defs = ('<linearGradient id="sky-dusk" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{T["n3"]}"/><stop offset="0.55" stop-color="#8E7CC3"/><stop offset="1" stop-color="#FFB38A"/></linearGradient>')
    far = f'<rect width="{W}" height="{GY}" fill="url(#sky-dusk)"/>'
    far += C(1200, 650, 160, T["sun"], "far", ' opacity="0.3"') + C(1200, 650, 100, T["sun"], "far")
    rnd = random.Random(2)
    far += "".join(C(rnd.randint(0, W), rnd.randint(0, 260), 2, "#FFFFFF", "far", ' opacity="0.6"') for _ in range(40))
    far += skyline(17, 700, "#4A4470", hmin=120, hmax=300, windows=(T["glow"], 0.18))
    far += R(1690, 240, 24, 470, "#4A4470", "far") + C(1702, 330, 44, "#4A4470", "far") + R(1698, 140, 8, 110, "#4A4470", "far")
    mid = R(120, 430, 140, 300, "#B9663F", "mid", 6) + R(100, 410, 180, 30, "#8C5038", "mid", 6)
    mid += R(1960, 380, 220, 260, "#6E6A78", "mid", 20) + R(2010, 640, 20, 120, "#6E6A78", "mid") + R(2110, 640, 20, 120, "#6E6A78", "mid")
    mid += L(500, 760, 500, 380, "#6E6A78", 6) + L(460, 420, 540, 420, "#6E6A78", 5) + L(470, 460, 530, 460, "#6E6A78", 5)
    mid += lantern_string(200, 50, -20, 1250, 110, 12, 5) + lantern_string(220, 40, 1150, W + 20, 110, 12, 6)
    mid += R(-10, 760, W + 20, 100, "#C9B8D6", "mid") + R(-10, 750, W + 20, 20, "#B3A2C2", "mid", 6)
    near = R(-10, 860, W + 20, 230, "#B08968", "near")
    for yy in range(890, H, 46):
        near += L(0, yy, W, yy, "#957052", 2)
    near += dots(1000, T["warm"])
    near_plain = near + plant(260, 1050, 1.2) + plant(420, 1040, 0.8, T["brand"])
    near_plain += P("M1900,1040 L1960,880 L2160,880 L2100,1040 Z", T["seafoam"], "near") + L(1950, 1040, 1980, 960, INK, 6) + L(2090, 1040, 2120, 960, INK, 6)
    board = (
        L(1660, 1050, 1720, 420, T["wood"], 12) + L(2020, 1050, 1960, 420, T["wood"], 12)
        + R(1600, 440, 480, 420, T["paper"], "near", 14) + R(1600, 440, 480, 60, T["brand"], "near", 14) + TXT(1840, 482, "My checklist", 30, "#FFFFFF")
        + "".join(R(1630, 528 + i * 52, 30, 30, "#FFFFFF", "near", 6) + P(f"M1634,{544 + i * 52} l8,8 l16,-18", "none", "near", f' stroke="{T["leaf"]}" stroke-width="5"') + TXT(1680, 552 + i * 52, item, 28, INK, 700, "start")
                  for i, item in enumerate(["Course", "Language", "Documents", "Apply", "Blocked account", "Visa"]))
    )
    return {"far": svg(far, defs), "mid": svg(mid), "near": svg(near_plain), "near-checklist": svg(near + plant(260, 1050, 1.2) + board)}


LOCATIONS = {
    "canal-street": (canal_street, "Canal-side street, morning", "day"),
    "study-room": (study_room, "Friend's room with a desk", "day"),
    "classroom": (classroom, "Language school classroom", "day"),
    "courtyard": (courtyard, "University courtyard", "day"),
    "office-counter": (office_counter, "Bank or visa office counter", "day"),
    "old-town": (old_town, "Historic old-town square", "day"),
    "countryside-train": (countryside_train, "Train through the countryside", "day"),
    "airport": (airport, "Airport arrivals hall", "day"),
    "night-market": (night_market, "Night market with lantern strings", "night"),
    "rooftop": (rooftop, "Rooftop at dusk", "night"),
}

# scene id -> (location, variant overrides, notes)
SCENE_MAP = {
    1: ("canal-street", {}), 2: ("canal-street", {}),
    3: ("study-room", {}), 4: ("classroom", {}),
    5: ("study-room", {"near": "near-documents"}), 6: ("study-room", {"near": "near-documents"}),
    7: ("courtyard", {}), 8: ("courtyard", {}),
    9: ("courtyard", {"far": "far-golden", "tint": "golden"}), 10: ("courtyard", {"far": "far-golden", "tint": "golden"}),
    11: ("study-room", {"cameraZoom": 1.6, "cameraFocus": [1705, 580]}),
    12: ("office-counter", {}), 13: ("office-counter", {"far": "far-visa"}),
    14: ("old-town", {}), 15: ("countryside-train", {}), 16: ("airport", {}),
    17: ("night-market", {}), 18: ("night-market", {}), 19: ("night-market", {}),
    20: ("rooftop", {"near": "near-checklist"}), 21: ("rooftop", {}), 22: ("airport", {}),
}


def main():
    manifest = {
        "size": [W, H], "frame": [1920, 1080], "frameOffsetX": (W - 1920) // 2,
        "groundY": GY, "feetY": 1010,
        "parallax": {"far": 0.25, "mid": 0.5, "near": 0.8},
        "slots": "Stack far, mid, near, then actors. Put actors that stand behind furniture (Otto behind the counter, Mira behind the train windows) between far and mid or between mid and near.",
        "locations": {}, "scenes": {},
    }
    for key, (fn, label, mode) in LOCATIONS.items():
        d = ROOT / key
        d.mkdir(parents=True, exist_ok=True)
        layers = fn()
        for name, content in layers.items():
            (d / f"{name}.svg").write_text(content)
        manifest["locations"][key] = {"label": label, "mode": mode, "files": sorted(f"{n}.svg" for n in layers)}
    for sid, (loc, over) in SCENE_MAP.items():
        manifest["scenes"][str(sid)] = {"location": loc, **{k: v for k, v in over.items()}}
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("built:", ", ".join(LOCATIONS))


if __name__ == "__main__":
    main()
