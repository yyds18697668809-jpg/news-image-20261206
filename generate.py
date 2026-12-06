#!/usr/bin/env python3
"""The World in One Day -- Sunday 6 December 2026.

Deterministic front-page generator: draws a dense broadsheet front page
(1024x1024 PNG) from the story list embedded below. No network, no clock,
no randomness: the same run always produces the same bytes.

Usage:  python3 generate.py [output-path]   (default: entry.png)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---------------------------------------------------------------- fonts
def _pick(names):
    for p in names:
        if os.path.exists(p):
            return p
    return None


SERIF_B = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
])
SERIF = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
])
SANS_B = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
])
SANS = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
])
SANS_I = _pick([
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
])


def F(path, size):
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


# ---------------------------------------------------------------- palette
NAVY = (22, 38, 77)
NAVY_LT = (43, 66, 112)
GOLD = (201, 162, 39)
GOLD_LT = (240, 214, 130)
RED = (169, 50, 38)
INK = (26, 26, 26)
GREY = (90, 90, 90)
GREY_LT = (200, 200, 200)
PAPER = (253, 252, 248)
CARD = (255, 255, 255)
SKY = (215, 229, 240)
LAND = (230, 221, 192)
LAND_LN = (168, 154, 107)
RULE = (180, 180, 170)

# ---------------------------------------------------------------- text utils
def wrap(text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(text, font, width, max_lines):
    """Wrap and truncate to max_lines, adding an ellipsis if cut."""
    lines = wrap(text, font, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and font.getlength(last + " ...") > width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    lines[-1] = (last + " ...").strip()
    return lines


def text_block(d, x, y, lines, font, fill, leading):
    for i, line in enumerate(lines):
        d.text((x, y + i * leading), line, font=font, fill=fill)
    return y + len(lines) * leading


def card(d, x, y, w, h, fill=CARD):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4,
                        fill=fill, outline=RULE, width=1)


def tag_chip(d, x, y, label, fill):
    f = F(SANS_B, 9)
    tw = f.getlength(label)
    d.rounded_rectangle([x, y, x + tw + 10, y + 14], radius=7, fill=fill)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return tw + 10


TAG_FILL = {
    "CONFIRMED": (46, 110, 70),
    "OFFICIAL": NAVY_LT,
    "CLAIM": (176, 96, 20),
    "TODAY": RED,
}

# ---------------------------------------------------------------- scenes
# Each scene draws a flat, distinct vector vignette inside (x, y, w, h).
# Colours and shapes are chosen per story; nothing is copied from a photo.

def scene_flag(d, x, y, w, h):
    """Fort Hood: flag at half-mast over a courthouse portico."""
    d.rectangle([x, y, x + w, y + h], fill=(233, 236, 242))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(120, 128, 140))
    for i in range(5):  # portico columns
        cx = x + w * (0.12 + i * 0.19)
        d.rectangle([cx, y + h * 0.42, cx + w * 0.07, y + h * 0.72],
                    fill=(250, 250, 246))
    d.rectangle([x, y + h * 0.36, x + w, y + h * 0.44], fill=NAVY)
    d.rectangle([x + w * 0.47, y + h * 0.10, x + w * 0.50, y + h * 0.42],
                fill=(70, 70, 70))
    fx, fy, fw, fh = x + w * 0.50, y + h * 0.12, w * 0.38, h * 0.24
    for i in range(7):
        d.rectangle([fx, fy + fh * i / 7, fx + fw, fy + fh * (i + 1) / 7],
                    fill=RED if i % 2 == 0 else (255, 255, 255))
    d.rectangle([fx, fy, fx + fw * 0.42, fy + fh * 4 / 7], fill=NAVY)


def scene_mine(d, x, y, w, h):
    """Reko Diq: open-pit mine in desert mountains."""
    d.rectangle([x, y, x + w, y + h], fill=(242, 228, 196))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.18),
               (x + w * 0.55, y + h), ], fill=(176, 132, 84))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + h * 0.08),
               (x + w, y + h)], fill=(150, 108, 66))
    d.polygon([(x + w * 0.18, y + h), (x + w * 0.38, y + h * 0.62),
               (x + w * 0.58, y + h * 0.62), (x + w * 0.78, y + h)],
              fill=(96, 66, 40))
    d.polygon([(x + w * 0.38, y + h * 0.62), (x + w * 0.58, y + h * 0.62),
               (x + w * 0.52, y + h * 0.78), (x + w * 0.44, y + h * 0.78)],
              fill=(60, 40, 24))
    d.rectangle([x + w * 0.62, y + h * 0.30, x + w * 0.66, y + h * 0.62],
                fill=(60, 60, 60))
    d.rectangle([x + w * 0.58, y + h * 0.26, x + w * 0.70, y + h * 0.32],
                fill=(60, 60, 60))
    d.rectangle([x + w * 0.66, y + h * 0.52, x + w * 0.80, y + h * 0.62],
                fill=(240, 190, 60))
    d.ellipse([x + w * 0.70, y + h * 0.55, x + w * 0.74, y + h * 0.59],
              fill=INK)


def scene_tower(d, x, y, w, h):
    """Riyadh: globe-topped tower under a missile arc."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 32, 48))
    for i in range(14):
        d.ellipse([x + w * (0.05 + i * 0.065), y + h * (0.06 + (i % 3) * 0.05),
                   x + w * (0.05 + i * 0.065) + 3, y + h * (0.06 + (i % 3) * 0.05) + 3],
                  fill=(255, 255, 255))
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.42, y + h * 0.22),
               (x + w * 0.58, y + h * 0.22), (x + w * 0.70, y + h)],
              fill=(90, 110, 150))
    d.ellipse([x + w * 0.42, y + h * 0.08, x + w * 0.58, y + h * 0.24],
              fill=GOLD)
    d.rectangle([x + w * 0.44, y + h * 0.30, x + w * 0.56, y + h * 0.34],
                fill=GOLD_LT)
    d.arc([x + w * 0.55, y + h * 0.02, x + w * 1.05, y + h * 0.55],
          start=200, end=330, fill=(255, 120, 60), width=3)
    d.polygon([(x + w * 0.88, y + h * 0.16), (x + w * 0.94, y + h * 0.10),
               (x + w * 0.96, y + h * 0.18)], fill=(255, 120, 60))
    for i, bx in enumerate((0.08, 0.20, 0.78, 0.90)):
        d.rectangle([x + w * bx, y + h * (0.78 - (i % 2) * 0.08),
                     x + w * (bx + 0.08), y + h], fill=(52, 64, 92))


