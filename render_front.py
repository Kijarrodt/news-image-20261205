#!/usr/bin/env python3
"""Draw the front page for Saturday 5 December 2026 as one 1024x1024 PNG.

Layout (fresh design): masthead with the full date -> dark hero panel on
the Ukraine power cuts (drawn night skyline) -> two lead boxes (Gambia
vote, Fort Hood execution) -> 8 regional cards with drawn icons -> a
world map with pins + a Day in Numbers panel -> 15 one-line briefs ->
sources footer. Every picture is drawn in code with Pillow; no photos.

Run:  python3 render_front.py   # writes entry.png next to this file
"""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 24
CW = W - 2 * MARGIN  # 976

PAPER = (247, 243, 232)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
RULE = (180, 172, 150)
NAVY = (22, 40, 63)
NAVY2 = (31, 58, 95)
CREAM = (245, 238, 220)
GOLD = (201, 162, 39)
RED = (179, 39, 30)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, fill, max_w, leading):
    """Draw wrapped paragraph; return y just below the last line."""
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_size(draw, texts, path, start, max_w, minimum):
    """Largest font size (<= start) at which every text fits on one line."""
    size = start
    while size > minimum:
        fnt = font(path, size)
        if all(draw.textlength(t, font=fnt) <= max_w for t in texts):
            return fnt
        size -= 1
    return font(path, minimum)


# ---------------------------------------------------------------- data

HERO = {
    "tag": "LEAD  ·  EUROPE  ·  ENERGY & WAR",
    "headline": "Ukraine enforces all-day power cuts after grid strikes",
    "bullets": [
        "Russian strikes hit power in eight regions, incl. Odesa and Kharkiv.",
        "Kyiv and Dnipro face the hardest supply limits.",
        "Zaporizhzhia plant: 28th blackout; truce floated to fix its line.",
    ],
}

LEADS = [
    {
        "tag": "AFRICA  ·  ELECTION",
        "headline": "Gambia votes as Barrow seeks a third term",
        "facts": [
            "1.1 million voters choose among 7 candidates.",
            "Prices, blackouts and a broken term-limit promise shape the vote.",
        ],
        "art": "ballot",
    },
    {
        "tag": "AMERICAS  ·  JUSTICE",
        "headline": "Fort Hood set for first military execution since 1961",
        "facts": [
            "Firing squad at 1 p.m. CST for the 2009 shooting that killed 13.",
            "The Supreme Court refused a final stay on Friday.",
        ],
        "art": "court",
    },
]

# (region, colour, icon, headline, fact)
CARDS = [
    ("ASIA", (31, 90, 140), "plane",
     "SpiceJet halts scheduled flights for six days",
     "Cash crunch grounds the carrier 5–10 Dec; charters keep flying."),
    ("MIDDLE EAST", (14, 120, 110), "forum",
     "24th Doha Forum opens on \u2018Global Trust\u2019",
     "6,750 people from 126 countries gather in Doha."),
    ("OCEANIA", (200, 80, 20), "flame",
     "Total fire bans grip Sydney in 40\u00b0C heat",
     "El Ni\u00f1o heat; 300 heat kits for vulnerable residents."),
    ("AFRICA", (60, 130, 70), "storm",
     "Gales and hail batter KwaZulu-Natal coast",
     "Trees felled, a farm worker hurt; level-2 storm alert."),
    ("AMERICAS", (140, 90, 30), "barrier",
     "Diesel-subsidy strike hits day six nationwide",
     "Blockades in Santa Cruz and Potos\u00ed; talks break down."),
    ("AMERICAS", (170, 140, 20), "flag",
     "Gonz\u00e1lez & Machado rally at Coromoto",
     "Exile returnee joins Machado at the pilgrimage."),
    ("EUROPE", (22, 40, 63), "podium",
     "Meloni gives keynote at Rome Atreju rally",
     "With Le Pen and Abascal at the Circus Maximus."),
    ("EUROPE", (40, 110, 60), "ball",
     "16 UEFA sides play 2027 WWC deciders",
     "Final direct Brazil 2027 berths on the line."),
]

