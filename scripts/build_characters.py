"""Generate the original cast as layered SVG parts, following
reference/style-guide.md (ink outlines, rounded-square heads, capsule limbs,
mitten hands, 6 mouths, 6 expressions).

Every part of a character shares one 600x1000 canvas (feet on y=960), so the
parts stack directly. Pivots for arms and head are in each rig.json.

Usage: python3 scripts/build_characters.py
"""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "characters"
W, H_CANVAS, GROUND, CX = 600, 1000, 960, 300
INK = "#2B2433"
SW = 4  # character outline (style guide: 4 px)
DETAIL = 2.5  # inner details
MOUTH_DARK = "#5A2230"
TONGUE = "#E46A6A"
BLUSH = "#F28C8C"

EXPRESSIONS = ["neutral", "happy", "confused", "thinking", "shouting", "disagreeing"]
MOUTHS = {
    "rest": "M, B, P and silence",
    "smile": "closed smile, resting happy",
    "ee": "E, I, S, T, D, N, K, G, Y",
    "aa": "A, H, loud or sung vowels",
    "oo": "O, U, W, Q",
    "ff": "F, V",
}

# ---------------------------------------------------------------------------
# Cast. Heights are in px on the 1080p stage (style guide lead = 760).
CAST = [
    dict(
        id="kavi", name="Kavi", role="Lead (sings as the Narrator)",
        H=760, head=0.34, aspect=1.08, radius=0.35,
        skin="#C68A5E", skin_dark="#A8704A",
        tw=190, bw=210, torso=0.28, leg_gap=40, leg_w=26, arm_w=24, arm_len=0.34,
        top="hoodie", top_col="#F2B33D", top_dark="#D9962A",
        bottom="trousers", bottom_col="#6E6A78", shoes="#2F6FDE",
        sleeves="long", hair="curly", hair_col="#2B2433",
        acc_head="glasses", acc_body=None, acc_back=None,
        default="happy", mouth_y=0.78,
        build="Medium, square shoulders; widest silhouette at the hoodie hem",
        personality="Warm, upbeat guide. Talks with both hands: points, waves, counts on fingers.",
        scenes="1-14, 16-22 (every scene except the train montage)",
    ),
    dict(
        id="mira", name="Mira", role="Friend (the student going to Germany)",
        H=690, head=0.35, aspect=1.0, radius=0.45,
        skin="#8D5A3B", skin_dark="#73462D",
        tw=160, bw=175, torso=0.27, leg_gap=34, leg_w=24, arm_w=21, arm_len=0.34,
        top="dungarees", top_col="#FFF9F0", top_dark="#A8D8C8",
        bottom="trousers", bottom_col="#A8D8C8", shoes="#FF8A3D",
        sleeves="short", hair="bob", hair_col="#241C28",
        acc_head=None, acc_body="crossbody", acc_back=None,
        default="happy", mouth_y=0.78,
        build="Compact and rounded; round head, short bob makes a wide helmet shape",
        personality="Curious, a little nervous at first, grows confident. Reacts more than talks.",
        scenes="2-22",
    ),
    dict(
        id="otto", name="Otto", role="Elder (bank officer, visa officer)",
        H=700, head=0.32, aspect=0.95, radius=0.30,
        skin="#F0C8A8", skin_dark="#D8A988",
        tw=190, bw=235, torso=0.30, leg_gap=42, leg_w=27, arm_w=24, arm_len=0.33,
        top="cardigan", top_col="#D9825B", top_dark="#B9663F",
        bottom="trousers", bottom_col="#7A5A44", shoes="#3A2E2A",
        sleeves="long", hair="bald_beard", hair_col="#D8D4CF",
        acc_head=None, acc_body="cane_bowtie", acc_back=None,
        default="neutral", mouth_y=0.70,
        build="Pear-shaped, wide at the hips; tall head, big white beard; walking stick",
        personality="Kind, precise, slow to smile. Stamps forms, peers over the counter.",
        scenes="12-13",
    ),
    dict(
        id="lena", name="Lena", role="Crowd: tall student",
        H=860, head=0.29, aspect=0.92, radius=0.35,
        skin="#F5D3B8", skin_dark="#DDB497",
        tw=160, bw=150, torso=0.36, leg_gap=28, leg_w=21, arm_w=19, arm_len=0.35,
        top="coat", top_col="#4E8550", top_dark="#3B6A3D",
        bottom="trousers", bottom_col="#3B3445", shoes="#8A5A3C",
        sleeves="long", hair="ponytail", hair_col="#B4532A",
        acc_head=None, acc_body="scarf", acc_back=None,
        default="neutral", mouth_y=0.78, freckles=True,
        build="Tallest and thinnest; long coat, long auburn ponytail",
        personality="Calm, friendly local. Gives directions, cheers in the chorus.",
        scenes="7-9, 17-19, 22",
    ),
    dict(
        id="sami", name="Sami", role="Crowd: young teen",
        H=540, head=0.40, aspect=1.05, radius=0.38,
        skin="#5E3A26", skin_dark="#4A2C1C",
        tw=150, bw=155, torso=0.26, leg_gap=30, leg_w=22, arm_w=19, arm_len=0.31,
        top="tee", top_col="#2F6FDE", top_dark="#FFF9F0",
        bottom="shorts", bottom_col="#6E6A78", shoes="#E0662B",
        sleeves="short", hair="cap", hair_col="#1E1512",
        acc_head=None, acc_body="backpack_straps", acc_back="backpack",
        default="happy", mouth_y=0.78,
        build="Shortest; big head, oversized backpack, cap",
        personality="Energetic, jumps on beats, always first to wave.",
        scenes="7-8, 17-19, 22",
    ),
    dict(
        id="noor", name="Noor", role="Crowd: student",
        H=720, head=0.33, aspect=1.0, radius=0.38,
        skin="#D9A27A", skin_dark="#BF8762",
        tw=170, bw=195, torso=0.40, leg_gap=34, leg_w=23, arm_w=21, arm_len=0.34,
        top="tunic", top_col="#3FA39C", top_dark="#2F837D",
        bottom="trousers", bottom_col="#D9D2C7", shoes="#6C4A8A",
        sleeves="long", hair="hijab", hair_col="#6C4A8A",
        acc_head=None, acc_body="tote", acc_back=None,
        default="happy", mouth_y=0.78, no_ears=True,
        build="Soft A-line silhouette; headscarf and long tunic, tote bag",
        personality="Organised, carries books, nods along and claps.",
        scenes="7-9, 17-19",
    ),
    dict(
        id="tomas", name="Tomas", role="Crowd: student",
        H=790, head=0.30, aspect=1.15, radius=0.33,
        skin="#E2B48F", skin_dark="#C79670",
        tw=255, bw=235, torso=0.30, leg_gap=50, leg_w=32, arm_w=30, arm_len=0.33,
        top="flannel", top_col="#C94C3C", top_dark="#9E3529",
        bottom="trousers", bottom_col="#3E5C8A", shoes="#8A5A3C",
        sleeves="long", hair="beanie", hair_col="#7A4A2A",
        acc_head=None, acc_body="headphones", acc_back=None,
        default="happy", mouth_y=0.72,
        build="Broadest; wide head and shoulders, beanie with pompom, short beard",
        personality="Laid-back, big gestures, sings the loudest.",
        scenes="7-8, 17-19, 22",
    ),
    dict(
        id="priya", name="Priya", role="Crowd: student",
        H=740, head=0.32, aspect=0.95, radius=0.36,
        skin="#A86B47", skin_dark="#8C5536",
        tw=165, bw=160, torso=0.24, leg_gap=30, leg_w=22, arm_w=20, arm_len=0.34,
        top="blouse", top_col="#C8B6E2", top_dark="#5B3B6E",
        bottom="skirt", bottom_col="#5B3B6E", shoes="#D9825B",
        sleeves="short", hair="bun", hair_col="#1B1416",
        acc_head="earrings", acc_body="camera", acc_back=None,
        default="happy", mouth_y=0.78,
        build="Slim with a high bun (adds height); flared midi skirt; camera on a strap",
        personality="Takes photos of everything, points things out to the others.",
        scenes="7-9, 17-19, 22",
    ),
]


