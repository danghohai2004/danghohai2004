"""The header card, kept as the user likes it: pixel name, detection box, point cloud."""
import math
import random
import xml.dom.minidom
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"
BG, LINE, FG, DIM = "#0b1220", "#22324d", "#e6edf3", "#93a4bf"
OK, WARN, NG, CYAN, GREY = "#3ddc84", "#ffb020", "#ff5a5f", "#38bdf8", "#64748b"

STYLE = """
text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace}
.px{animation:px 12s ease-out infinite backwards}
@keyframes px{0%{opacity:.08}5%,97%{opacity:1}100%{opacity:.08}}
.lamp{animation:lamp 8s infinite}
@keyframes lamp{0%,24%{opacity:1}30%,94%{opacity:.25}100%{opacity:1}}
.sweep{animation:sweep 5s linear infinite}
.found{animation:found 5s linear infinite}
@keyframes found{0%,67%{opacity:0}70%,95%{opacity:1}100%{opacity:0}}
.pulse{animation:pulse 1.6s ease-in-out infinite}
@keyframes pulse{50%{opacity:.25}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.sweep{display:none}}
"""


def text(x, y, s, size=22, fill=FG, anchor="start", weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>')


def rect(x, y, w, h, fill="none", stroke="none", r=8, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" {extra}/>'


def corners(x, y, w, h, color, n=26):
    """The four corners of a detection box."""
    d = (f"M{x} {y+n}V{y}H{x+n} M{x+w-n} {y}H{x+w}V{y+n} "
         f"M{x+w} {y+h-n}V{y+h}H{x+w-n} M{x+n} {y+h}H{x}V{y+h-n}")
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="4"/>'


def card(name, w, h, body, label):
    grid = (f'<defs><pattern id="g" width="32" height="32" patternUnits="userSpaceOnUse">'
            f'<path d="M32 0H0V32" fill="none" stroke="#132038"/></pattern></defs>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-label="{escape(label)}"><style>{STYLE}</style>{grid}'
           f'{rect(1, 1, w-2, h-2, BG, LINE, 18)}{rect(1, 1, w-2, h-2, "url(#g)", "none", 18)}{body}</svg>')
    xml.dom.minidom.parseString(svg)  # a broken card fails here, not on GitHub
    (OUT / f"{name}.svg").write_text(svg)


GLYPHS = {  # 5x7 pixel letters, only those the name needs
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "111 010 010 010 010 010 111",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
}


def pixel_word(word, x, y, cell, start):
    out, col = [], 0
    for ch in word:
        if ch == " ":
            col += 3
            continue
        rows = GLYPHS[ch].split()
        for r, bits in enumerate(rows):
            for c, bit in enumerate(bits):
                if bit == "1":
                    out.append(rect(x + (col + c) * cell, y + r * cell, cell - 2, cell - 2, FG, r=2,
                                    extra=f'class="px" style="animation-delay:{start + (col + c) * .025:.2f}s"'))
        col += len(rows[0]) + 1
    return "".join(out), (col - 1) * cell


def eye(x, y, cx, cy):
    """Widen the ring and pinch both ends, so it reads as an eye."""
    u = (x - cx) / 165
    return cx + 185 * u, cy + (y - cy) * .92 * math.sqrt(max(0, 1 - u * u * .97))


def point_cloud(cx, cy):
    """A made-up ring-shaped part seen at an angle, with a dent marked in red."""
    rng, out = random.Random(7), []
    for _ in range(1500):
        a, r = rng.uniform(0, math.tau), math.sqrt(rng.uniform(.18, 1))
        side = rng.random() < .25  # some points on the outer wall
        if side:
            r = 1
        x, y = cx + 165 * r * math.cos(a), cy + 92 * r * math.sin(a) + (rng.uniform(0, 42) if side else 0)
        dent = math.hypot((x - cx - 88) / 34, (y - cy - 22) / 22) < 1
        x, y = eye(x, y, cx, cy)
        color = NG if dent else (GREY if side else (CYAN if r > .72 else "#5eead4"))
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.6 if dent else 1.8}" fill="{color}"/>')
    out.append(f'<ellipse class="found" cx="{eye(cx+88, cy+22, cx, cy)[0]:.1f}" cy="{eye(cx+88, cy+22, cx, cy)[1]:.1f}" rx="46" ry="28" fill="none" stroke="{NG}" stroke-width="3"/>')
    return "".join(out)


def header():
    name, _ = pixel_word("DANG HO HAI", 56, 104, 12, 0)
    body = name + corners(34, 80, 728, 132, OK)
    body += rect(34, 46, 172, 28, OK, r=4) + text(44, 66, "engineer: CV", 19, "#04130a", weight=700)
    body += text(56, 264, "Computer Vision Engineer", 25, FG, weight=700)
    body += text(56, 301, "Computer Science · Vietnam", 21, DIM)
    body += point_cloud(1010, 170)
    body += (f'<style>@keyframes sweep{{0%{{transform:translateX(0);opacity:1}}80%{{transform:translateX(420px);opacity:1}}88%,100%{{transform:translateX(420px);opacity:0}}}}</style>'
             f'<g class="sweep">{rect(800, 50, 3, 260, CYAN, r=1)}{rect(786, 50, 31, 260, CYAN, r=1, extra="opacity=\".12\"")}</g>')
    body += text(1010, 350, "3D scan → shape defect found", 20, DIM, "middle")
    card("header", 1280, 392, body, "Dang Ho Hai. Computer Vision Engineer. Computer Science, Vietnam.")