BRIEFS = [
    "Modi & Shah lead police summit at Tirupati",
    "Mitsotakis opens Gulf tour in Abu Dhabi",
    "SpaceX Falcon 9 NROL-132 launches 19:48 UTC",
    "Antonelli is F1 champion \u2014 youngest ever",
    "Tokyo Grand Slam opens two days of judo",
    "Jamaica face Canada in Concacaf W final",
    "Chelsea host Liverpool, 12:30 GMT",
    "Pirates host Berkane in CAF Champions League",
    "NBA Cup QFs: Celtics-Pistons, Grizzlies-Blazers",
    "College finals: Georgia-Texas, Indiana-UCLA",
    "Chess: Sindarov leads Gukesh 5.5\u20133.5",
    "NZ fire risk as 35\u00b0C amid west gales",
    "World Soil Day targets soil compaction",
    "Hanukkah: first full day, candles at dusk",
    "Thailand honours late King Bhumibol",
]

NUMBERS = [
    ("1.1M", "Gambian voters"),
    ("7", "candidates"),
    ("8", "regions lose power"),
    ("40\u00b0C", "in Sydney"),
    ("6,750", "at Doha Forum"),
    ("5.5\u20133.5", "Sindarov\u2013Gukesh"),
]

# coarse continent outlines, (lon, lat)
CONTINENTS = {
    "namerica": [(-168, 66), (-150, 70), (-135, 68), (-125, 70),
                 (-115, 68), (-100, 68), (-90, 66), (-80, 62),
                 (-70, 58), (-60, 50), (-65, 44), (-70, 40),
                 (-75, 35), (-80, 30), (-85, 29), (-90, 28),
                 (-95, 25), (-97, 18), (-100, 16), (-105, 20),
                 (-110, 24), (-115, 29), (-120, 34), (-125, 42),
                 (-125, 49), (-135, 58), (-150, 60), (-160, 58),
                 (-165, 62)],
    "greenland": [(-58, 64), (-45, 60), (-40, 70), (-55, 76), (-65, 75)],
    "samerica": [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5),
                 (-40, -10), (-35, -15), (-40, -25), (-48, -30),
                 (-55, -35), (-65, -40), (-70, -50), (-73, -40),
                 (-75, -25), (-80, -15), (-80, -5)],
    "africa": [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32),
               (30, 31), (35, 28), (43, 12), (51, 10), (48, 0),
               (40, -10), (35, -20), (30, -30), (20, -35), (15, -30),
               (12, -18), (9, -5), (9, 4), (-8, 5), (-15, 12)],
    "europe": [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
               (10, 59), (18, 56), (21, 55), (24, 59), (28, 60),
               (30, 62), (32, 60), (30, 55), (28, 50), (23, 45),
               (19, 42), (15, 44), (12, 44), (8, 44), (3, 43),
               (-2, 37), (-6, 36)],
    "asia": [(30, 62), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76),
             (130, 72), (150, 70), (170, 66), (178, 65), (170, 60),
             (160, 55), (150, 50), (140, 45), (135, 35), (127, 33),
             (122, 30), (120, 25), (110, 20), (105, 10), (100, 8),
             (95, 15), (90, 22), (85, 20), (80, 15), (75, 10),
             (70, 20), (65, 25), (60, 25), (55, 26), (50, 29),
             (48, 30), (43, 35), (40, 36), (36, 36), (30, 40),
             (28, 45), (30, 55)],
    "australia": [(113, -22), (114, -30), (115, -35), (120, -34),
                  (129, -32), (132, -32), (137, -35), (140, -38),
                  (145, -38), (150, -37), (153, -32), (153, -27),
                  (150, -22), (146, -19), (142, -15), (142, -11),
                  (136, -12), (132, -11), (126, -14), (122, -17),
                  (118, -20)],
    "japan": [(130, 31), (133, 34), (137, 36), (140, 38), (141, 41),
              (143, 43), (141, 45), (138, 40), (135, 35), (131, 33)],
    "uk": [(-5, 50), (-3, 53), (-2, 55), (-5, 58), (-6, 55), (-5, 52)],
}