# ---------------------------------------------------------------------------
# Small drawing helpers
def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def svg(body, defs=""):
    d = f"<defs>{defs}</defs>" if defs else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H_CANVAS}" '
        f'width="{W}" height="{H_CANVAS}">{d}{body}</svg>\n'
    )


def union(shapes, fill, sw=SW):
    """Outline a group of overlapping shapes as one silhouette: draw every shape
    with a fat ink stroke, then every shape filled on top."""
    under = "".join(
        s.replace("/>", f' fill="{INK}" stroke="{INK}" stroke-width="{f(sw * 2)}" stroke-linejoin="round"/>', 1)
        for s in shapes
    )
    over = "".join(s.replace("/>", f' fill="{fill}"/>', 1) for s in shapes)
    return f"<g>{under}{over}</g>"


def shape(s, fill, sw=SW, extra=""):
    return s.replace(
        "/>", f' fill="{fill}" stroke="{INK}" stroke-width="{f(sw)}" stroke-linejoin="round" stroke-linecap="round"{extra}/>', 1
    )


def ellipse(cx, cy, rx, ry, rot=0):
    t = f' transform="rotate({f(rot)} {f(cx)} {f(cy)})"' if rot else ""
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}"{t}/>'


def circle(cx, cy, r):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"/>'


def rect(x, y, w, h, rx=0):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}"/>'


def path(d):
    return f'<path d="{d}"/>'


def line(x1, y1, x2, y2, col=INK, w=DETAIL):
    return (
        f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{col}" '
        f'stroke-width="{f(w)}" stroke-linecap="round"/>'
    )


def stroke_path(d, col=INK, w=DETAIL, extra=""):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'


def capsule(x1, y1, x2, y2, width, fill):
    """Outlined capsule (limb) made of two round-capped strokes."""
    return line(x1, y1, x2, y2, INK, width + 2 * SW) + line(x1, y1, x2, y2, fill, width)


def rounded_poly(points, r):
    """Closed path through points with every corner rounded by radius r."""
    n = len(points)
    d = []
    for i in range(n):
        p0, p1, p2 = points[i - 1], points[i], points[(i + 1) % n]
        def toward(a, b, dist):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            dist = min(dist, L / 2)
            return (a[0] + dx / L * dist, a[1] + dy / L * dist)
        a = toward(p1, p0, r)
        b = toward(p1, p2, r)
        d.append(f"{'M' if i == 0 else 'L'}{f(a[0])},{f(a[1])} Q{f(p1[0])},{f(p1[1])} {f(b[0])},{f(b[1])}")
    return path(" ".join(d) + " Z")


# ---------------------------------------------------------------------------
# Geometry for one character
def geo(c):
    H = c["H"]
    g = {}
    g["top"] = GROUND - H
    g["hh"] = hh = H * c["head"]
    g["hw"] = hw = hh * c["aspect"]
    g["x0"] = CX - hw / 2
    g["y0"] = g["top"]
    g["k"] = hh / 258  # scale for facial features (lead head = 258 px)
    g["head_bottom"] = g["y0"] + hh
    g["tT"] = g["head_bottom"] + H * 0.02
    g["tB"] = g["tT"] + H * c["torso"]
    g["eye_y"] = g["y0"] + hh * 0.5
    g["eye_dx"] = hw * 0.2
    g["mouth_y"] = g["y0"] + hh * c["mouth_y"]
    g["shoulder_y"] = g["tT"] + c["arm_w"] * 0.7
    g["shoulder_dx"] = c["tw"] / 2 - c["arm_w"] * 0.35
    g["arm_len"] = H * c["arm_len"]
    g["arm_angle"] = 9
    g["ankle_y"] = GROUND - 14
    return g


def arm_hand_point(c, g, side):
    a = math.radians(g["arm_angle"])
    px = CX + side * g["shoulder_dx"]
    return px + side * g["arm_len"] * math.sin(a), g["shoulder_y"] + g["arm_len"] * math.cos(a)


# ---------------------------------------------------------------------------
# Parts
def part_shadow(c, g):
    rx = max(c["tw"], c["bw"]) * 0.62
    return svg(f'<ellipse cx="{CX}" cy="{GROUND + 2}" rx="{f(rx)}" ry="14" fill="{INK}" opacity="0.18"/>')


def part_head(c, g):
    x0, y0, hw, hh, k = g["x0"], g["y0"], g["hw"], g["hh"], g["k"]
    out = []
    if not c.get("no_ears"):
        er = hh * 0.1
        for s in (-1, 1):
            ex = CX + s * hw / 2
            out.append(shape(circle(ex, y0 + hh * 0.55, er), c["skin"]))
            out.append(stroke_path(f"M{f(ex - s * er * 0.1)},{f(y0 + hh * 0.5)} q{f(s * er * 0.5)},{f(er * 0.3)} 0,{f(er * 0.8)}", c["skin_dark"], DETAIL * 1.2))
    out.append(shape(rect(x0, y0, hw, hh, min(hw, hh) * c["radius"]), c["skin"]))
    # nose: small curve under the eyes
    ny = g["eye_y"] + 36 * k
    out.append(stroke_path(f"M{f(CX - 6 * k)},{f(ny - 8 * k)} q{f(8 * k)},{f(10 * k)} {f(-2 * k)},{f(14 * k)}", c["skin_dark"], 3.5 * k))
    if c.get("freckles"):
        for s in (-1, 1):
            for dx, dy in ((0, 0), (12, 6), (-10, 8), (4, 14)):
                out.append(f'<circle cx="{f(CX + s * (g["eye_dx"] + dx * k))}" cy="{f(g["eye_y"] + (42 + dy) * k)}" r="{f(2.6 * k)}" fill="#C98A62"/>')
    return svg("".join(out))


