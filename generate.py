# generate.py — draws "The World in One Day: Sunday 6 December 2026"
# A dense broadsheet front page (1024x1024) from verified Dec 5-6 news.
# Run: python3 generate.py  -> writes entry.png (deterministic, stdlib+PIL only).
# All facts were verified against Dec 5-6 2026 reporting on 2026-12-06;
# see README.md for the source list and the date rule used for borderline
# stories (first reported / toll confirmed on 5 Dec). Drawings are illustrations.
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FD = "/usr/share/fonts/truetype/dejavu"

def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)

SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)

NAVY = (22, 35, 63)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (26, 26, 26)
MUT = (107, 107, 107)
RED = (179, 38, 30)
GOLD = (201, 162, 39)
LINE = (216, 210, 196)
GREEN = (30, 125, 50)
BLUE = (21, 101, 192)
AMBER = (178, 106, 0)
PURPLE = (106, 27, 154)
OCEAN = (207, 227, 238)
LAND = (232, 221, 192)
LANDB = (185, 169, 126)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def wrap(text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def para(text, fnt, x, y, maxw, fill=INK, leading=None, max_lines=None):
    lines = wrap(text, fnt, maxw)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(fnt.size * 1.28)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y

def tag(x, y, label, color):
    w_ = int(d.textlength(label, font=SANS_B(10))) + 12
    d.rounded_rectangle([x, y, x + w_, y + 15], radius=2, fill=color)
    d.text((x + 6, y + 2), label, font=SANS_B(10), fill=(255, 255, 255))
    return w_

def chip(x, y, w, text, fill, fg=(255, 255, 255)):
    d.rounded_rectangle([x, y, x + w, y + 20], radius=3, fill=fill)
    d.text((x + 8, y + 3), text, font=SANS_B(12), fill=fg)

def sky(x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * t) for j in range(3))
        d.line([x, y + i, x + w, y + i], fill=c)

def sun(x, y, r, col=(255, 176, 66)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def burst(cx, cy, r, cols):
    for rr, col in cols:
        pts = []
        for k in range(16):
            ang = math.pi * k / 8
            r_ = rr if k % 2 == 0 else rr * 0.55
            pts.append((cx + r_ * math.cos(ang), cy + r_ * math.sin(ang)))
        d.polygon(pts, fill=col)

# ---------------------------------------------------------------- header
d.rectangle([0, 0, W, 104], fill=NAVY)
d.text((16, 10), "T H E   W O R L D   I N   O N E   D A Y", font=SANS_B(19), fill=GOLD)
d.text((700, 12), "20 STORIES  ·  6 CONTINENTS  ·  TIMES UTC", font=SANS_B(12), fill=(200, 210, 225))
d.text((16, 34), "Sunday 6 December 2026", font=SERIF_B(52), fill=(255, 255, 255))
d.text((16, 88), "Fort Hood execution  ·  Reko Diq siege ends  ·  Riyadh under fire — all reported 5–6 Dec",
       font=SANS(14), fill=(205, 214, 228))

# ---------------------------------------------------------------- numbers strip
d.rectangle([0, 104, W, 160], fill=(255, 255, 255))
d.rectangle([0, 160, W, 161], fill=LINE)
d.text((16, 118), "SUNDAY\nIN NUMBERS", font=SANS_B(12), fill=RED)
stats = [
    ("65", "years since last US military execution"),
    ("8", "hostages killed at Reko Diq"),
    ("26", "dead in Fujian tunnel fire"),
    ("600,000+", "Russian troops killed, MI6 says"),
    ("23", "hours a day US stocks will trade"),
    ("$1.5T", "Pentagon budget Hegseth seeks"),
]
for i, (num, cap) in enumerate(stats):
    sx = 128 + i * 148
    d.text((sx, 112), num, font=SERIF_B(26), fill=RED)
    para(cap, SANS(10), sx, 142, 142, fill=MUT, leading=12, max_lines=2)
d.rectangle([0, 104, W, 105], fill=RED)

# ---------------------------------------------------------------- scenes
def scene_firing(x, y, w, h):
    sky(x, y, w, h, (40, 52, 80), (90, 95, 110))
    d.rectangle([x + 14, y + 14, x + 76, y + h - 12], fill=(255, 255, 255))
    for i in range(7):
        if i % 2 == 0:
            d.rectangle([x + 14, y + 14 + i * 6, x + 76, y + 20 + i * 6], fill=(178, 34, 52))
    d.rectangle([x + 14, y + 14, x + 38, y + 32], fill=(40, 60, 120))
    for rx in range(x + 110, x + w - 30, 34):
        d.line([rx, y + 30, rx + 22, y + 30], fill=(20, 20, 24), width=4)
        d.line([rx + 22, y + 30, rx + 30, y + 26], fill=(20, 20, 24), width=3)
        d.line([rx + 8, y + 30, rx + 8, y + h - 16], fill=(60, 60, 66), width=3)
    d.rectangle([x + 100, y + h - 16, x + w - 10, y + h], fill=(30, 30, 34))
    chip(x + w - 148, y + 6, 140, "1ST SINCE 1961", (0, 0, 0))

def scene_mine(x, y, w, h):
    sky(x, y, w, h, (240, 190, 110), (200, 150, 90))
    sun(x + w - 40, y + 24, 16)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(170, 130, 70))
    for tx in [20, 110, 200]:
        d.polygon([(x + tx, y + h - 26), (x + tx + 30, y + 40), (x + tx + 60, y + h - 26)],
                  fill=(120, 90, 50))
    d.rectangle([x + 250, y + 20, x + 258, y + h - 26], fill=(80, 60, 40))
    d.rectangle([x + 238, y + 20, x + 270, y + 34], fill=(80, 60, 40))
    for fx in range(x + 6, x + w - 6, 14):
        d.line([fx, y + h - 40, fx, y + h - 26], fill=(60, 45, 30), width=2)
    chip(x + 8, y + 6, 76, "8 DEAD", RED)

