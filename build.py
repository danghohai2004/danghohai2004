"""Draws the SVG cards of the profile README. Edit the text here, then: python3 build.py

GitHub shows an SVG as an image: CSS animation works, scripts and web fonts do not.
Every card rests in its finished state, so it reads even with animation off.
"""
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
.sweep{animation:sweep 5s ease-in-out infinite alternate}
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
        color = NG if dent else (GREY if side else (CYAN if r > .72 else "#5eead4"))
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.6 if dent else 1.8}" fill="{color}"/>')
    out.append(f'<ellipse class="pulse" cx="{cx+88}" cy="{cy+22}" rx="46" ry="32" fill="none" stroke="{NG}" stroke-width="3"/>')
    return "".join(out)


def header():
    first, _ = pixel_word("DANG HO", 56, 70, 12, 0)
    second, _ = pixel_word("HAI", 56, 172, 12, .9)
    body = first + second + corners(34, 48, 560, 232, OK)
    body += rect(34, 20, 172, 28, OK, r=4) + text(44, 40, "engineer: CV", 19, "#04130a", weight=700)
    body += text(56, 325, "Computer Vision · Machine Vision · Edge AI", 25, FG, weight=700)
    body += text(56, 362, "Fresher, Computer Science 2026 · Can Tho, Vietnam", 21, DIM)
    body += point_cloud(1010, 170)
    body += (f'<style>@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX(420px)}}}}</style>'
             f'<g class="sweep">{rect(800, 50, 3, 260, CYAN, r=1)}{rect(786, 50, 31, 260, CYAN, r=1, extra="opacity=\".12\"")}</g>')
    body += text(1010, 350, "3D scan → shape defect found", 20, DIM, "middle")
    card("header", 1280, 392, body, "Dang Ho Hai. Computer Vision, Machine Vision and Edge AI. Fresher in Can Tho, Vietnam.")


def stack():
    groups = [("LANGUAGES", OK, ["C++17", "Python", "TypeScript"]),
              ("VISION · 3D", CYAN, ["OpenCV", "Open3D", "YOLOv8", "InsightFace"]),
              ("MODEL · EDGE", WARN, ["PyTorch", "ONNX", "TensorRT", "QLoRA"]),
              ("SERVE · BUILD", NG, ["FastAPI", "Qdrant", "PostgreSQL", "Docker", "CMake", "Linux"])]
    body = ""
    for i, (title, color, tools) in enumerate(groups):
        x = 40 + i * 305
        body += rect(x, 34, 16, 16, color, r=3) + text(x + 28, 49, title, 21, color, weight=700)
        for j, tool in enumerate(tools):
            col, row = (j // 3, j % 3) if len(tools) > 4 else (0, j)
            width = 133 if len(tools) > 4 else 270
            tx, ty = x + col * 139, 72 + row * 50
            body += rect(tx, ty, width, 42, "#0f1a2e", LINE, 8)
            body += text(tx + width / 2, ty + 28, tool, 20, FG, "middle")
    card("stack", 1280, 278, body, "Tools: " + ", ".join(t for _, _, ts in groups for t in ts))


def project(name, title, context, lines, big, note, color, w=630):
    body = text(32, 50, title, 28, FG, weight=700) + text(32, 80, context, 17, color)
    body += "".join(text(32, 118 + i * 28, line, 19, DIM) for i, line in enumerate(lines))
    body += corners(32, 176, w - 64, 88, color, 18)
    body += text(w / 2, 222, big, 36, color, "middle", 700) + text(w / 2, 250, note, 17, DIM, "middle")
    card(name, w, 292, body, f"{title}. {context}. {' '.join(lines)} {big}, {note}.")


def button(name, label, color):
    body = rect(10, 10, 16, 60, color, r=4) + text(160, 49, label + " →", 26, FG, "middle", 700)
    card(name, 300, 80, body, label)


def footer():
    cells = "".join(rect(40 + i * 30, 30, 26, 26, OK, r=4, extra=f'class="px" style="animation-delay:{i*.12:.2f}s"')
                    for i in range(24))
    body = cells + text(1240, 52, "inspection done: open to work", 24, FG, "end", 700)
    card("footer", 1280, 86, body, "Open to work, open to relocation.")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    project("visionqc", "VisionQC 3D", "Personal · private repo",
            ["3D-scan defect inspector in C++17:", "ICP alignment, small U-Net on colour."],
            "101/104 · 86/87", "defects not passed as OK (MVTec 3D-AD)", OK)
    project("facemask", "Face Mask Detection", "Personal",
            ["YOLOv8m, 3 classes, exported to", "TensorRT FP16 on an RTX 3050 laptop."],
            "20 → 30 FPS", "mAP@0.5 0.95 on validation", WARN)
    project("facevec", "Face Attendance", "Personal",
            ["InsightFace embeddings in Qdrant,", "FastAPI over WebSocket, anti-spoofing."],
            "~20 ms", "per face embedding on CPU (buffalo_sc)", CYAN)
    project("parking", "Parking Spot Occupancy", "Personal",
            ["Finds spots with OpenCV connected", "components, classifies them with an SVM."],
            "empty / taken", "rechecks only the spots that changed", NG)
    project("rag", "Internal RAG Q&A Platform", "Internship at VinSmart Future · team project",
            ["I built the frontend of the employee chat app and the admin console: Nuxt/Vue, TypeScript, Tailwind."],
            "REST + SSE", "token streaming, citations, agent status, conversation history", CYAN, w=1280)
    project("lifemate", "LifeMate voice agent", "Zalo AI Challenge 2026 · team of 2",
            ["Vietnamese voice-to-action agent.", "Tool calling with a fine-tuned Qwen."],
            "QLoRA 4-bit", "checked step by step on a dev split", WARN)
    project("nexusedu", "NexusEdu", "Team project · student support",
            ["I worked on the web UI (Next.js):", "advisor dashboards and alert center."],
            "real-time", "alerts pushed over WebSocket", OK)
    stack()
    button("linkedin", "LinkedIn", CYAN)
    button("email", "Email", NG)
    footer()