def part_body(c, g):
    tT, tB, tw, bw = g["tT"], g["tB"], c["tw"], c["bw"]
    out = []
    # legs
    hip_y = tB - 12
    for s in (-1, 1):
        x = CX + s * c["leg_gap"]
        leg_col = c["bottom_col"] if c["bottom"] == "trousers" else c["skin"]
        out.append(capsule(x, hip_y, x + s * 2, g["ankle_y"] - 8, c["leg_w"], leg_col))
        if c["bottom"] == "trousers":  # hem line
            out.append(line(x - c["leg_w"] / 2 + 2, g["ankle_y"] - 22, x + c["leg_w"] / 2 + 2, g["ankle_y"] - 22, INK, DETAIL))
    # shorts / skirt over the legs
    if c["bottom"] == "shorts":
        out.append(shape(rounded_poly([(CX - bw / 2 + 4, tB - 20), (CX + bw / 2 - 4, tB - 20), (CX + bw / 2 + 2, tB + 70), (CX + 6, tB + 70), (CX, tB + 40), (CX - 6, tB + 70), (CX - bw / 2 - 2, tB + 70)], 10), c["bottom_col"]))
    if c["bottom"] == "skirt":
        sk = (g["ankle_y"] - tB) * 0.72
        out.append(shape(rounded_poly([(CX - bw / 2, tB - 20), (CX + bw / 2, tB - 20), (CX + bw / 2 + 50, tB + sk), (CX - bw / 2 - 50, tB + sk)], 16), c["bottom_col"]))
        for dx in (-40, 0, 40):
            out.append(line(CX + dx * 0.6, tB + 10, CX + dx * 1.3, tB + sk - 8, "#4A2F5A", DETAIL))
    # feet
    for s in (-1, 1):
        x = CX + s * (c["leg_gap"] + 12)
        out.append(shape(ellipse(x, GROUND - 12, 32, 14), c["shoes"]))
        out.append(f'<path d="M{f(x - 26)},{f(GROUND - 6)} L{f(x + 26)},{f(GROUND - 6)}" stroke="#FFF9F0" stroke-width="3" stroke-linecap="round"/>')
    # neck
    nw = g["hw"] * 0.26
    out.append(shape(rect(CX - nw / 2, g["head_bottom"] - 20, nw, tT - g["head_bottom"] + 34, 6), c["skin_dark"]))
    # torso
    long_bottom = c["top"] in ("coat", "tunic")
    torso = rounded_poly([(CX - tw / 2, tT), (CX + tw / 2, tT), (CX + bw / 2, tB), (CX - bw / 2, tB)], 26)
    out.append(shape(torso, c["top_col"]))
    out.append(top_details(c, g, nw))
    return svg("".join(out))


def top_details(c, g, nw):
    tT, tB, tw, bw = g["tT"], g["tB"], c["tw"], c["bw"]
    th = tB - tT
    o = []
    style = c["top"]
    if style == "hoodie":
        # hood rim around the neck, drawstrings, kangaroo pocket, hem band
        d = f"M{f(CX - nw * 1.3)},{f(tT + 2)} Q{f(CX)},{f(tT + 48)} {f(CX + nw * 1.3)},{f(tT + 2)}"
        o.append(stroke_path(d, INK, 22) + stroke_path(d, c["top_dark"], 14))
        for s in (-1, 1):
            o.append(line(CX + s * 12, tT + 26, CX + s * 14, tT + 70, INK, DETAIL))
            o.append(f'<circle cx="{f(CX + s * 14)}" cy="{f(tT + 72)}" r="4" fill="{INK}"/>')
        o.append(shape(rounded_poly([(CX - tw * 0.3, tT + th * 0.55), (CX + tw * 0.3, tT + th * 0.55), (CX + tw * 0.36, tB - 22), (CX - tw * 0.36, tB - 22)], 12), c["top_dark"], DETAIL))
        o.append(shape(rect(CX - bw / 2 + 6, tB - 22, bw - 12, 18, 8), c["top_dark"], DETAIL))
    elif style == "dungarees":
        bib_w = tw * 0.56
        o.append(shape(rect(CX - bib_w / 2, tT + th * 0.38, bib_w, th * 0.62 + 4, 10), c["top_dark"]))
        o.append(shape(rect(CX - 20, tT + th * 0.48, 40, 26, 6), c["top_dark"], DETAIL))
        for s in (-1, 1):
            o.append(capsule(CX + s * bib_w * 0.38, tT + th * 0.4, CX + s * tw * 0.36, tT + 6, 10, c["top_dark"]))
            o.append(f'<circle cx="{f(CX + s * bib_w * 0.38)}" cy="{f(tT + th * 0.42)}" r="6" fill="#FFD36E" stroke="{INK}" stroke-width="2"/>')
    elif style == "cardigan":
        o.append(shape(path(f"M{f(CX - 34)},{f(tT)} L{f(CX + 34)},{f(tT)} L{f(CX)},{f(tT + th * 0.55)} Z"), "#FFF9F0", DETAIL))
        for s in (-1, 1):
            o.append(stroke_path(f"M{f(CX + s * 34)},{f(tT)} L{f(CX + s * 4)},{f(tT + th * 0.55)} L{f(CX + s * 4)},{f(tB)}", INK, DETAIL))
            o.append(shape(rect(CX + s * (bw * 0.28) - 22, tT + th * 0.62, 44, 34, 6), c["top_dark"], DETAIL))
        for i in range(3):
            o.append(f'<circle cx="{f(CX + 14)}" cy="{f(tT + th * (0.62 + i * 0.12))}" r="5" fill="#FFF9F0" stroke="{INK}" stroke-width="2"/>')
    elif style == "coat":
        for s in (-1, 1):
            o.append(shape(path(f"M{f(CX + s * 8)},{f(tT)} L{f(CX + s * tw * 0.36)},{f(tT)} L{f(CX + s * tw * 0.2)},{f(tT + th * 0.3)} Z"), c["top_dark"], DETAIL))
        o.append(line(CX, tT + th * 0.1, CX, tB - 6, INK, DETAIL))
        o.append(shape(rect(CX - tw * 0.5 + 2, tT + th * 0.46, tw - 4, 18, 6), c["top_dark"], DETAIL))
        o.append(shape(rect(CX - 14, tT + th * 0.46 - 2, 28, 22, 4), "#FFD36E", DETAIL))
    elif style == "tee":
        o.append(shape(rect(CX - bw / 2 + 4, tT + th * 0.42, bw - 8, 20, 4), c["top_dark"], DETAIL))
        o.append(stroke_path(f"M{f(CX - 26)},{f(tT + 2)} Q{f(CX)},{f(tT + 26)} {f(CX + 26)},{f(tT + 2)}", INK, DETAIL))
    elif style == "tunic":
        o.append(stroke_path(f"M{f(CX - 30)},{f(tT + 2)} Q{f(CX)},{f(tT + 34)} {f(CX + 30)},{f(tT + 2)}", INK, DETAIL))
        for i in range(4):
            y = tT + th * (0.2 + i * 0.07)
            o.append(f'<circle cx="{CX}" cy="{f(y)}" r="4" fill="#FFD36E" stroke="{INK}" stroke-width="2"/>')
        o.append(stroke_path(f"M{f(CX - bw / 2 + 8)},{f(tB - 30)} L{f(CX + bw / 2 - 8)},{f(tB - 30)}", c["top_dark"], 8))
    elif style == "flannel":
        clip = f'<clipPath id="{c["id"]}-shirt"><path d="M{f(CX - c["tw"] / 2)},{f(tT)} L{f(CX + c["tw"] / 2)},{f(tT)} L{f(CX + bw / 2)},{f(tB)} L{f(CX - bw / 2)},{f(tB)} Z"/></clipPath>'
        lines = "".join(line(x, tT, x, tB, c["top_dark"], 7) for x in range(int(CX - tw / 2) + 20, int(CX + tw / 2), 38))
        lines += "".join(line(CX - tw, y, CX + tw, y, c["top_dark"], 7) for y in range(int(tT) + 30, int(tB), 38))
        o.append(f'<defs>{clip}</defs><g clip-path="url(#{c["id"]}-shirt)" opacity="0.55">{lines}</g>')
        o.append(shape(path(f"M{f(CX - 30)},{f(tT)} L{f(CX + 30)},{f(tT)} L{f(CX)},{f(tT + 40)} Z"), "#FFF9F0", DETAIL))
        o.append(line(CX, tT + 40, CX, tB - 6, INK, DETAIL))
        o.append(shape(rect(CX - tw * 0.36, tT + 44, 40, 34, 5), c["top_col"], DETAIL))
    elif style == "blouse":
        o.append(stroke_path(f"M{f(CX - 30)},{f(tT + 2)} Q{f(CX)},{f(tT + 30)} {f(CX + 30)},{f(tT + 2)}", INK, DETAIL))
        for x in (CX - 30, CX, CX + 30):
            o.append(f'<circle cx="{f(x)}" cy="{f(tT + (tB - tT) * 0.55)}" r="5" fill="#FFF9F0"/>')
    return "".join(o)