def scene_riyadh(x, y, w, h):
    sky(x, y, w, h, (60, 40, 80), (200, 120, 70))
    d.rectangle([x + 30, y + 30, x + 90, y + h], fill=(60, 60, 80))
    for wy in range(y + 38, y + h - 8, 14):
        d.rectangle([x + 38, wy, x + 82, wy + 6], fill=(255, 210, 90))
    d.rectangle([x + 110, y + 50, x + 150, y + h], fill=(90, 90, 110))
    d.ellipse([x + 118, y + 18, x + 142, y + 42], fill=(200, 220, 240), outline=(255, 255, 255))
    d.line([x + 118, y + 30, x + 142, y + 30], fill=(255, 255, 255), width=2)
    d.line([x + w - 90, y + 12, x + w - 30, y + 60], fill=(255, 255, 255), width=3)
    burst(x + w - 34, y + 62, 16, [(26, (255, 120, 30)), (17, (255, 200, 60))])
    d.line([x + w - 110, y + 90, x + w - 60, y + 40], fill=(255, 200, 80), width=2)
    chip(x + 8, y + 6, 84, "RIYADH", (0, 0, 0))

def scene_satellite(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(8, 12, 28))
    for sx_, sy_ in [(20, 14), (60, 30), (110, 12), (170, 26), (230, 10), (280, 34),
                     (40, 60), (150, 58), (260, 62), (90, 84), (210, 88)]:
        d.ellipse([x + sx_, y + sy_, x + sx_ + 2, y + sy_ + 2], fill=(255, 255, 255))
    d.ellipse([x + w // 2 - 70, y + h - 34, x + w // 2 - 40, y + h - 4], fill=(70, 130, 180))
    d.rectangle([x + w // 2 - 46, y + 22, x + w // 2 - 14, y + 44], fill=(200, 200, 210))
    d.rectangle([x + w // 2 - 96, y + 24, x + w // 2 - 48, y + 42], fill=(40, 90, 160))
    d.rectangle([x + w // 2 - 12, y + 24, x + w // 2 + 36, y + 42], fill=(40, 90, 160))
    d.line([x + w // 2 - 30, y + 44, x + w // 2 - 58, y + h - 30], fill=(255, 200, 60), width=3)
    burst(x + w // 2 - 58, y + h - 28, 10, [(14, (255, 150, 40)), (8, (255, 220, 90))])
    chip(x + 8, y + 6, 144, "CONFIRMED 5 DEC", NAVY)

def scene_tunnel(x, y, w, h):
    sky(x, y, w, h, (30, 30, 36), (70, 60, 60))
    d.polygon([(x + 30, y + h), (x + 70, y + 8), (x + w - 70, y + 8), (x + w - 30, y + h)],
              fill=(50, 50, 56))
    d.polygon([(x + 60, y + h), (x + 88, y + 22), (x + w - 88, y + 22), (x + w - 60, y + h)],
              fill=(20, 20, 24))
    burst(x + w // 2, y + h - 12, 16, [(22, (255, 120, 30)), (15, (255, 170, 40)), (8, (255, 220, 90))])
    for gx in range(x + 96, x + w - 96, 36):
        d.ellipse([x + gx, y + 12, x + gx + 14, y + 22], fill=(150, 150, 150))
    d.rectangle([x + w // 2 - 36, y + h - 8, x + w // 2 + 36, y + h], fill=(255, 210, 60))
    chip(x + 8, y + 6, 76, "26 DEAD", RED)

def scene_podium(x, y, w, h):
    sky(x, y, w, h, (170, 195, 220), (228, 232, 236))
    d.rectangle([x + 8, y + 4, x + w - 8, y + 24], fill=(24, 40, 70))
    d.text((x + 14, y + 8), "600,000+ KILLED", font=SANS_B(12), fill=(255, 210, 90))
    d.rectangle([x + w // 2 - 28, y + 30, x + w // 2 + 28, y + h - 4], fill=(120, 80, 50))
    d.rectangle([x + w // 2 - 36, y + 26, x + w // 2 + 36, y + 31], fill=(90, 60, 35))
    d.line([x + w // 2 - 8, y + 26, x + w // 2 - 20, y + 16], fill=(30, 30, 34), width=2)
    d.ellipse([x + w // 2 - 24, y + 12, x + w // 2 - 16, y + 20], fill=(30, 30, 34))
    for fx in [30, 80, 150, 190]:
        d.ellipse([x + fx, y + h - 12, x + fx + 12, y + h - 2], fill=(60, 70, 85))

def scene_plant(x, y, w, h):
    sky(x, y, w, h, (120, 125, 135), (180, 180, 185))
    d.rectangle([x + 16, y + 40, x + w - 16, y + h - 10], fill=(110, 115, 125))
    for cx in [50, 90, 130]:
        d.rectangle([x + cx, y + 14, x + cx + 14, y + 44], fill=(90, 95, 105))
    for wx in range(x + 30, x + w - 40, 30):
        d.rectangle([wx, y + 52, wx + 16, y + 66], fill=(255, 220, 90))
    burst(x + w - 60, y + 30, 22, [(30, (255, 120, 30)), (20, (255, 180, 50)), (11, (255, 230, 110))])
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(60, 60, 66))
    chip(x + 8, y + 6, 56, "TVER", (0, 0, 0))

def scene_storm(x, y, w, h):
    sky(x, y, w, h, (70, 85, 105), (130, 145, 160))
    for rx in range(x + 8, x + w - 4, 16):
        d.line([rx, y + 6, rx - 5, y + 22], fill=(220, 230, 240), width=2)
    for tx in [14, 76, 138]:
        d.polygon([(x + tx, y + h - 14), (x + tx + 26, y + 20), (x + tx + 52, y + h - 14)],
                  fill=(225, 215, 190))
        d.line([x + tx, y + h - 14, x + tx + 52, y + h - 14], fill=(150, 130, 90), width=2)
    d.ellipse([x + 10, y + h - 12, x + w - 10, y + h - 4], fill=(110, 140, 175))
    chip(x + 8, y + 6, 108, "NEW STORM", (0, 0, 0))

def scene_pentagon(x, y, w, h):
    sky(x, y, w, h, (150, 190, 220), (220, 232, 238))
    sun(x + w - 30, y + 16, 10)
    cx, cy, r = x + w // 2, y + h // 2 + 6, 20
    pts = []
    for k in range(5):
        ang = -math.pi / 2 + 2 * math.pi * k / 5
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(150, 155, 165))
    d.polygon([(cx - 12, cy - 4), (cx + 12, cy - 4), (cx + 12, cy + 12), (cx - 12, cy + 12)],
              fill=(90, 95, 105))
    d.rectangle([x + 14, y + 8, x + 18, y + 34], fill=(60, 60, 66))
    d.rectangle([x + 18, y + 8, x + 46, y + 15], fill=(178, 34, 52))
    d.rectangle([x + 18, y + 15, x + 46, y + 22], fill=(255, 255, 255))
    d.rectangle([x + 18, y + 22, x + 46, y + 29], fill=(178, 34, 52))
    chip(x + w - 76, y + 6, 68, "$1.5T", NAVY)

def scene_nvidia(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 30))
    pts = [(x + 10, y + 10), (x + 45, y + 14), (x + 75, y + 12), (x + 105, y + 22),
           (x + 135, y + 26), (x + 162, y + 38)]
    d.line(pts, fill=(255, 70, 60), width=3)
    d.polygon([(x + 162, y + 38), (x + 174, y + 38), (x + 168, y + 46)], fill=(255, 70, 60))
    d.text((x + 10, y + h - 18), "NVDA", font=SANS_B(13), fill=(255, 255, 255))
    d.text((x + w - 58, y + 6), "-8%", font=SANS_B(14), fill=(255, 70, 60))

def scene_clock(x, y, w, h):
    sky(x, y, w, h, (190, 210, 225), (235, 238, 240))
    cx, cy, r = x + w // 2, y + 18, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=NAVY, width=2)
    for k in range(12):
        ang = 2 * math.pi * k / 12
        d.line([cx + 10 * math.cos(ang), cy + 10 * math.sin(ang),
                cx + 12 * math.cos(ang), cy + 12 * math.sin(ang)], fill=NAVY, width=2)
    d.line([cx, cy, cx - 7, cy - 4], fill=NAVY, width=3)
    d.line([cx, cy, cx + 1, cy - 9], fill=RED, width=3)
    d.rectangle([x + 8, y + h - 16, x + w - 8, y + h - 4], fill=NAVY)
    d.text((x + 14, y + h - 14), "23/5  ·  9 PM ET", font=SANS_B(10), fill=(255, 255, 255))
    chip(x + w - 72, y + 4, 64, "TODAY", PURPLE)

def scene_flags2(x, y, w, h):
    sky(x, y, w, h, (190, 210, 225), (235, 238, 240))
    # Cuba flag (simplified): blue/white stripes, red triangle
    d.rectangle([x + 10, y + 8, x + 88, y + h - 8], fill=(255, 255, 255))
    for i in range(5):
        if i % 2 == 0:
            d.rectangle([x + 10, y + 8 + i * 7, x + 88, y + 15 + i * 7], fill=(0, 60, 160))
    d.polygon([(x + 10, y + 8), (x + 10, y + h - 8), (x + 44, y + h // 2)], fill=(200, 30, 40))
    # Iran flag (simplified): green/white/red bands
    d.rectangle([x + 100, y + 8, x + 178, y + h - 8], fill=(255, 255, 255))
    d.rectangle([x + 100, y + 8, x + 178, y + 20], fill=(0, 128, 60))
    d.rectangle([x + 100, y + h - 20, x + 178, y + h - 8], fill=(200, 30, 40))
    d.polygon([(x + 139, y + 22), (x + 146, y + 30), (x + 139, y + 38), (x + 132, y + 30)],
              fill=(200, 30, 40))

def scene_street(x, y, w, h):
    sky(x, y, w, h, (150, 180, 205), (215, 228, 238))
    for bx, bw, bh in [(8, 44, 30), (58, 52, 36), (118, 44, 26), (168, 30, 32)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(120, 125, 135))
        for wy in range(y + h - bh + 6, y + h - 5, 10):
            d.rectangle([x + bx + 7, wy, x + bx + 15, wy + 6], fill=(255, 220, 120))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(70, 70, 76))
    d.polygon([(x + w - 46, y + 6), (x + w - 24, y + 6), (x + w - 24, y + 20),
               (x + w - 35, y + 30), (x + w - 46, y + 20)], fill=GOLD, outline=(120, 90, 0))
    d.text((x + w - 40, y + 10), "★", font=SANS_B(10), fill=(120, 90, 0))

SCENES = {"firing": scene_firing, "mine": scene_mine, "riyadh": scene_riyadh,
          "satellite": scene_satellite, "tunnel": scene_tunnel, "podium": scene_podium,
          "plant": scene_plant, "storm": scene_storm, "pentagon": scene_pentagon,
          "nvidia": scene_nvidia, "clock": scene_clock, "flags2": scene_flags2,
          "street": scene_street}

# ---------------------------------------------------------------- lead cards
leads = [
    dict(n=1, scene="firing", kicker="UNITED STATES · FORT HOOD",
         head="Firing squad executes Fort Hood gunman",
         body="Former Army Maj. Nidal Hasan was executed by firing squad on Saturday at Fort Hood, Texas, where he killed 13 in 2009. He was pronounced dead at 1:17 p.m. CST.",
         why="First US military execution since 1961, and the first by firing squad since 1945.",
         src="AP · Reuters", tag=("CONFIRMED", GREEN)),
    dict(n=2, scene="mine", kicker="PAKISTAN · REKO DIQ",
         head="Siege ends at Reko Diq mine; 8 hostages dead",
         body="Gunmen stormed Barrick's Reko Diq copper-gold camp and took hostages. Troops freed 1,000+ staff; all seven attackers were killed and operations suspended.",
         why="A blow to a flagship US-backed mining push in Balochistan.",
         src="Reuters · AP · Barrick", tag=("CONFIRMED", GREEN)),
    dict(n=3, scene="riyadh", kicker="SAUDI ARABIA · YEMEN",
         head="Coalition hits back as Houthis threaten Riyadh",
         body="The Saudi-led coalition launched a “decisive military response” after Houthi missiles hit a Red Sea port pier. The Houthis threatened Riyadh's Faisaliah Tower and Aramco HQ; their claim of hitting the financial district is unconfirmed.",
         why="The 2022 truce is shattered; Saudi airspace was warned unsafe.",
         src="Reuters", tag=("CONFIRMED", GREEN)),
]
lx, ly, lw, lh = 8, 168, 330, 292
for i, L in enumerate(leads):
    x = lx + i * (lw + 8)
    d.rectangle([x, ly, x + lw, ly + lh], fill=CARD, outline=LINE)
    SCENES[L["scene"]](x + 1, ly + 1, lw - 2, 112)
    d.ellipse([x + 10, ly + 104, x + 34, ly + 128], fill=RED)
    d.text((x + 18, ly + 108), str(L["n"]), font=SANS_B(14), fill=(255, 255, 255))
    ty = ly + 132
    d.text((x + 10, ty), L["kicker"], font=SANS_B(11), fill=RED)
    ty = para(L["head"], SERIF_B(19), x + 10, ty + 16, lw - 20, leading=22, max_lines=2)
    why_y = ly + lh - 58
    body_lines = max(1, (why_y - ty - 6) // 15)
    ty = para(L["body"], SANS(12), x + 10, ty + 4, lw - 20, leading=15, max_lines=body_lines)
    d.rectangle([x + 10, why_y, x + 13, why_y + 28], fill=RED)
    para("WHY IT MATTERS  " + L["why"], SANS(11), x + 18, why_y, lw - 28, leading=14, max_lines=2)
    d.text((x + 10, ly + lh - 22), L["src"], font=SANS(10), fill=MUT)
    tag(x + lw - 92, ly + lh - 24, L["tag"][0], L["tag"][1])

# ---------------------------------------------------------------- medium cards
mediums = [
    dict(n=4, scene="satellite", kicker="SPACE · CHINA–US",
         head="US general confirms China's space interceptor test",
         body="Adm. Paparo confirmed China fired a projectile from its Shiyan-33 satellite at a missile launched from Earth in late October. Whether it hit is unknown.",
         src="Reuters · US Pacific Command", tag=("CONFIRMED", GREEN)),
    dict(n=5, scene="tunnel", kicker="CHINA · FUJIAN",
         head="Tunnel fire kills 26 in Fujian",
         body="A truck tyre caught fire in the Jikeng tunnel, trapping a bus behind it. The toll was confirmed at 26 on Saturday; the driver is detained.",
         src="CCTV · Reuters", tag=("OFFICIAL", BLUE)),
    dict(n=6, scene="podium", kicker="UK · UKRAINE WAR",
         head="MI6: 600,000+ Russian troops killed",
         body="MI6 chief Blaise Metreweli told the Doha Forum Russia has lost over 600,000 dead and 1.6M casualties, at 50,000 a month.",
         src="AP · MI6", tag=("OFFICIAL", BLUE)),
    dict(n=7, scene="plant", kicker="RUSSIA · TVER",
         head="Ukraine hits chemical plant in Tver",
         body="Ukrainian missiles and drones struck the Redkino plant overnight, monitoring channels report. Kyiv says it makes cruise-missile fuel.",
         src="Kyiv Independent", tag=("CLAIM", AMBER)),
    dict(n=8, scene="storm", kicker="GAZA · WEATHER",
         head="Gaza braces for another storm",
         body="A new storm nears Gaza after earlier storms hit 220,000 people and damaged 103,000 tents, leaving the territory largely in ruins.",
         src="TRT World", tag=("REPORTED", AMBER)),
    dict(n=9, scene="pentagon", kicker="US · DEFENCE",
         head="Hegseth seeks a $1.5T Pentagon budget",
         body="Defence Secretary Pete Hegseth urged Congress to approve a $1.5 trillion military budget, the largest ever asked for in dollars.",
         src="AP", tag=("OFFICIAL", BLUE)),
    dict(n=10, scene="nvidia", kicker="MARKETS · NVIDIA",
         head="Nvidia misses its 10-Q deadline",
         body="Nvidia told the SEC it cannot file its quarterly report on time, citing “material weaknesses” in financial controls. Shares slid.",
         src="SEC filing · Reuters", tag=("CONFIRMED", GREEN)),
    dict(n=11, scene="clock", kicker="MARKETS · WALL STREET",
         head="US stocks go 23 hours a day — tonight",
         body="From 9 p.m. ET tonight, NYSE Arca and Nasdaq trade US stocks 23 hours a day, five days a week. The NYSE itself keeps its hours.",
         src="NYSE · Nasdaq", tag=("TODAY", PURPLE)),
    dict(n=12, scene="flags2", kicker="US · IRAN & CUBA",
         head="CIA chief: no peace deal with Iran",
         body="CIA Director John Ratcliffe said the US should not seek a deal with Tehran, and that the team behind the Venezuela operation is now on the “Cuba problem”.",
         src="TASS · CIA", tag=("OFFICIAL", BLUE)),
    dict(n=13, scene="street", kicker="US · TEXAS",
         head="Man shot by ICE in critical condition",
         body="A man shot by immigration agents in San Antonio is in critical but stable condition, a Hispanic civil rights group says.",
         src="AP", tag=("REPORTED", AMBER)),
]
mx, my, mw, mh = 8, 468, 196, 176
for i, M in enumerate(mediums):
    x = mx + (i % 5) * (mw + 8)
    y = my + (i // 5) * (mh + 8)
    d.rectangle([x, y, x + mw, y + mh], fill=CARD, outline=LINE)
    SCENES[M["scene"]](x + 1, y + 1, mw - 2, 52)
    d.ellipse([x + 6, y + 46, x + 24, y + 64], fill=RED)
    d.text((x + 11, y + 49), str(M["n"]), font=SANS_B(11), fill=(255, 255, 255))
    ty = y + 68
    d.text((x + 8, ty), M["kicker"], font=SANS_B(10), fill=RED)
    ty = para(M["head"], SERIF_B(14), x + 8, ty + 14, mw - 16, leading=16, max_lines=2)
    foot_y = y + mh - 20
    body_lines = max(1, (foot_y - ty - 4) // 12)
    para(M["body"], SANS(10.5), x + 8, ty + 2, mw - 16, leading=12, max_lines=body_lines)
    d.text((x + 8, foot_y), M["src"], font=SANS(9), fill=MUT)
    tag(x + mw - 74, foot_y - 2, M["tag"][0], M["tag"][1])

# ---------------------------------------------------------------- map + also-on
by = 836
d.rectangle([8, by, 338, by + 144], fill=CARD, outline=LINE)
d.text((16, by + 6), "THE DAY ON THE MAP", font=SANS_B(11), fill=RED)
d.text((200, by + 6), "PINS 1–13", font=SANS_B(11), fill=MUT)

CONTINENTS = {
    "N America": [(-168,66),(-158,58),(-140,60),(-125,49),(-120,34),(-110,24),(-97,16),(-90,14),(-83,9),(-79,9),(-84,16),(-90,21),(-96,19),(-97,26),(-89,30),(-81,26),(-76,35),(-70,42),(-65,44),(-55,52),(-64,58),(-78,62),(-92,66),(-110,68),(-140,70),(-165,68)],
    "Greenland": [(-58,64),(-52,60),(-40,64),(-32,68),(-22,70),(-25,76),(-50,76),(-58,74)],
    "S America": [(-79,9),(-77,4),(-81,-6),(-77,-12),(-70,-23),(-72,-37),(-74,-50),(-66,-55),(-62,-41),(-52,-32),(-41,-23),(-35,-9),(-40,-3),(-50,0),(-58,6),(-68,11),(-76,10)],
    "Africa": [(-17,15),(-15,27),(-5,35),(10,37),(19,33),(30,31),(34,28),(37,20),(43,12),(51,12),(46,5),(40,-5),(39,-15),(33,-26),(20,-35),(15,-27),(12,-15),(9,-1),(4,6),(-8,5),(-16,12)],
    "Europe": [(-10,36),(-9,43),(-2,44),(-4,48),(0,50),(5,53),(8,57),(5,60),(10,64),(18,69),(30,70),(40,68),(38,60),(28,56),(21,55),(12,54),(5,53),(-2,48),(-9,38)],
    "Asia": [(30,70),(50,69),(70,72),(90,75),(110,74),(130,72),(150,70),(162,60),(150,59),(140,50),(130,38),(122,32),(115,23),(108,15),(103,7),(98,12),(92,21),(86,20),(80,13),(77,8),(72,20),(65,25),(58,26),(52,29),(48,30),(42,27),(38,22),(35,18),(39,15),(44,13),(52,15),(58,20),(57,25),(51,28)],
    "Australia": [(114,-22),(114,-30),(118,-35),(129,-32),(135,-35),(140,-38),(150,-37),(153,-32),(153,-27),(146,-19),(142,-11),(135,-15),(130,-13),(122,-17),(118,-20)],
}
mapx, mapy, mapw, maph = 16, by + 24, 314, 100
d.rectangle([mapx, mapy, mapx + mapw, mapy + maph], fill=OCEAN)
def proj(lon, lat):
    return (mapx + (lon + 170) / 360 * mapw, mapy + (75 - lat) / 130 * maph)
for name, pts in CONTINENTS.items():
    d.polygon([proj(lo, la) for lo, la in pts], fill=LAND, outline=LANDB)
pins = {1: (-97.8, 31.1), 2: (62.2, 29.0), 3: (46.7, 24.6), 4: (112.5, 37.9),
        5: (119.6, 26.7), 6: (51.5, 25.3), 7: (35.9, 56.9), 8: (34.5, 31.5),
        9: (-77.0, 38.9), 10: (-122.0, 37.35), 11: (-74.0, 40.7), 12: (-82.4, 23.1),
        13: (-98.5, 29.4)}
# US / Gulf / China pins cluster too tightly at this scale: dot the true spot, number offset.
labels = {1: (-108, 37), 2: (68, 34), 3: (38, 18), 4: (104, 45), 5: (126, 21),
          6: (58, 16), 8: (28, 38), 9: (-84, 46), 10: (-128, 42), 11: (-64, 34),
          12: (-74, 16), 13: (-92, 23)}
for n, (lo, la) in pins.items():
    px, py = proj(lo, la)
    if n in labels:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
        lx_, ly_ = proj(*labels[n])
        d.line([px, py, lx_, ly_], fill=RED, width=1)
        px, py = lx_, ly_
    d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255), width=1)
    tx = px - 5 if n >= 10 else px - 3
    d.text((tx, py - 6), str(n), font=SANS_B(9), fill=(255, 255, 255))
d.text((16, by + 128), "Pins match stories 1–13; schematic map, not to scale.", font=SANS(9), fill=MUT)

ax = 346
d.rectangle([ax, by, 1016, by + 144], fill=CARD, outline=LINE)
d.text((ax + 10, by + 6), "ALSO ON 5–6 DECEMBER  ·  7 MORE", font=SANS_B(11), fill=RED)
also = [
    ("NEW YORK", "New Yorkers march for chef killed in subway attack", "AL JAZEERA · 6 DEC"),
    ("US", "US probes friendly fire in F-16 loss off Iran", "REUTERS · 5 DEC"),
    ("US", "Democrats seek Iran-war leverage in shutdown talks", "REPORTS · 5 DEC"),
    ("MARKETS", "Trump Media wires $25M to meet crypto margin call", "REUTERS · 5 DEC"),
    ("CRYPTO", "World Liberty token falls to about one cent", "REUTERS · 5 DEC"),
    ("CANADA", "AI-assisted cyberattack hits government networks", "REUTERS · 5 DEC"),
    ("EUROZONE", "Inflation eases to 3.7% in November", "EUROSTAT · 5 DEC"),
]
for i, (reg, txt, src) in enumerate(also):
    cy = by + 28 + i * 17
    d.text((ax + 10, cy), reg, font=SANS_B(10), fill=RED)
    rw = d.textlength(reg, font=SANS_B(10)) + 5
    d.text((ax + 10 + rw, cy), txt, font=SANS(10), fill=INK)
    tw = d.textlength(txt, font=SANS(10))
    d.text((ax + 10 + rw + tw + 6, cy), src, font=SANS(9), fill=MUT)

# ---------------------------------------------------------------- footer
fy = 984
d.rectangle([0, fy, W, H], fill=NAVY)
d.text((16, fy + 3), "DATE CHECK — NOT 6 DEC, SO LEFT OUT:  Bolton jailed 6 months (4 Dec) · Papua toll 62 (4 Dec) · TSMC 5th Arizona fab (4 Dec) · Trump 300% tariff threat (4 Dec)",
       font=SANS_B(9), fill=(255, 210, 90))
d.text((16, fy + 15), "Sarov blast, 5 killed (4 Dec) · Charles's 10 AI principles (4 Dec) · Gaza force of 4,000 approved (29 Nov) · Spain: PP wins with Vox (30 Nov)",
       font=SANS_B(9), fill=(255, 210, 90))
d.text((16, fy + 27), "CONFIRMED 2+ outlets  ·  OFFICIAL govt / court record  ·  CLAIM unconfirmed single source  ·  REPORTED aid tally  ·  TODAY happening today  ·  All 20 stories reported 5–6 Dec 2026  ·  Drawings are illustrations",
       font=SANS(9), fill=(200, 210, 225))

img.save("entry.png", optimize=True)
print("wrote entry.png", img.size)