def scene_satellite(d, x, y, w, h):
    """Shiyan-33: satellite crossing an orbit ring."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 38))
    for i in range(18):
        px = x + w * ((i * 0.37) % 1.0)
        py = y + h * ((i * 0.53) % 1.0)
        d.ellipse([px, py, px + 2, py + 2], fill=(255, 255, 255))
    d.ellipse([x + w * 0.02, y + h * 0.02, x + w * 0.62, y + h * 0.98],
              outline=(120, 160, 210), width=2)
    d.rectangle([x + w * 0.42, y + h * 0.34, x + w * 0.58, y + h * 0.52],
                fill=(200, 205, 210))
    d.rectangle([x + w * 0.30, y + h * 0.38, x + w * 0.42, y + h * 0.48],
                fill=(40, 90, 180))
    d.rectangle([x + w * 0.58, y + h * 0.38, x + w * 0.70, y + h * 0.48],
                fill=(40, 90, 180))
    d.ellipse([x + w * 0.72, y + h * 0.60, x + w * 0.98, y + h * 0.86],
              fill=(90, 140, 190))
    d.polygon([(x + w * 0.74, y + h * 0.66), (x + w * 0.96, y + h * 0.66),
               (x + w * 0.85, y + h * 0.82)], fill=(46, 110, 70))


def scene_tunnel(d, x, y, w, h):
    """Fujian tunnel fire: arch, smoke and flame."""
    d.rectangle([x, y, x + w, y + h], fill=(70, 74, 80))
    d.ellipse([x + w * 0.10, y + h * 0.14, x + w * 0.90, y + h * 0.98],
              fill=(30, 30, 34))
    d.ellipse([x + w * 0.22, y + h * 0.30, x + w * 0.78, y + h * 0.98],
              fill=(12, 12, 14))
    for cx, cy, r in ((0.30, 0.30, 0.11), (0.42, 0.22, 0.13),
                      (0.58, 0.24, 0.12), (0.70, 0.32, 0.10)):
        d.ellipse([x + w * (cx - r), y + h * (cy - r), x + w * (cx + r),
                   y + h * (cy + r)], fill=(150, 150, 150))
    d.polygon([(x + w * 0.44, y + h * 0.98), (x + w * 0.50, y + h * 0.52),
               (x + w * 0.56, y + h * 0.98)], fill=(255, 140, 30))
    d.polygon([(x + w * 0.47, y + h * 0.98), (x + w * 0.50, y + h * 0.68),
               (x + w * 0.53, y + h * 0.98)], fill=(255, 220, 80))
    d.rectangle([x, y + h * 0.92, x + w, y + h], fill=(40, 40, 44))


def scene_lectern(d, x, y, w, h):
    """MI6 briefing: lectern, microphones and a bar chart."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 234, 238))
    for i, bh in enumerate((0.30, 0.52, 0.72, 0.88)):
        bx = x + w * (0.10 + i * 0.20)
        d.rectangle([bx, y + h * (0.95 - bh), bx + w * 0.13, y + h * 0.95],
                    fill=(150, 40, 36) if i == 3 else NAVY_LT)
    d.rectangle([x + w * 0.08, y + h * 0.95, x + w * 0.92, y + h * 0.97],
                fill=INK)
    d.polygon([(x + w * 0.58, y + h * 0.30), (x + w * 0.86, y + h * 0.30),
               (x + w * 0.80, y + h * 0.95), (x + w * 0.64, y + h * 0.95)],
              fill=(96, 66, 40))
    d.ellipse([x + w * 0.68, y + h * 0.10, x + w * 0.76, y + h * 0.22],
              fill=(220, 180, 140))
    d.rectangle([x + w * 0.70, y + h * 0.22, x + w * 0.74, y + h * 0.30],
                fill=(220, 180, 140))
    d.line([x + w * 0.66, y + h * 0.30, x + w * 0.62, y + h * 0.18],
           fill=INK, width=2)
    d.ellipse([x + w * 0.60, y + h * 0.14, x + w * 0.64, y + h * 0.18],
              fill=INK)