def part_arm(c, g, side):
    """side -1 = viewer's left, +1 = viewer's right. Drawn hanging at the rest
    angle; rotate around the shoulder pivot (rig.json) to pose it."""
    px, py = CX + side * g["shoulder_dx"], g["shoulder_y"]
    L, w = g["arm_len"], c["arm_w"]
    k = g["k"]
    mid = L * (0.5 if c["sleeves"] == "short" else 0.82)
    sleeve = c["top_col"] if c["top"] not in ("dungarees",) else "#FFF9F0"
    if c["top"] == "blouse":
        sleeve = c["top_col"]
    o = []
    o.append(line(0, 0, 0, L - 8, INK, w + 2 * SW))  # outline of whole arm
    o.append(line(0, 0, 0, mid, sleeve, w))
    o.append(line(0, mid, 0, L - 8, c["skin"] if c["sleeves"] == "short" else c["skin"], w * 0.9))
    o.append(line(-w / 2 - 1, mid, w / 2 + 1, mid, INK, DETAIL + 0.5))  # cuff
    if c["sleeves"] == "long":  # cuff band
        o.append(line(-w / 2, mid - 8, w / 2, mid - 8, c["top_dark"] if c["top"] != "flannel" else INK, 6))
    # mitten hand: palm + thumb (toward the body), two finger grooves
    hs = max(1.0, k) * 1.0
    thumb_x = -side * 15 * hs
    o.append(union([ellipse(0, L + 6 * hs, 19 * hs, 23 * hs), ellipse(thumb_x, L - 4 * hs, 7 * hs, 13 * hs, side * 30)], c["skin"]))
    o.append(line(-6 * hs, L + 18 * hs, -6 * hs, L + 28 * hs, INK, DETAIL))
    o.append(line(5 * hs, L + 18 * hs, 5 * hs, L + 28 * hs, INK, DETAIL))
    return svg(f'<g transform="translate({f(px)} {f(py)}) rotate({f(-side * g["arm_angle"])})">{"".join(o)}</g>')


def eye_parts(c, g, expr):
    """Expression layer: eyes, brows, cheeks. Eye shape stays the same."""
    k, ey, edx = g["k"], g["eye_y"], g["eye_dx"]
    rx, ry, pr = 22 * k, 28 * k, 9 * k
    brow_y = ey - 46 * k
    blen = 50 * k
    # per expression: pupil offset, pupil radius scale, brows (inner_dy, outer_dy, curve) per side, extras
    E = {
        "neutral": dict(p=(0, 0), ps=1, brows={-1: (0, 0, -4), 1: (0, 0, -4)}),
        "happy": dict(p=(0, -3), ps=1, brows={-1: (-12, -6, -10), 1: (-12, -6, -10)}, blush=True),
        "confused": dict(p=(-6, -6), ps=1, brows={-1: (-16, -22, -8), 1: (6, 2, 2)}),
        "thinking": dict(p=(8, -12), ps=1, brows={-1: (4, 2, -2), 1: (-12, -18, -8)}),
        "shouting": dict(p=(0, 2), ps=0.8, brows={-1: (14, -10, 0), 1: (14, -10, 0)}),
        "disagreeing": dict(p=(-8, 2), ps=1, brows={-1: (8, 4, 0), 1: (8, 4, 0)}, lids=0.45),
    }[expr]
    o, defs = [], []
    for s in (-1, 1):
        ex = CX + s * edx
        cid = f"{c['id']}-{expr}-eye{'L' if s < 0 else 'R'}"
        defs.append(f'<clipPath id="{cid}">{ellipse(ex, ey, rx, ry)}</clipPath>')
        o.append(ellipse(ex, ey, rx, ry).replace("/>", ' fill="#FFFFFF"/>'))
        px, py = E["p"]
        o.append(f'<circle cx="{f(ex + px * k)}" cy="{f(ey + py * k)}" r="{f(pr * E["ps"])}" fill="{INK}"/>')
        o.append(f'<circle cx="{f(ex + px * k + 3 * k)}" cy="{f(ey + py * k - 3 * k)}" r="{f(2.6 * k)}" fill="#FFFFFF"/>')
        if E.get("lids"):
            ly = ey - ry + 2 * ry * E["lids"]
            o.append(f'<g clip-path="url(#{cid})"><rect x="{f(ex - rx)}" y="{f(ey - ry - 2)}" width="{f(2 * rx)}" height="{f(ly - (ey - ry) + 2)}" fill="{c["skin"]}"/>{line(ex - rx, ly, ex + rx, ly, INK, 3 * k)}</g>')
        o.append(ellipse(ex, ey, rx, ry).replace("/>", f' fill="none" stroke="{INK}" stroke-width="{f(3 * k)}"/>'))
        inner_dy, outer_dy, curve = E["brows"][s]
        ix, ox = ex - s * blen / 2, ex + s * blen / 2
        iy, oy = brow_y + inner_dy * k, brow_y + outer_dy * k
        o.append(stroke_path(f"M{f(ox)},{f(oy)} Q{f(ex)},{f(min(iy, oy) + curve * k)} {f(ix)},{f(iy)}", INK, 8 * k))
        if E.get("blush"):
            o.append(f'<ellipse cx="{f(ex + s * 14 * k)}" cy="{f(ey + 44 * k)}" rx="{f(18 * k)}" ry="{f(10 * k)}" fill="{BLUSH}" opacity="0.45"/>')
    return svg("".join(o), "".join(defs))