PINS = [  # (lon, lat, label or None)
    (30.52, 50.45, "KYIV"), (-15.31, 13.44, "BANJUL"),
    (-97.78, 31.13, None),
    (78.96, 20.59, None), (51.53, 25.29, "DOHA"),
    (151.21, -33.87, "SYDNEY"), (31.02, -29.86, None),
    (-68.12, -16.49, None), (-66.0, 9.0, None),
    (12.50, 41.90, None), (139.65, 35.68, None),
    (6.14, 46.20, None),
]


# ---------------------------------------------------------------- pictures

def draw_skyline(d, x, y, w, h):
    """Night city with mostly dark windows, a pylon and lightning."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 32, 55))
    # stars (fixed positions)
    for sx, sy in [(0.08, 0.12), (0.22, 0.07), (0.38, 0.16), (0.55, 0.08),
                   (0.68, 0.18), (0.82, 0.06), (0.92, 0.2), (0.47, 0.22),
                   (0.15, 0.28), (0.75, 0.3)]:
        d.ellipse([x + sx * w - 1, y + sy * h - 1,
                   x + sx * w + 1, y + sy * h + 1], fill=(220, 225, 235))
    # horizon glow
    d.rectangle([x, y + h - 46, x + w, y + h], fill=(52, 44, 28))
    d.rectangle([x, y + h - 46, x + w, y + h - 42], fill=(232, 113, 10))
    # buildings, back row
    back = [(0.00, 0.55, 0.13, 0.98), (0.12, 0.45, 0.24, 0.98),
            (0.23, 0.58, 0.34, 0.98), (0.33, 0.48, 0.46, 0.98),
            (0.45, 0.60, 0.56, 0.98), (0.55, 0.42, 0.68, 0.98),
            (0.67, 0.56, 0.78, 0.98), (0.77, 0.47, 0.89, 0.98),
            (0.88, 0.58, 1.00, 0.98)]
    for bx0, by0, bx1, by1 in back:
        d.rectangle([x + bx0 * w, y + by0 * h, x + bx1 * w, y + by1 * h],
                    fill=(10, 20, 34))
    # lit windows: few and scattered, most windows dark
    lit = [(0.05, 0.62), (0.16, 0.52), (0.27, 0.64), (0.38, 0.55),
           (0.50, 0.66), (0.60, 0.50), (0.72, 0.62), (0.82, 0.54),
           (0.93, 0.65), (0.19, 0.70), (0.44, 0.72), (0.66, 0.68),
           (0.86, 0.70)]
    for lx, ly in lit:
        d.rectangle([x + lx * w, y + ly * h, x + lx * w + 5, y + ly * h + 7],
                    fill=(242, 193, 78))
    # transmission pylon on the right
    px, py = x + 0.86 * w, y + 0.30 * h
    d.line([px - 16, py + 62, px, py, px + 16, py + 62], fill=(110, 127, 146),
           width=3)
    d.line([px - 26, py + 12, px + 26, py + 12], fill=(110, 127, 146), width=3)
    d.line([px - 20, py + 26, px + 20, py + 26], fill=(110, 127, 146), width=2)
    # lightning bolt, left of the pylon
    bx, by = x + 0.60 * w, y + 0.06 * h
    bolt = [(bx, by), (bx + 16, by), (bx + 6, by + 34), (bx + 20, by + 34),
            (bx - 4, by + 78), (bx + 2, by + 40), (bx - 8, by + 40)]
    d.polygon(bolt, fill=(255, 211, 77))
    d.polygon([(bx + 4, by + 6), (bx + 12, by + 6), (bx + 6, by + 30),
               (bx + 14, by + 30), (bx + 1, by + 62), (bx + 4, by + 38),
               (bx - 2, by + 38)], fill=(255, 240, 180))


def draw_ballot(d, x, y, w, h):
    """Ballot box in Gambian flag stripes, ballot going in, green tick."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    # ballot paper sliding into the slot
    d.polygon([(x + 38, y + 6), (x + 74, y + 6), (x + 66, y + 44),
               (x + 30, y + 44)], fill=WHITE, outline=(120, 115, 100))
    d.line([x + 42, y + 16, x + 66, y + 16], fill=(150, 145, 130), width=2)
    d.line([x + 44, y + 24, x + 64, y + 24], fill=(150, 145, 130), width=2)
    # box: red / blue / green stripes with white separators
    d.rectangle([x + 14, y + 44, x + w - 14, y + 62], fill=(206, 17, 38))
    d.rectangle([x + 14, y + 62, x + w - 14, y + 64], fill=WHITE)
    d.rectangle([x + 14, y + 64, x + w - 14, y + 84], fill=(12, 35, 122))
    d.rectangle([x + 14, y + 84, x + w - 14, y + 86], fill=WHITE)
    d.rectangle([x + 14, y + 86, x + w - 14, y + 104], fill=(0, 122, 61))
    d.rectangle([x + 14, y + 44, x + w - 14, y + 104],
                outline=(90, 85, 70), width=2)
    d.rectangle([x + 44, y + 40, x + 68, y + 46], fill=(26, 26, 26))
    # green tick across the box front
    d.line([x + 26, y + 82, x + 44, y + 98, x + 82, y + 58],
           fill=(0, 140, 70), width=6, joint="curve")