def scene_factory(d, x, y, w, h):
    """Redkino chemical plant: chimneys and a blast burst."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 226, 190))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(120, 100, 80))
    d.rectangle([x + w * 0.08, y + h * 0.55, x + w * 0.30, y + h * 0.72],
                fill=(140, 60, 50))
    d.rectangle([x + w * 0.34, y + h * 0.62, x + w * 0.55, y + h * 0.72],
                fill=(120, 120, 120))
    for cx in (0.62, 0.74, 0.86):
        d.rectangle([x + w * cx, y + h * 0.34, x + w * (cx + 0.06),
                     y + h * 0.72], fill=(90, 90, 90))
        d.ellipse([x + w * (cx - 0.03), y + h * 0.22, x + w * (cx + 0.09),
                   y + h * 0.34], fill=(200, 200, 200))
    cx, cy = x + w * 0.45, y + h * 0.28
    for ang in range(0, 360, 30):
        import math
        r1, r2 = w * 0.06, w * 0.17
        a = math.radians(ang)
        d.line([cx, cy, cx + r2 * math.cos(a), cy + r2 * math.sin(a) * 0.7],
               fill=(255, 160, 40), width=3)
    d.ellipse([cx - w * 0.07, cy - h * 0.09, cx + w * 0.07, cy + h * 0.09],
              fill=(255, 220, 90))


def scene_tent(d, x, y, w, h):
    """Gaza storm: tents under rain and a grey cloud."""
    d.rectangle([x, y, x + w, y + h], fill=(190, 205, 220))
    d.ellipse([x + w * 0.05, y + h * 0.02, x + w * 0.55, y + h * 0.28],
              fill=(110, 115, 125))
    d.ellipse([x + w * 0.45, y + h * 0.06, x + w * 0.95, y + h * 0.30],
              fill=(90, 95, 105))
    for i in range(10):
        rx = x + w * (0.06 + i * 0.09)
        d.line([rx, y + h * 0.34, rx - w * 0.02, y + h * 0.46],
               fill=(70, 100, 140), width=2)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(150, 130, 95))
    for tx, tc in ((0.10, (240, 230, 200)), (0.45, (220, 205, 170)),
                   (0.72, (240, 230, 200))):
        d.polygon([(x + w * tx, y + h * 0.78), (x + w * (tx + 0.11), y + h * 0.56),
                   (x + w * (tx + 0.22), y + h * 0.78)], fill=tc)
        d.rectangle([x + w * (tx + 0.09), y + h * 0.70, x + w * (tx + 0.13),
                     y + h * 0.78], fill=(90, 70, 50))


def scene_capitol(d, x, y, w, h):
    """Hegseth budget: capitol dome over stacked dollar bars."""
    d.rectangle([x, y, x + w, y + h], fill=(228, 234, 242))
    d.rectangle([x + w * 0.10, y + h * 0.62, x + w * 0.90, y + h * 0.68],
                fill=(240, 240, 240))
    d.rectangle([x + w * 0.14, y + h * 0.68, x + w * 0.86, y + h * 0.92],
                fill=(250, 250, 246))
    d.pieslice([x + w * 0.38, y + h * 0.30, x + w * 0.62, y + h * 0.66],
               start=180, end=360, fill=(240, 240, 240))
    d.rectangle([x + w * 0.48, y + h * 0.18, x + w * 0.52, y + h * 0.32],
                fill=(240, 240, 240))
    for i, bw in enumerate((0.34, 0.52, 0.70)):
        bx = x + w * (0.16 + i * 0.26)
        d.rectangle([bx, y + h * (0.94 - bw * 0.55), bx + w * 0.14,
                     y + h * 0.94], fill=(46, 110, 70))
        d.text((bx + w * 0.03, y + h * (0.94 - bw * 0.55) + 2), "$",
               font=F(SANS_B, 11), fill=(255, 255, 255))


def scene_chip(d, x, y, w, h):
    """Nvidia 10-Q: a chip on a calendar page."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 235))
    d.rectangle([x + w * 0.08, y + h * 0.10, x + w * 0.92, y + h * 0.90],
                fill=(255, 255, 255), outline=(150, 150, 150), width=1)
    d.rectangle([x + w * 0.08, y + h * 0.10, x + w * 0.92, y + h * 0.28],
                fill=RED)
    d.text((x + w * 0.12, y + h * 0.13), "DEC", font=F(SANS_B, 13),
           fill=(255, 255, 255))
    d.rectangle([x + w * 0.20, y + h * 0.36, x + w * 0.58, y + h * 0.82],
                fill=(30, 40, 55))
    d.rectangle([x + w * 0.30, y + h * 0.48, x + w * 0.48, y + h * 0.70],
                fill=(118, 185, 0))
    d.text((x + w * 0.33, y + h * 0.54), "10-Q", font=F(SANS_B, 12),
           fill=(255, 255, 255))
    for i in range(4):
        d.rectangle([x + w * (0.24 + i * 0.09), y + h * 0.30,
                     x + w * (0.27 + i * 0.09), y + h * 0.36],
                    fill=(180, 180, 180))
    d.line([x + w * 0.66, y + h * 0.40, x + w * 0.86, y + h * 0.76],
           fill=RED, width=3)
    d.polygon([(x + w * 0.86, y + h * 0.76), (x + w * 0.80, y + h * 0.72),
               (x + w * 0.84, y + h * 0.66)], fill=RED)