def mouth_part(c, g, m):
    k, my = g["k"], g["mouth_y"]
    t = f'transform="translate({f(CX)} {f(my)}) scale({f(k)})"'
    sw = 3.2
    if m == "rest":
        body = stroke_path("M-18,0 Q0,6 18,0", INK, 4)
    elif m == "smile":
        body = stroke_path("M-28,-6 Q0,22 28,-6", INK, 4.5) + stroke_path("M-32,-9 l6,4 M32,-9 l-6,4", INK, 3)
    elif m == "ee":
        body = (
            '<defs><clipPath id="%s-ee"><rect x="-27" y="-9" width="54" height="20" rx="10"/></clipPath></defs>' % c["id"]
            + f'<rect x="-27" y="-9" width="54" height="20" rx="10" fill="{MOUTH_DARK}"/>'
            + f'<g clip-path="url(#{c["id"]}-ee)"><rect x="-27" y="-10" width="54" height="9" fill="#FFFFFF"/></g>'
            + f'<rect x="-27" y="-9" width="54" height="20" rx="10" fill="none" stroke="{INK}" stroke-width="{sw}"/>'
        )
    elif m == "aa":
        d = "M-26,-6 L26,-6 Q28,36 0,36 Q-28,36 -26,-6 Z"
        body = (
            f'<defs><clipPath id="{c["id"]}-aa"><path d="{d}"/></clipPath></defs>'
            + f'<path d="{d}" fill="{MOUTH_DARK}"/>'
            + f'<g clip-path="url(#{c["id"]}-aa)"><rect x="-30" y="-8" width="60" height="10" fill="#FFFFFF"/><ellipse cx="0" cy="34" rx="16" ry="11" fill="{TONGUE}"/></g>'
            + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'
        )
    elif m == "oo":
        body = (
            f'<ellipse cx="0" cy="4" rx="12" ry="15" fill="{MOUTH_DARK}" stroke="{INK}" stroke-width="{sw}"/>'
            + f'<ellipse cx="0" cy="12" rx="6" ry="4" fill="{TONGUE}"/>'
        )
    elif m == "ff":
        body = (
            f'<rect x="-14" y="-10" width="28" height="11" rx="3" fill="#FFFFFF" stroke="{INK}" stroke-width="2.5"/>'
            + stroke_path("M-22,2 Q0,9 22,2", INK, 4)
        )
    return svg(f"<g {t}>{body}</g>")