def draw_court(d, x, y, w, h):
    """Courthouse: pediment, columns, steps; a small scale above."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
    # pediment
    d.polygon([(x + 8, y + 34), (x + w // 2, y + 8), (x + w - 8, y + 34)],
              fill=(120, 118, 110))
    d.polygon([(x + 18, y + 32), (x + w // 2, y + 15), (x + w - 18, y + 32)],
              fill=(150, 148, 138))
    # columns
    for cx in (x + 18, x + 42, x + 66, x + 90):
        d.rectangle([cx, y + 38, cx + 8, y + 88], fill=(200, 196, 184),
                    outline=(120, 118, 110))
    # steps
    d.rectangle([x + 8, y + 90, x + w - 8, y + 96], fill=(150, 148, 138))
    d.rectangle([x + 4, y + 96, x + w - 4, y + 102], fill=(120, 118, 110))
    # scales of justice above the pediment
    sx, sy = x + w // 2, y + 2
    d.line([sx, sy, sx, sy + 4], fill=(90, 85, 70), width=2)


def draw_icon(d, kind, x, y, s, colour):
    """Small geometric icon in a s x s box."""
    if kind == "plane":
        d.polygon([(x + 2, y + s * 0.55), (x + s - 4, y + s * 0.42),
                   (x + s - 2, y + s * 0.52), (x + 2, y + s * 0.65)],
                  fill=colour)
        d.polygon([(x + s * 0.45, y + s * 0.30), (x + s * 0.55, y + s * 0.30),
                   (x + s * 0.62, y + s * 0.55), (x + s * 0.40, y + s * 0.55)],
                  fill=colour)
        d.polygon([(x + s * 0.55, y + s * 0.62), (x + s * 0.68, y + s * 0.62),
                   (x + s * 0.72, y + s * 0.78), (x + s * 0.58, y + s * 0.78)],
                  fill=colour)
    elif kind == "forum":
        d.rounded_rectangle([x + 1, y + 2, x + s * 0.62, y + s * 0.55],
                            radius=4, fill=colour)
        d.polygon([(x + 6, y + s * 0.55), (x + 12, y + s * 0.55),
                   (x + 6, y + s * 0.68)], fill=colour)
        d.rounded_rectangle([x + s * 0.38, y + s * 0.42, x + s - 1,
                             y + s * 0.92], radius=4, fill=(90, 90, 90))
        d.polygon([(x + s - 12, y + s * 0.92), (x + s - 6, y + s * 0.92),
                   (x + s - 6, y + s - 1)], fill=(90, 90, 90))
    elif kind == "flame":
        d.polygon([(x + s * 0.5, y + 1), (x + s * 0.82, y + s * 0.45),
                   (x + s * 0.95, y + s * 0.70), (x + s * 0.72, y + s - 1),
                   (x + s * 0.28, y + s - 1), (x + s * 0.05, y + s * 0.70),
                   (x + s * 0.18, y + s * 0.45)], fill=colour)
        d.polygon([(x + s * 0.5, y + s * 0.45), (x + s * 0.68, y + s * 0.68),
                   (x + s * 0.5, y + s * 0.88), (x + s * 0.32, y + s * 0.68)],
                  fill=(255, 211, 77))
    elif kind == "storm":
        d.ellipse([x + 1, y + 4, x + s * 0.55, y + s * 0.5], fill=colour)
        d.ellipse([x + s * 0.35, y + 1, x + s * 0.95, y + s * 0.5], fill=colour)
        d.rectangle([x + 3, y + s * 0.38, x + s - 3, y + s * 0.52], fill=colour)
        d.polygon([(x + s * 0.55, y + s * 0.5), (x + s * 0.68, y + s * 0.5),
                   (x + s * 0.55, y + s * 0.78), (x + s * 0.66, y + s * 0.78),
                   (x + s * 0.48, y + s - 1)], fill=(255, 211, 77))
        d.line([x + 4, y + s * 0.62, x + 2, y + s * 0.85], fill=colour, width=2)
        d.line([x + s * 0.85, y + s * 0.62, x + s * 0.87, y + s * 0.85],
               fill=colour, width=2)
    elif kind == "barrier":
        d.rectangle([x + 1, y + s * 0.26, x + s - 1, y + s * 0.54], fill=colour)
        for i in range(3):
            x0 = x + 3 + i * (s - 6) // 3
            d.polygon([(x0, y + s * 0.26), (x0 + 7, y + s * 0.26),
                       (x0 + 2, y + s * 0.54), (x0 - 5, y + s * 0.54)],
                      fill=WHITE)
        d.line([x + 5, y + s * 0.54, x + 5, y + s - 2], fill=colour, width=4)
        d.line([x + s - 6, y + s * 0.54, x + s - 6, y + s - 2], fill=colour,
               width=4)
    elif kind == "flag":
        d.line([x + 4, y + 2, x + 4, y + s - 2], fill=(90, 85, 70), width=3)
        d.polygon([(x + 5, y + 3), (x + s - 1, y + 7), (x + s - 6, y + 13),
                   (x + s - 1, y + 19), (x + 5, y + 21)], fill=colour)
    elif kind == "podium":
        # megaphone: cone, mouth rim, handle
        d.polygon([(x + 3, y + s * 0.30), (x + s - 2, y + 1),
                   (x + s - 2, y + s - 8), (x + 3, y + s * 0.62)],
                  fill=colour)
        d.line([x + s - 4, y + 2, x + s - 4, y + s - 8], fill=WHITE, width=3)
        d.rectangle([x + 6, y + s * 0.62, x + 12, y + s - 1], fill=colour)
    elif kind == "ball":
        d.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=colour, width=3)
        d.polygon([(x + s * 0.5, y + s * 0.28), (x + s * 0.68, y + s * 0.42),
                   (x + s * 0.62, y + s * 0.64), (x + s * 0.38, y + s * 0.64),
                   (x + s * 0.32, y + s * 0.42)], fill=colour)
        for px, py in [(0.28, 0.25), (0.72, 0.25), (0.2, 0.55), (0.8, 0.55),
                       (0.5, 0.85)]:
            d.ellipse([x + px * s - 2, y + py * s - 2, x + px * s + 2,
                       y + py * s + 2], fill=colour)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    f_kick = font(SANS_B, 15)
    f_date = font(SERIF_B, 46)
    f_sub = font(SANS, 15)
    kick = "THE WORLD IN ONE PAGE"
    d.text(((W - d.textlength(kick, font=f_kick)) / 2, 12), kick,
           font=f_kick, fill=RED)
    date = "SATURDAY 5 DECEMBER 2026"
    d.text(((W - d.textlength(date, font=f_date)) / 2, 30), date,
           font=f_date, fill=INK)
    sub = "26 stories  ·  7 regions  ·  Every event happened or was first reported on 5 December 2026"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 82), sub,
           font=f_sub, fill=MUTED)
    d.line([MARGIN, 102, W - MARGIN, 102], fill=INK, width=3)
    d.line([MARGIN, 106, W - MARGIN, 106], fill=INK, width=1)

    # ---- hero: Ukraine, dark panel
    hx, hy, hw, hh = MARGIN, 114, CW, 206
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=NAVY)
    # illustration on the right
    ix, iy, iw, ih = hx + hw - 372, hy + 10, 362, hh - 20
    draw_skyline(d, ix, iy, iw, ih)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=(90, 105, 130), width=1)
    # text on the left
    tx, tw = hx + 18, hw - 372 - 36
    f_tag = font(SANS_B, 13)
    d.text((tx, hy + 12), HERO["tag"], font=f_tag, fill=GOLD)
    f_head = font(SERIF_B, 31)
    y = para(d, tx, hy + 34, HERO["headline"], f_head, CREAM, tw, 36)
    f_bul = font(SANS, 14)
    y += 6
    for b in HERO["bullets"]:
        d.text((tx, y), "\u2022", font=f_bul, fill=GOLD)
        y = para(d, tx + 16, y, b, f_bul, (214, 220, 230), tw - 16, 18)
        y += 2

    # ---- two lead boxes
    ly, lh = 330, 154
    lw = (CW - 12) // 2
    f_ltag = font(SANS_B, 12)
    f_lhead = font(SERIF_B, 20)
    f_lfact = font(SANS, 13)
    for i, lead in enumerate(LEADS):
        bx = MARGIN + i * (lw + 12)
        d.rectangle([bx, ly, bx + lw, ly + lh], fill=WHITE,
                    outline=RULE, width=1)
        d.rectangle([bx, ly, bx + lw, ly + 4], fill=RED if i == 0 else NAVY2)
        ax, ay, aw, ah = bx + lw - 118, ly + 14, 104, 126
        if lead["art"] == "ballot":
            draw_ballot(d, ax, ay, aw, ah)
        else:
            draw_court(d, ax, ay, aw, ah)
        tx2, tw2 = bx + 14, lw - 118 - 28
        d.text((tx2, ly + 12), lead["tag"], font=f_ltag,
               fill=RED if i == 0 else NAVY2)
        y = para(d, tx2, ly + 32, lead["headline"], f_lhead, INK, tw2, 24)
        y += 4
        for fact in lead["facts"]:
            d.text((tx2, y), "\u2022", font=f_lfact, fill=RED)
            y = para(d, tx2 + 12, y, fact, f_lfact, (60, 58, 50), tw2 - 12, 17)
            y += 2

    # ---- 8 cards, 4 x 2
    cy, ch, gap = 496, 112, 8
    cw2 = (CW - 3 * gap) // 4
    f_ctag = font(SANS_B, 10)
    f_chead = font(SANS_B, 15)
    f_cfact = font(SANS, 11)
    for i, (region, colour, icon, head, fact) in enumerate(CARDS):
        row, col = divmod(i, 4)
        bx = MARGIN + col * (cw2 + gap)
        by = cy + row * (ch + gap)
        d.rectangle([bx, by, bx + cw2, by + ch], fill=WHITE,
                    outline=RULE, width=1)
        d.rectangle([bx, by, bx + cw2, by + 4], fill=colour)
        draw_icon(d, icon, bx + 10, by + 14, 28, colour)
        d.text((bx + 46, by + 12), region, font=f_ctag, fill=colour)
        y = para(d, bx + 10, by + 42, head, f_chead, INK, cw2 - 20, 17)
        para(d, bx + 10, y + 3, fact, f_cfact, MUTED, cw2 - 20, 13)

    # ---- map + day in numbers
    my, mh = 736, 126
    mw = 620
    d.rectangle([MARGIN, my, MARGIN + mw, my + mh], fill=(220, 233, 242),
                outline=RULE, width=1)
    f_mapt = font(SANS_B, 11)
    d.text((MARGIN + 10, my + 6), "WHERE IT HAPPENED \u2014 12 PLACES, ONE DAY",
           font=f_mapt, fill=NAVY)
    map_x, map_y, map_w, map_h = MARGIN + 8, my + 24, mw - 16, mh - 30

    def proj(lon, lat):
        return (map_x + (lon + 168) / 360 * map_w,
                map_y + (78 - lat) / 136 * map_h)

    for name, pts in CONTINENTS.items():
        d.polygon([proj(lon, lat) for lon, lat in pts],
                  fill=(201, 214, 192), outline=(138, 160, 126))
    for lon, lat, label in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                  outline=WHITE, width=1)
        if label:
            f_pin = font(SANS_B, 9)
            lx = min(max(px + 7, map_x), map_x + map_w - 46)
            d.text((lx, py - 5), label, font=f_pin, fill=NAVY)
    # numbers panel
    nx = MARGIN + mw + 12
    nw = CW - mw - 12
    d.rectangle([nx, my, nx + nw, my + mh], fill=NAVY)
    d.text((nx + 12, my + 8), "THE DAY IN NUMBERS", font=f_mapt, fill=GOLD)
    f_num = font(SERIF_B, 20)
    f_nlab = font(SANS, 10)
    for i, (num, lab) in enumerate(NUMBERS):
        col, row = i % 3, i // 3
        cx = nx + 12 + col * (nw // 3)
        cy2 = my + 28 + row * 48
        d.text((cx, cy2), num, font=f_num, fill=CREAM)
        d.text((cx, cy2 + 24), lab, font=f_nlab, fill=(190, 198, 210))

    # ---- briefs
    by0 = 872
    f_bhead = font(SANS_B, 13)
    d.text((MARGIN, by0), "THE REST OF THE DAY \u2014 15 BRIEFS",
           font=f_bhead, fill=INK)
    d.line([MARGIN, by0 + 20, W - MARGIN, by0 + 20], fill=INK, width=2)
    col_w = (CW - 2 * 16) // 3
    numbered = [f"{n}. {t}" for n, t in
                zip([12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 27],
                    BRIEFS)]
    f_brief = fit_size(d, numbered, SANS, 13, col_w - 8, 10)
    f_bnum = font(SANS_B, f_brief.size)
    for i, text in enumerate(numbered):
        col, row = divmod(i, 5)
        bx = MARGIN + col * (col_w + 16)
        byy = by0 + 26 + row * 17
        num, _, rest = text.partition(". ")
        d.text((bx, byy), num + ".", font=f_bnum, fill=RED)
        d.text((bx + d.textlength(num + ". ", font=f_bnum), byy), rest,
               font=f_brief, fill=INK)

    # ---- footer
    fy = 992
    d.line([MARGIN, fy - 6, W - MARGIN, fy - 6], fill=RULE, width=1)
    f_foot = font(SANS, 11)
    foot = ("Sources: make.fun news edition of 5 Dec 2026 (provisional) \u2014 "
            "IEC \u00b7 Ukrenergo \u00b7 IAEA \u00b7 AP \u00b7 The Hindu \u00b7 F1 \u00b7 UEFA \u00b7 FIDE.  "
            "Drawn in code; no photographs.")
    d.text((MARGIN, fy), foot, font=f_foot, fill=MUTED)

    out = Path(__file__).resolve().with_name("entry.png")
    img.save(out)
    data = out.read_bytes()
    print(f"wrote {out} {len(data)} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    return out


if __name__ == "__main__":
    build()