def scene_clock(d, x, y, w, h):
    """23-hour trading: clock face with a rising chart."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 40, 64))
    cx, cy, r = x + w * 0.30, y + h * 0.50, h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
    for i in range(12):
        import math
        a = math.radians(i * 30)
        d.line([cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a),
                cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a)],
               fill=INK, width=2)
    d.line([cx, cy, cx, cy - r * 0.55], fill=INK, width=3)
    d.line([cx, cy, cx + r * 0.45, cy + r * 0.20], fill=INK, width=3)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    pts = [(x + w * 0.58, y + h * 0.78), (x + w * 0.68, y + h * 0.62),
           (x + w * 0.76, y + h * 0.68), (x + w * 0.86, y + h * 0.42),
           (x + w * 0.95, y + h * 0.30)]
    d.line(pts, fill=(120, 220, 120), width=3)
    d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0] - 8, pts[-1][1] + 2),
               (pts[-1][0] - 2, pts[-1][1] + 8)], fill=(120, 220, 120))


def scene_globe(d, x, y, w, h):
    """Iran / Cuba: globe with two crossing arrows."""
    d.rectangle([x, y, x + w, y + h], fill=(210, 226, 240))
    cx, cy, r = x + w * 0.50, y + h * 0.52, h * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 140, 190))
    d.ellipse([cx - r * 0.55, cy - r * 0.75, cx + r * 0.30, cy - r * 0.10],
              fill=(46, 110, 70))
    d.ellipse([cx - r * 0.10, cy + r * 0.15, cx + r * 0.70, cy + r * 0.80],
              fill=(46, 110, 70))
    d.arc([cx - r, cy - r, cx + r, cy + r], start=270, end=90,
          fill=(255, 255, 255), width=2)
    d.arc([x + w * 0.10, y + h * 0.10, x + w * 0.55, y + h * 0.55],
          start=300, end=60, fill=RED, width=3)
    d.polygon([(x + w * 0.52, y + h * 0.12), (x + w * 0.58, y + h * 0.08),
               (x + w * 0.56, y + h * 0.17)], fill=RED)
    d.arc([x + w * 0.50, y + h * 0.45, x + w * 0.92, y + h * 0.90],
          start=180, end=300, fill=GOLD, width=3)
    d.polygon([(x + w * 0.88, y + h * 0.50), (x + w * 0.93, y + h * 0.55),
               (x + w * 0.84, y + h * 0.57)], fill=GOLD)


def scene_shield(d, x, y, w, h):
    """San Antonio ICE shooting: badge shield over a street line."""
    d.rectangle([x, y, x + w, y + h], fill=(225, 228, 233))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(90, 95, 105))
    for i in range(6):
        d.rectangle([x + w * (0.05 + i * 0.17), y + h * 0.84,
                     x + w * (0.11 + i * 0.17), y + h * 0.88],
                    fill=(255, 255, 255))
    cx, cy = x + w * 0.50, y + h * 0.42
    d.polygon([(cx - w * 0.16, cy - h * 0.22), (cx + w * 0.16, cy - h * 0.22),
               (cx + w * 0.16, cy + h * 0.02), (cx, cy + h * 0.26),
               (cx - w * 0.16, cy + h * 0.02)], fill=NAVY)
    d.ellipse([cx - w * 0.05, cy - h * 0.10, cx + w * 0.05, cy + h * 0.02],
              fill=GOLD)
    d.rectangle([cx - w * 0.012, cy - h * 0.16, cx + w * 0.012, cy - h * 0.06],
                fill=GOLD)
    d.rectangle([x + w * 0.08, y + h * 0.20, x + w * 0.20, y + h * 0.30],
                fill=(255, 255, 255), outline=RED, width=2)
    d.text((x + w * 0.11, y + h * 0.21), "+", font=F(SANS_B, 12), fill=RED)

# ---------------------------------------------------------------- data
# Every story is dated 5 or 6 December 2026 and carries its source.
# Unverified single-source claims are tagged CLAIM, never stated as fact.

LEADS = [
    dict(n=1, kicker="FORT HOOD  ·  TEXAS",
         headline="First U.S. military execution in 64 years",
         summary=("Nidal Hasan, convicted over the 2009 Fort Hood shooting, "
                  "was executed on 5 December. It is the first U.S. military "
                  "execution since 1961, and the first by firing squad since 1945."),
         why="WHY IT MATTERS: Ends a six-decade pause in military executions.",
         source="AP / Reuters", date="5 Dec", tag="CONFIRMED",
         scene=scene_flag),
    dict(n=2, kicker="REKO DIQ  ·  PAKISTAN",
         headline="Siege at Reko Diq mine ends; 8 hostages dead",
         summary=("The siege at the Reko Diq copper and gold mine ended on "
                  "5 December with eight hostages killed, after gunmen seized "
                  "the remote site in Balochistan."),
         why="WHY IT MATTERS: A blow to one of the world's biggest mine projects.",
         source="Reuters / AP", date="5 Dec", tag="CONFIRMED",
         scene=scene_mine),
    dict(n=3, kicker="RIYADH  ·  SAUDI ARABIA",
         headline="Riyadh vows 'decisive' reply as Houthis threaten towers",
         summary=("The Saudi-led coalition vowed a decisive military response "
                  "after the Houthis threatened Riyadh's Faisaliah Tower and "
                  "Aramco HQ. The strike claim is unconfirmed."),
         why="WHY IT MATTERS: The Gulf's uneasy truce is fraying again.",
         source="Reuters", date="5 Dec", tag="CLAIM",
         scene=scene_tower),
]

MIDS = [
    dict(n=4, headline="U.S. commander confirms China space-intercept test",
         summary=("Adm. Paparo confirmed a Chinese Shiyan-33 intercept test, "
                  "first reported 4 Dec. The test itself took place in October."),
         source="Reuters", date="5 Dec", tag="CONFIRMED", scene=scene_satellite),
    dict(n=5, headline="26 dead in Fujian tunnel fire",
         summary=("The death toll from the tunnel fire in Fujian was confirmed "
                  "at 26 on 5 December, state media reported."),
         source="CCTV / Reuters", date="5 Dec", tag="CONFIRMED",
         scene=scene_tunnel),
    dict(n=6, headline="MI6: 600,000 Russian troops dead in Ukraine",
         summary=("Britain's MI6 chief said Russian military deaths exceed "
                  "600,000, with total casualties of 1.6 million."),
         source="AP · Doha Forum", date="5 Dec", tag="OFFICIAL",
         scene=scene_lectern),
    dict(n=7, headline="Ukraine hits chemical plant in Tver region",
         summary=("Ukraine said it struck the Redkino chemical plant in the "
                  "Tver region overnight. The claim has not been verified."),
         source="Kyiv Independent", date="6 Dec", tag="CLAIM",
         scene=scene_factory),
    dict(n=8, headline="New storm bears down on Gaza",
         summary=("Another storm is heading for Gaza, where an earlier storm "
                  "affected 220,000 people and damaged 103,000 tents."),
         source="TRT", date="6 Dec", tag="CONFIRMED", scene=scene_tent),
    dict(n=9, headline="Hegseth seeks $1.5 trillion defence budget",
         summary=("The U.S. defence secretary is seeking a $1.5 trillion "
                  "defence budget, a sharp rise on current spending."),
         source="AP", date="5 Dec", tag="CONFIRMED", scene=scene_capitol),
    dict(n=10, headline="Nvidia misses 10-Q deadline",
         summary=("Nvidia missed the filing deadline for its quarterly 10-Q "
                  "report, according to its SEC disclosure."),
         source="SEC filing", date="5 Dec", tag="OFFICIAL", scene=scene_chip),
    dict(n=11, headline="U.S. stocks go 23 hours from tonight",
         summary=("NYSE and Nasdaq begin 23-hour trading tonight, opening at "
                  "21:00 ET, in the biggest extension of U.S. market hours."),
         source="NYSE / Nasdaq", date="Today", tag="TODAY",
         scene=scene_clock),
    dict(n=12, headline="CIA chief: no rapprochement with Iran",
         summary=("The CIA director said there will be no rapprochement with "
                  "Iran, and that the Venezuela team is turning to Cuba."),
         source="TASS", date="6 Dec", tag="CLAIM", scene=scene_globe),
    dict(n=13, headline="ICE shooting in San Antonio; victim critical",
         summary=("A person shot in an ICE operation in San Antonio is in a "
                  "critical but stable condition, officials said."),
         source="AP", date="6 Dec", tag="CONFIRMED", scene=scene_shield),
]

ALSO_ON = [
    ("New York march mourns chef Liang Jiecai, killed in subway attack",
     "Al Jazeera", "6 Dec"),
    ("U.S. probes whether F-16 was downed by friendly fire",
     "Reuters", "5 Dec"),
    ("Democrats use Iran-war leverage in shutdown talks", "—", "5 Dec"),
    ("Trump Media wires $25M to top up crypto margin", "Reuters", "5 Dec"),
    ("World Liberty token falls to about 1 cent", "Reuters", "5 Dec"),
    ("Canada hit by AI-assisted cyberattack", "Reuters", "5 Dec"),
    ("Eurozone inflation eases to 3.7%", "Eurostat", "5 Dec"),
]

NUMBERS = [
    ("26", "DEAD IN FUJIAN TUNNEL FIRE"),
    ("600,000+", "RUSSIAN TROOPS DEAD, SAYS MI6"),
    ("$1.5T", "HEGSETH DEFENCE ASK"),
    ("103,000", "TENTS DAMAGED IN GAZA STORM"),
    ("8", "HOSTAGES KILLED AT REKO DIQ"),
    ("23", "HOURS OF U.S. STOCK TRADING"),
]

EXCLUDED = (
    "Bolton sentenced to 6 months (4 Dec)  ·  Papua landslide, 62 dead (4 Dec)  ·  "
    "TSMC breaks ground on fifth Arizona plant (4 Dec)  ·  Trump threatens 300% "
    "tariffs (4 Dec)  ·  Sarov blast kills 5 (4 Dec)  ·  Charles sets out ten AI "
    "principles (4 Dec)  ·  Gaza 4,000-strong stabilisation force approved (29 Nov)  ·  "
    "Spain's PP wins election (30 Nov)"
)

# Map pins: (story number, longitude, latitude, label offset dx, dy)
PINS = [
    (1, -97.8, 31.1, -16, 12), (9, -77.0, 38.9, 10, -14),
    (10, -121.9, 37.4, -18, 0), (11, -74.0, 40.7, 12, -12),
    (13, -98.5, 29.4, 2, 16), (2, 62.3, 28.9, 12, -12),
    (3, 46.7, 24.6, -8, 14), (8, 34.5, 31.5, -16, -10),
    (4, 116.4, 39.9, 12, -12), (5, 118.0, 26.0, 12, 8),
    (6, 37.6, 55.8, 12, -12), (7, 35.9, 56.9, -18, -8),
    (12, -82.4, 23.1, -12, 12),
]

CONTINENTS = {
    "N America": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                  (-85, 70), (-80, 73), (-75, 62), (-70, 45), (-75, 35),
                  (-80, 25), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
                  (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    "S America": [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -20),
                  (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40),
                  (-72, -20), (-78, -5)],
    "Africa": [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
               (35, 28), (43, 12), (51, 10), (48, 0), (40, -15), (35, -25),
               (25, -33), (15, -30), (12, -10), (9, 4), (-8, 5), (-15, 11)],
    "Europe": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
               (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
               (28, 70), (20, 70), (15, 68), (10, 62), (5, 60), (0, 58),
               (-5, 50), (-9, 43)],
    "Asia": [(30, 62), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76),
             (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (160, 55),
             (158, 50), (142, 45), (140, 40), (135, 35), (127, 33), (122, 30),
             (120, 25), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
             (85, 20), (80, 8), (75, 8), (70, 22), (65, 25), (58, 26),
             (55, 28), (50, 30), (45, 30), (40, 36), (35, 36), (30, 36)],
    "Australia": [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
                  (137, -35), (140, -38), (147, -39), (150, -37), (153, -27),
                  (150, -22), (146, -19), (142, -11), (137, -12), (132, -11),
                  (126, -14), (122, -17), (118, -20)],
}

# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 126], fill=NAVY)
    d.rectangle([0, 126, W, 130], fill=GOLD)
    f_title = F(SERIF_B, 52)
    title = "THE WORLD IN ONE DAY"
    d.text(((W - f_title.getlength(title)) / 2, 10), title,
           font=f_title, fill=(255, 255, 255))
    f_date = F(SERIF_B, 30)
    date = "SUNDAY 6 DECEMBER 2026"
    d.text(((W - f_date.getlength(date)) / 2, 66), date,
           font=f_date, fill=GOLD_LT)
    f_sub = F(SANS, 12)
    sub = ("Fort Hood execution  ·  Reko Diq siege ends  ·  Riyadh answers Houthi "
           "threats  —  20 dated stories from 5–6 December")
    d.text(((W - f_sub.getlength(sub)) / 2, 104), sub,
           font=f_sub, fill=(200, 210, 225))


def draw_numbers(d):
    y0, y1 = 136, 188
    cw = (W - 32 - 5 * 8) / 6
    for i, (val, lab) in enumerate(NUMBERS):
        x = 16 + i * (cw + 8)
        d.rectangle([x, y0, x + cw, y1], fill=(238, 240, 245),
                    outline=RULE, width=1)
        fv = F(SANS_B, 22)
        d.text((x + 8, y0 + 4), val, font=fv, fill=NAVY)
        for j, line in enumerate(fit(lab, F(SANS_B, 9), cw - 16, 2)):
            d.text((x + 8, y0 + 30 + j * 11), line, font=F(SANS_B, 9),
                   fill=GREY)


def draw_lead(d, s, x, y, w, h):
    card(d, x, y, w, h)
    s["scene"](d, x + 1, y + 1, w - 2, 100)
    d.rectangle([x, y + 101, x + w, y + 102], fill=RULE)
    cx = x + 10
    cy = y + 108
    d.text((cx, cy), s["kicker"], font=F(SANS_B, 10), fill=RED)
    cy += 15
    cy = text_block(d, cx, cy,
                    fit(s["headline"], F(SERIF_B, 17), w - 20, 2),
                    F(SERIF_B, 17), INK, 20)
    cy += 3
    cy = text_block(d, cx, cy,
                    fit(s["summary"], F(SANS, 11), w - 20, 3),
                    F(SANS, 11), (50, 50, 50), 14)
    cy += 4
    d.text((cx, cy), s["why"], font=F(SANS_I, 10), fill=NAVY_LT)
    cy += 16
    chip_w = tag_chip(d, cx, cy, s["tag"], TAG_FILL[s["tag"]])
    f_src = F(SANS, 10)
    d.text((cx + chip_w + 6, cy + 1), "%s  ·  %s" % (s["source"], s["date"]),
           font=f_src, fill=GREY)
    d.text((x + w - 22, y + 108), str(s["n"]), font=F(SERIF_B, 22),
           fill=GOLD)


def draw_mid(d, s, x, y, w, h):
    card(d, x, y, w, h)
    s["scene"](d, x + 1, y + 1, 82, h - 2)
    d.rectangle([x + 83, y, x + 84, y + h], fill=RULE)
    tx = x + 92
    tw = w - 100
    d.text((tx, y + 4),
           fit(s["headline"], F(SANS_B, 12), tw, 1)[0],
           font=F(SANS_B, 12), fill=INK)
    text_block(d, tx, y + 19,
               fit(s["summary"], F(SANS, 10), tw, 2),
               F(SANS, 10), (60, 60, 60), 11)
    chip_w = tag_chip(d, tx, y + h - 15, s["tag"], TAG_FILL[s["tag"]])
    f_src = F(SANS, 9)
    d.text((tx + chip_w + 6, y + h - 14),
           "%s  ·  %s" % (s["source"], s["date"]),
           font=f_src, fill=GREY)
    d.text((x + w - 20, y + 3), str(s["n"]), font=F(SERIF_B, 15), fill=GOLD)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY, outline=RULE, width=1)
    f_head = F(SANS_B, 11)
    d.text((x + 8, y + 6), "WHERE IT HAPPENED — 13 PLACES, NUMBERED TO MATCH",
           font=f_head, fill=NAVY)
    mx, my, mw, mh = x + 8, y + 24, w - 16, h - 32

    def proj(lon, lat):
        return (mx + (lon + 170) / 360.0 * mw,
                my + (75 - lat) / 130.0 * mh)

    for pts in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in pts],
                  fill=LAND, outline=LAND_LN)
    f_num = F(SANS_B, 10)
    for n, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        lx, ly = px + dx, py + dy
        d.line([px, py, lx, ly], fill=NAVY, width=1)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED,
                  outline=(255, 255, 255))
        d.ellipse([lx - 8, ly - 8, lx + 8, ly + 8], fill=(255, 255, 255),
                  outline=NAVY, width=1)
        num = str(n)
        d.text((lx - f_num.getlength(num) / 2, ly - 6), num,
               font=f_num, fill=NAVY)


def draw_also_on(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 243, 236),
                outline=RULE, width=1)
    d.text((x + 10, y + 6), "ALSO ON 5–6 DECEMBER", font=F(SANS_B, 11),
           fill=NAVY)
    d.rectangle([x + 10, y + 24, x + w - 10, y + 25], fill=GOLD)
    cy = y + 32
    for i, (txt, src, dt) in enumerate(ALSO_ON):
        line = fit("%s  ·  %s, %s" % (txt, src, dt), F(SANS, 11),
                   w - 20, 1)[0]
        d.text((x + 10, cy), line, font=F(SANS, 11), fill=INK)
        cy += 13
        if i < len(ALSO_ON) - 1:
            d.line([x + 10, cy + 2, x + w - 10, cy + 2], fill=GREY_LT,
                   width=1)
            cy += 6


def draw_footer(d):
    y = 952
    d.rectangle([16, y, W - 16, y + 1], fill=NAVY)
    f_head = F(SANS_B, 10)
    d.text((16, y + 6), "DATE CHECK — NOT 5–6 DECEMBER, SO LEFT OUT:",
           font=f_head, fill=RED)
    text_block(d, 16, y + 20,
               fit(EXCLUDED, F(SANS, 10), W - 32, 2),
               F(SANS, 10), (60, 60, 60), 13)
    d.text((16, y + 48),
           "CONFIRMED — 2+ outlets   ·   OFFICIAL — government or court record   ·   "
           "CLAIM — single unconfirmed claim   ·   TODAY — scheduled for today",
           font=F(SANS, 9), fill=GREY)


def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    lw = (W - 32 - 2 * 12) / 3
    for i, s in enumerate(LEADS):
        draw_lead(d, s, 16 + i * (lw + 12), 196, lw, 246)
    mw = (W - 32 - 12) / 2
    for i, s in enumerate(MIDS):
        row, col = divmod(i, 2)
        draw_mid(d, s, 16 + col * (mw + 12), 450 + row * 60, mw, 58)
    draw_map(d, 16, 756, 620, 188)
    draw_also_on(d, 648, 756, W - 16 - 648, 188)
    draw_footer(d)
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)
    os.chmod(out_path, 0o644)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    build(out)


if __name__ == "__main__":
    main()