def part_hair(c, g, back=False):
    x0, y0, hw, hh, col = g["x0"], g["y0"], g["hw"], g["hh"], c["hair_col"]
    style = c["hair"]
    o = []
    if style == "curly" and not back:
        cy = y0 + hh * 0.22
        circles = [circle(CX + hw * 0.47 * math.cos(math.radians(a)), cy + hh * 0.3 * math.sin(math.radians(a)), hw * 0.15) for a in range(180, 361, 22)]
        circles.append(ellipse(CX, y0 + hh * 0.04, hw * 0.48, hh * 0.17))
        o.append(union(circles, col))
        for a in (210, 250, 290, 330):  # curl highlights
            x = CX + hw * 0.3 * math.cos(math.radians(a))
            y = y0 + hh * 0.12 + hh * 0.15 * math.sin(math.radians(a))
            o.append(stroke_path(f"M{f(x - 8)},{f(y)} q8,-10 16,0", "#4A3F55", 3))
    elif style == "bob":
        if back:
            o.append(shape(rect(x0 - 18, y0 - 12, hw + 36, hh * 0.86, hw * 0.42), col))
        else:
            o.append(union([ellipse(CX, y0 + hh * 0.08, hw * 0.53, hh * 0.18), rect(x0 - 16, y0 + hh * 0.05, 32, hh * 0.62, 14), rect(x0 + hw - 16, y0 + hh * 0.05, 32, hh * 0.62, 14)], col))
            o.append(shape(rect(x0 + hw * 0.66, y0 + hh * 0.13, 44, 13, 6), "#2F6FDE", DETAIL, f' transform="rotate(-18 {f(x0 + hw * 0.66)} {f(y0 + hh * 0.13)})"'))
    elif style == "bald_beard" and not back:
        o.append(f'<ellipse cx="{f(CX - hw * 0.18)}" cy="{f(y0 + hh * 0.1)}" rx="{f(hw * 0.14)}" ry="{f(hh * 0.05)}" fill="#FFFFFF" opacity="0.45" transform="rotate(-20 {f(CX - hw * 0.18)} {f(y0 + hh * 0.1)})"/>')
        for s in (-1, 1):
            o.append(union([ellipse(CX + s * (hw / 2 - 6), y0 + hh * 0.36, 20, 30)], col))
        my = g["mouth_y"]
        beard = [
            ellipse(CX, y0 + hh * 1.0, hw * 0.44, hh * 0.18),
            ellipse(x0 + 22, y0 + hh * 0.74, 22, hh * 0.24, 8),
            ellipse(x0 + hw - 22, y0 + hh * 0.74, 22, hh * 0.24, -8),
            ellipse(CX, my + 26 * g["k"] + hh * 0.08, hw * 0.4, hh * 0.08),
        ]
        o.append(union(beard, col))
        o.append(union([ellipse(CX - 18 * g["k"], my - 12 * g["k"], 24 * g["k"], 10 * g["k"], -8), ellipse(CX + 18 * g["k"], my - 12 * g["k"], 24 * g["k"], 10 * g["k"], 8)], col, 3))
    elif style == "ponytail":
        if back:
            o.append(union([
                ellipse(CX, y0 + hh * 0.3, hw * 0.56, hh * 0.36),
                ellipse(CX + hw * 0.5, y0 + hh * 0.3, hw * 0.16, hh * 0.18),
                ellipse(CX + hw * 0.62, y0 + hh * 0.7, hw * 0.15, hh * 0.28, -10),
                ellipse(CX + hw * 0.6, y0 + hh * 1.08, hw * 0.1, hh * 0.2, -14),
            ], col))
        else:
            o.append(union([ellipse(CX + hw * 0.06, y0 + hh * 0.1, hw * 0.54, hh * 0.18), ellipse(CX - hw * 0.26, y0 + hh * 0.2, hw * 0.3, hh * 0.1, -22)], col))
            o.append(shape(circle(CX + hw * 0.5, y0 + hh * 0.3, 11), "#FFD36E", DETAIL))
    elif style == "cap":
        if not back:
            curls = []
            for s in (-1, 1):
                for dy in (0.26, 0.4):
                    curls.append(circle(CX + s * (hw / 2 - 10), y0 + hh * dy, 15))
            o.append(union(curls, col))
            base = y0 + hh * 0.26
            o.append(shape(path(f"M{f(x0 - 10)},{f(base)} A{f(hw / 2 + 10)},{f(hh * 0.36)} 0 0 1 {f(x0 + hw + 10)},{f(base)} Z"), "#FF8A3D"))
            o.append(stroke_path(f"M{f(CX)},{f(base - hh * 0.36)} L{f(CX)},{f(base)}", INK, DETAIL))
            o.append(shape(ellipse(CX + hw * 0.18, base, hw * 0.46, hh * 0.06), "#E0662B"))
            o.append(shape(circle(CX, base - hh * 0.36, 9), "#E0662B", DETAIL))
    elif style == "hijab":
        if back:
            drape_top = y0 + hh * 0.7
            o.append(union([
                ellipse(CX, y0 + hh * 0.48, hw * 0.64, hh * 0.62),
                rect(CX - c["tw"] * 0.44, drape_top, c["tw"] * 0.88, g["tT"] + 80 - drape_top, 40),
            ], col))
        else:
            d = (
                f"M{f(CX - hw * 0.62)},{f(y0 + hh * 0.46)} a{f(hw * 0.62)},{f(hh * 0.6)} 0 1,1 {f(hw * 1.24)},0 a{f(hw * 0.62)},{f(hh * 0.6)} 0 1,1 {f(-hw * 1.24)},0 Z "
                f"M{f(CX - hw * 0.44)},{f(y0 + hh * 0.57)} a{f(hw * 0.44)},{f(hh * 0.48)} 0 1,0 {f(hw * 0.88)},0 a{f(hw * 0.44)},{f(hh * 0.48)} 0 1,0 {f(-hw * 0.88)},0 Z"
            )
            o.append(f'<path d="{d}" fill="{col}" fill-rule="evenodd" stroke="{INK}" stroke-width="{SW}"/>')
            o.append(stroke_path(f"M{f(CX - hw * 0.5)},{f(y0 + hh * 0.2)} Q{f(CX)},{f(y0 - hh * 0.02)} {f(CX + hw * 0.5)},{f(y0 + hh * 0.2)}", "#4F3466", 3))
    elif style == "beanie" and not back:
        o.append(union([rect(x0 + 2, y0 + hh * 0.3, 26, hh * 0.42, 12), rect(x0 + hw - 28, y0 + hh * 0.3, 26, hh * 0.42, 12), ellipse(CX, y0 + hh * 0.98, hw * 0.42, hh * 0.13)], col))
        base = y0 + hh * 0.27
        o.append(shape(circle(CX, y0 - hh * 0.13, 24), "#FFF9F0"))
        o.append(shape(path(f"M{f(x0 - 6)},{f(base)} A{f(hw / 2 + 6)},{f(hh * 0.4)} 0 0 1 {f(x0 + hw + 6)},{f(base)} Z"), "#4E8550"))
        for i in range(1, 6):
            x = x0 + hw * i / 6
            o.append(line(x, base - hh * 0.02, x, base - hh * 0.22 * math.sin(math.pi * i / 6) - 4, "#3B6A3D", 4))
        o.append(shape(rect(x0 - 10, base - 6, hw + 20, hh * 0.13, 12), "#3B6A3D"))
    elif style == "bun":
        if back:
            o.append(union([circle(CX, y0 - hh * 0.06, hh * 0.17), ellipse(CX, y0 + hh * 0.3, hw * 0.55, hh * 0.34)], col))
            o.append(stroke_path(f"M{f(CX - hh * 0.12)},{f(y0 - hh * 0.06)} q{f(hh * 0.12)},{f(-hh * 0.1)} {f(hh * 0.24)},0", "#3A2C30", 3))
        else:
            o.append(union([ellipse(CX, y0 + hh * 0.1, hw * 0.53, hh * 0.18), rect(x0 - 8, y0 + hh * 0.08, 24, hh * 0.3, 10), rect(x0 + hw - 16, y0 + hh * 0.08, 24, hh * 0.3, 10)], col))
            o.append(stroke_path(f"M{f(CX + 4)},{f(y0 - 2)} L{f(CX + 10)},{f(y0 + hh * 0.2)}", "#3A2C30", 3))
            o.append(shape(rect(CX - 34, y0 - hh * 0.11, 68, 12, 6), "#FFD36E", DETAIL))
    return svg("".join(o)) if o else None


def part_acc_head(c, g):
    k, ey, edx = g["k"], g["eye_y"], g["eye_dx"]
    o = []
    if c["acc_head"] == "glasses":
        r = 34 * k
        for s in (-1, 1):
            o.append(f'<circle cx="{f(CX + s * edx)}" cy="{f(ey)}" r="{f(r)}" fill="#FFFFFF" fill-opacity="0.12" stroke="{INK}" stroke-width="{f(5 * k)}"/>')
            o.append(stroke_path(f"M{f(CX + s * (edx + r))},{f(ey - 4 * k)} L{f(CX + s * g['hw'] * 0.5)},{f(ey - 10 * k)}", INK, 4 * k))
        o.append(stroke_path(f"M{f(CX - edx + r)},{f(ey - 4 * k)} Q{f(CX)},{f(ey - 18 * k)} {f(CX + edx - r)},{f(ey - 4 * k)}", INK, 4 * k))
    elif c["acc_head"] == "earrings":
        for s in (-1, 1):
            o.append(f'<circle cx="{f(CX + s * g["hw"] * 0.5)}" cy="{f(g["y0"] + g["hh"] * 0.72)}" r="{f(14 * k)}" fill="none" stroke="{INK}" stroke-width="{f(7 * k)}"/>')
            o.append(f'<circle cx="{f(CX + s * g["hw"] * 0.5)}" cy="{f(g["y0"] + g["hh"] * 0.72)}" r="{f(14 * k)}" fill="none" stroke="#FFD36E" stroke-width="{f(3.5 * k)}"/>')
    return svg("".join(o)) if o else None


