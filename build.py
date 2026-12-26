"""Draws the SVG cards of the profile README. Edit the text here, then: python3 build.py

GitHub shows an SVG as an image: CSS animation works, scripts and web fonts do not.
The header lives in header.py; everything below it uses one accent colour.
"""
import xml.dom.minidom
from html import escape
from pathlib import Path

from header import header

OUT = Path(__file__).parent / "assets"
BG, LINE, FG, DIM = "#0b1220", "#22324d", "#e6edf3", "#8b949e"
ACCENT = "#7d9fc0"

STYLE = """
text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}
"""


def text(x, y, s, size=22, fill=FG, anchor="start", weight=400, spacing=0):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" letter-spacing="{spacing}">{escape(s)}</text>')


def rect(x, y, w, h, fill="none", stroke="none", r=8, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" {extra}/>'


def save(name, w, h, body, label):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-label="{escape(label)}"><style>{STYLE}</style>{body}</svg>')
    xml.dom.minidom.parseString(svg)  # a broken card fails here, not on GitHub
    (OUT / f"{name}.svg").write_text(svg)


def card(name, w, h, body, label):
    save(name, w, h, rect(1, 1, w - 2, h - 2, BG, LINE, 12) + body, label)


def stack():
    groups = [("Languages", ["C++", "Python"]),
              ("Vision · 3D", ["OpenCV", "Open3D", "YOLO", "InsightFace"]),
              ("Models · Edge", ["PyTorch", "ONNX", "TensorRT"]),
              ("Serving · Build", ["FastAPI", "Qdrant", "PostgreSQL", "Docker", "CMake", "Linux"])]
    body = ""
    for i, (title, tools) in enumerate(groups):
        x = 48 + i * 305
        body += text(x, 52, title, 20, DIM, weight=600)
        for j, tool in enumerate(tools):
            col, row = (j // 3, j % 3) if len(tools) > 4 else (0, j)
            body += text(x + col * 135, 96 + row * 36, tool, 22)
    card("stack", 1280, 232, body, "Tools: " + ", ".join(t for _, ts in groups for t in ts))


def project(name, title, context, lines, big, note):
    body = text(32, 50, title, 28, weight=600) + text(32, 80, context, 18, DIM)
    body += "".join(text(32, 122 + i * 30, line, 20, DIM) for i, line in enumerate(lines))
    body += rect(32, 182, 566, 1, LINE, r=0)
    body += text(32, 232, big, 34, ACCENT, weight=600) + text(32, 260, note, 18, DIM)
    card(name, 630, 288, body, f"{title}. {context}. {' '.join(lines)} {big}, {note}.")


def button(name, label):
    card(name, 300, 72, text(150, 45, label, 24, FG, "middle"), label)


def divider(name, label):
    """A section title between blocks; transparent, so it sits on a light or dark page."""
    body = text(20, 62, label, 22, DIM, weight=600, spacing=3)
    start = 44 + len(label) * 18
    body += rect(start, 54, 1260 - start, 1, DIM, r=0, extra='opacity=".4"')
    save(name, 1280, 84, body, label.title())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    project("visionqc", "VisionQC 3D", "Personal · private repo",
            ["3D-scan defect inspector in C++:", "ICP alignment, small U-Net on colour."],
            "101/104 · 86/87", "defects not passed as OK (MVTec 3D-AD)")
    project("facemask", "Face Mask Detection", "Personal",
            ["YOLOv8m, 3 classes, exported to", "TensorRT FP16 on an RTX 3050 laptop."],
            "20 → 30 FPS", "mAP@0.5 0.95 on validation")
    project("facevec", "Face Attendance", "Personal",
            ["InsightFace embeddings in Qdrant,", "FastAPI over WebSocket, anti-spoofing."],
            "~20 ms", "per face embedding on CPU (buffalo_sc)")
    project("parking", "Parking Spot Occupancy", "Personal",
            ["Finds spots with OpenCV connected", "components, classifies them with an SVM."],
            "Empty / taken", "rechecks only the spots that changed")
    stack()
    divider("h-projects", "PROJECTS")
    divider("h-stack", "TECH STACK")
    divider("h-contact", "CONTACT")
    button("linkedin", "LinkedIn")
    button("email", "Email")