def part_acc_body(c, g):
    tT, tB, tw, bw = g["tT"], g["tB"], c["tw"], c["bw"]
    acc = c["acc_body"]
    o = []
    if acc == "crossbody":
        bx, by = CX + bw * 0.36, tB - 30
        o.append(capsule(CX - tw * 0.38, tT + 8, bx, by, 8, "#FF8A3D"))
        o.append(shape(rect(bx - 30, by - 10, 60, 46, 12), "#FF8A3D"))
        o.append(stroke_path(f"M{f(bx - 30)},{f(by + 6)} Q{f(bx)},{f(by + 22)} {f(bx + 30)},{f(by + 6)}", INK, DETAIL))
    elif acc == "cane_bowtie":
        hx, hy = arm_hand_point(c, g, 1)
        o.append(capsule(hx + 2, hy + 4, hx + 14, GROUND - 6, 10, "#8A5A3C"))
        o.append(stroke_path(f"M{f(hx - 22)},{f(hy + 10)} Q{f(hx - 20)},{f(hy - 22)} {f(hx + 4)},{f(hy - 8)}", INK, 18) + stroke_path(f"M{f(hx - 22)},{f(hy + 10)} Q{f(hx - 20)},{f(hy - 22)} {f(hx + 4)},{f(hy - 8)}", "#8A5A3C", 10))
        y = tT + 8
        o.append(shape(path(f"M{f(CX)},{f(y)} L{f(CX - 26)},{f(y - 14)} L{f(CX - 26)},{f(y + 14)} Z"), "#2F6FDE", 3))
        o.append(shape(path(f"M{f(CX)},{f(y)} L{f(CX + 26)},{f(y - 14)} L{f(CX + 26)},{f(y + 14)} Z"), "#2F6FDE", 3))
        o.append(shape(circle(CX, y, 7), "#2F6FDE", 3))
    elif acc == "scarf":
        o.append(shape(rect(CX - tw * 0.34, tT - 10, tw * 0.68, 34, 16), "#FF8A3D"))
        o.append(shape(rect(CX + tw * 0.08, tT + 10, 34, (tB - tT) * 0.5, 10), "#FF8A3D"))
        for i in range(1, 4):
            y = tT + 10 + (tB - tT) * 0.5 * i / 4
            o.append(line(CX + tw * 0.08 + 3, y, CX + tw * 0.08 + 31, y, "#FFD36E", 6))
    elif acc == "backpack_straps":
        for s in (-1, 1):
            o.append(capsule(CX + s * tw * 0.32, tT + 6, CX + s * tw * 0.36, tT + (tB - tT) * 0.75, 12, "#FFD36E"))
    elif acc == "tote":
        bx, by = CX + bw * 0.46, tT + (tB - tT) * 0.62
        o.append(capsule(CX + tw * 0.34, tT + 6, bx - 8, by, 7, "#FFD36E"))
        o.append(shape(rect(bx - 44, by - 4, 88, 92, 10), "#FFD36E"))
        o.append(shape(rect(bx - 30, by - 22, 46, 26, 3), "#2F6FDE", DETAIL))
    elif acc == "headphones":
        y = g["head_bottom"] + 12
        d = f"M{f(CX - g['hw'] * 0.26)},{f(y - 10)} Q{f(CX)},{f(y + 34)} {f(CX + g['hw'] * 0.26)},{f(y - 10)}"
        o.append(stroke_path(d, INK, 18) + stroke_path(d, "#6E6A78", 10))
        for s in (-1, 1):
            o.append(shape(ellipse(CX + s * g["hw"] * 0.28, y - 6, 20, 26), "#2B2433"))
            o.append(shape(ellipse(CX + s * g["hw"] * 0.28, y - 6, 10, 15), "#FF8A3D", DETAIL))
    elif acc == "camera":
        cy = tT + (tB - tT) * 0.62
        d = f"M{f(CX - tw * 0.3)},{f(tT + 4)} Q{f(CX)},{f(cy + 10)} {f(CX + tw * 0.3)},{f(tT + 4)}"
        o.append(stroke_path(d, INK, 10) + stroke_path(d, "#2F6FDE", 5))
        o.append(shape(rect(CX - 34, cy - 18, 68, 46, 8), "#3A3F63"))
        o.append(shape(circle(CX, cy + 5, 15), "#A8D8C8", 3))
        o.append(shape(rect(CX + 14, cy - 26, 16, 10, 3), "#3A3F63", DETAIL))
    return svg("".join(o)) if o else None


def part_acc_back(c, g):
    if c["acc_back"] == "backpack":
        tT, tB, tw = g["tT"], g["tB"], c["tw"]
        return svg(shape(rect(CX - tw * 0.62, tT - 8, tw * 1.24, (tB - tT) * 1.05, 34), "#FFD36E") + shape(rect(CX - tw * 0.62 - 10, tT + (tB - tT) * 0.45, 30, (tB - tT) * 0.45, 10), "#E0B24A", DETAIL) + shape(rect(CX + tw * 0.62 - 20, tT + (tB - tT) * 0.45, 30, (tB - tT) * 0.45, 10), "#E0B24A", DETAIL))
    return None


# ---------------------------------------------------------------------------
LAYER_ORDER = [
    ("shadow", "body"),
    ("accessory-back", "body"),
    ("hair-back", "head"),
    ("body", "body"),
    ("head", "head"),
    ("expression", "head"),
    ("mouth", "head"),
    ("hair", "head"),
    ("accessory-head", "head"),
    ("accessory-body", "body"),
    ("arm-left", "arm-left"),
    ("arm-right", "arm-right"),
]


def inner(s):
    return s[s.index(">", s.index("<svg")) + 1 : s.rindex("</svg>")]


def build(c):
    g = geo(c)
    d = ROOT / c["id"]
    (d / "expressions").mkdir(parents=True, exist_ok=True)
    (d / "mouths").mkdir(parents=True, exist_ok=True)
    parts = {
        "shadow": part_shadow(c, g),
        "accessory-back": part_acc_back(c, g),
        "hair-back": part_hair(c, g, back=True),
        "body": part_body(c, g),
        "head": part_head(c, g),
        "hair": part_hair(c, g),
        "accessory-head": part_acc_head(c, g),
        "accessory-body": part_acc_body(c, g),
        "arm-left": part_arm(c, g, -1),
        "arm-right": part_arm(c, g, 1),
    }
    files = {}
    for name, content in parts.items():
        if content:
            (d / f"{name}.svg").write_text(content)
            files[name] = f"{name}.svg"
    exprs = {e: eye_parts(c, g, e) for e in EXPRESSIONS}
    mouths = {m: mouth_part(c, g, m) for m in MOUTHS}
    for e, s in exprs.items():
        (d / "expressions" / f"{e}.svg").write_text(s)
    for m, s in mouths.items():
        (d / "mouths" / f"{m}.svg").write_text(s)

    def assemble(expr, mouth):
        layers = []
        for name, _grp in LAYER_ORDER:
            if name == "expression":
                layers.append(inner(exprs[expr]))
            elif name == "mouth":
                layers.append(inner(mouths[mouth]))
            elif parts.get(name):
                layers.append(inner(parts[name]))
        return "".join(layers)

    (d / "character.svg").write_text(svg(assemble(c["default"], "smile" if c["default"] == "happy" else "rest")))

    # per-character sheet: 6 expressions x paired mouth, then the 6 mouths
    pair = {"neutral": "rest", "happy": "smile", "confused": "oo", "thinking": "rest", "shouting": "aa", "disagreeing": "ff"}
    x0, y0, hw, hh = g["x0"], g["y0"], g["hw"], g["hh"]
    vb = f"{f(x0 - 90)} {f(y0 - 110)} {f(hw + 180)} {f(hh + 200)}"
    cell = 240
    cells = []
    for row, items in enumerate([[(e, pair[e], e) for e in EXPRESSIONS], [(c["default"] if c["default"] != "happy" else "neutral", m, f"mouth: {m}") for m in MOUTHS]]):
        for i, (e, m, label) in enumerate(items):
            x, y = 20 + i * (cell + 10), 70 + row * (cell + 60)
            head_layers = "".join(inner(p) for p in (parts.get("hair-back"), parts["head"], exprs[e], mouths[m], parts.get("hair"), parts.get("accessory-head")) if p)
            cells.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="16" fill="#FFFFFF" stroke="#D9D2C7"/>'
                f'<svg x="{x}" y="{y}" width="{cell}" height="{cell}" viewBox="{vb}">{head_layers}</svg>'
                f'<text x="{x + cell / 2}" y="{y + cell + 30}" font-family="Inter, system-ui, sans-serif" font-size="20" fill="{INK}" text-anchor="middle">{label}</text>'
            )
    sw_ = 20 + 6 * (cell + 10)
    sheet = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw_} 680" width="{sw_}" height="680">'
        f'<rect width="100%" height="100%" fill="#FFF9F0"/>'
        f'<text x="20" y="44" font-family="Inter, system-ui, sans-serif" font-size="28" font-weight="800" fill="{INK}">{c["name"]}: expressions (top) and mouths (bottom)</text>'
        + "".join(cells)
        + "</svg>\n"
    )
    (d / "sheet.svg").write_text(sheet)

    hand_l = arm_hand_point(c, g, -1)
    hand_r = arm_hand_point(c, g, 1)
    rig = {
        "id": c["id"],
        "name": c["name"],
        "role": c["role"],
        "canvas": [W, H_CANVAS],
        "groundY": GROUND,
        "heightPx": c["H"],
        "layers": [
            {"name": n, "group": grp, "file": (f"expressions/<expression>.svg" if n == "expression" else "mouths/<mouth>.svg" if n == "mouth" else files.get(n))}
            for n, grp in LAYER_ORDER
            if n in ("expression", "mouth") or n in files
        ],
        "pivots": {
            "head": [CX, round(g["head_bottom"], 1)],
            "arm-left": [round(CX - g["shoulder_dx"], 1), round(g["shoulder_y"], 1)],
            "arm-right": [round(CX + g["shoulder_dx"], 1), round(g["shoulder_y"], 1)],
            "body": [CX, GROUND],
        },
        "hands": {"left": [round(hand_l[0], 1), round(hand_l[1], 1)], "right": [round(hand_r[0], 1), round(hand_r[1], 1)]},
        "armRestAngleDeg": g["arm_angle"],
        "mouthCenter": [CX, round(g["mouth_y"], 1)],
        "eyes": {
            "left": [round(CX - g["eye_dx"], 1), round(g["eye_y"], 1)],
            "right": [round(CX + g["eye_dx"], 1), round(g["eye_y"], 1)],
            "rx": round(22 * g["k"], 1),
            "ry": round(28 * g["k"], 1),
        },
        "skin": c["skin"],
        "expressions": EXPRESSIONS,
        "mouths": MOUTHS,
        "default": {"expression": c["default"], "mouth": "smile" if c["default"] == "happy" else "rest"},
        "notes": "All files share this canvas, so stack them in 'layers' order. Rotate a group around its pivot: head group (hair-back, head, expression, mouth, hair, accessory-head) around pivots.head; each arm around its shoulder pivot.",
    }
    (d / "rig.json").write_text(json.dumps(rig, indent=2) + "\n")
    return g, assemble


def reference_sheet(results):
    n = len(results)
    step = 410
    width = step * n + 80
    height = 1360
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        f'<rect width="100%" height="100%" fill="#FFF9F0"/>',
        f'<text x="40" y="70" font-family="Inter, system-ui, sans-serif" font-size="44" font-weight="800" fill="{INK}">Cast reference sheet: Study in Germany</text>',
        f'<text x="40" y="110" font-family="Inter, system-ui, sans-serif" font-size="24" fill="#7C7486">All characters at true relative height on the 1080p stage. Original designs; outline {SW} px #2B2433.</text>',
    ]
    top_off = 140
    for h in range(100, 900, 100):  # height guides (px above the ground)
        y = top_off + GROUND - h
        out.append(f'<line x1="30" x2="{width - 30}" y1="{y}" y2="{y}" stroke="#D9D2C7" stroke-width="1.5" stroke-dasharray="6 8"/>')
        out.append(f'<text x="34" y="{y - 6}" font-family="Inter, system-ui, sans-serif" font-size="16" fill="#A39BAA">{h} px</text>')
    out.append(f'<line x1="30" x2="{width - 30}" y1="{top_off + GROUND}" y2="{top_off + GROUND}" stroke="#6E6A78" stroke-width="3"/>')
    for i, (c, assemble) in enumerate(results):
        x = 60 + i * step + step / 2 - CX
        body = assemble(c["default"], "smile" if c["default"] == "happy" else "rest")
        out.append(f'<g transform="translate({f(x)} {top_off})">{body}</g>')
        lx = 60 + i * step + step / 2
        ly = top_off + GROUND + 50
        out.append(f'<text x="{f(lx)}" y="{ly}" font-family="Inter, system-ui, sans-serif" font-size="32" font-weight="800" fill="{INK}" text-anchor="middle">{c["name"]}</text>')
        out.append(f'<text x="{f(lx)}" y="{ly + 32}" font-family="Inter, system-ui, sans-serif" font-size="19" fill="#7C7486" text-anchor="middle">{c["role"].split(" (")[0]} · {c["H"]} px</text>')
        sw = [c["skin"], c["hair_col"], c["top_col"], c["bottom_col"], c["shoes"]]
        for j, col in enumerate(sw):
            out.append(f'<rect x="{f(lx - 85 + j * 36)}" y="{ly + 52}" width="28" height="28" rx="7" fill="{col}" stroke="{INK}" stroke-width="2"/>')
    out.append(f'<text x="40" y="{height - 24}" font-family="Inter, system-ui, sans-serif" font-size="18" fill="#A39BAA">Swatches: skin · hair · top · bottom · shoes</text>')
    out.append("</svg>\n")
    (ROOT / "reference-sheet.svg").write_text("".join(out))


def main():
    results = []
    for c in CAST:
        g, assemble = build(c)
        results.append((c, assemble))
    reference_sheet(results)
    (ROOT / "cast.json").write_text(json.dumps([{k: v for k, v in c.items()} for c in CAST], indent=2) + "\n")
    print("built:", ", ".join(c["id"] for c in CAST))


if __name__ == "__main__":
    main()
