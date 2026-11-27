#!/usr/bin/env python3
"""news-26 b72 — layout V70. Renders entry.png 1024x1024 (PIL, build-time only).
Masthead -> DATE CHECK 2 lines -> LEFT 55%: tall map + 2x5 cards;
RIGHT 45%: 3 hero bands + ALSO 2 cols -> timeline strip -> footer.
All facts from KANON-20261126.md (26 Nov 2026, Thursday)."""
import hashlib
import math
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

NAVY = (15, 36, 64)
NAVY2 = (24, 58, 96)
INK = (18, 18, 18)
GREY = (90, 90, 90)
LINE = (200, 205, 210)
SEA = (220, 233, 242)
LAND = (185, 201, 166)
LAND_LN = (122, 139, 111)
RED = (200, 40, 40)
GREEN = (30, 123, 52)
AMBER = (166, 110, 10)
PURPLE = (122, 52, 160)
CREAM = (255, 243, 205)
CARD_BG = (255, 255, 255)

TEXT_BOXES = []   # bboxes of every drawn text run
DIVIDERS = []     # divider rects
RENDERED = []     # every rendered string (ban/count scans)


def F(bold=False, size=12):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def tw(s, font):
    return font.getlength(s)


def text(d, xy, s, font, fill, anchor="la"):
    bbox = d.textbbox(xy, s, font=font, anchor=anchor)
    TEXT_BOXES.append(bbox)
    RENDERED.append(s)
    d.text(xy, s, font=font, fill=fill, anchor=anchor)
    return bbox


def fit(s, font, max_w, what=""):
    w = tw(s, font)
    assert w <= max_w, f"TOO WIDE {what}: {w:.1f}>{max_w}: {s!r}"
    assert "\u2026" not in s, f"ellipsis in {what}: {s!r}"
    return w


def wrap(s, font, max_w, max_lines, what=""):
    assert "\u2026" not in s, f"ellipsis in {what}: {s!r}"
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(t, font) <= max_w:
            cur = t
        else:
            assert cur, f"single word too wide in {what}: {wd!r}"
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, (
        f"WRAP OVERFLOW {what}: {len(lines)}>{max_lines}: {s!r} -> {lines}")
    return lines


def tag_color(tag):
    return {"[C]": GREEN, "[R]": AMBER, "[CL]": PURPLE}[tag]


# ---------------------------------------------------------------- data
HEROES = [
    {
        "kick": "HERO 1 \u00b7 NEW YORK",
        "head": "MACY'S 100TH PARADE POSTPONED",
        "deck": ("First weather postponement in parade history; "
                 "new date Sat 28 Nov, 08:30 ET."),
        "why": ("WHY IT MATTERS: America's Thanksgiving ritual, "
                "delayed by weather for the first time."),
        "stat": "GUSTS 60 MPH \u00b7 WIND WARNING FROM 10:00",
        "label": "100TH",
        "scene": "balloon",
    },
    {
        "kick": "HERO 2 \u00b7 STRAIT OF HORMUZ",
        "head": "IRGC: TWO TANKERS HIT BY MINES",
        "deck": ("Iran claims two tankers hit mines near Khasab; "
                 "one is a 2M-barrel supertanker."),
        "why": ("WHY IT MATTERS: If true, the world's busiest oil "
                "chokepoint joins the Iran war."),
        "stat": "BRENT $93.8 \u00b7 +0.9% THU",
        "label": "2M",
        "scene": "tanker",
    },
    {
        "kick": "HERO 3 \u00b7 GLOBAL MARKETS",
        "head": "MARKETS REBOUND AFTER TARIFF SALVO",
        "deck": ("Stocks rise as Trump's tariffs on 14 partners land "
                 "softer than feared; China 20%, EU 15%."),
        "why": ("WHY IT MATTERS: Investors read the duties as "
                "negotiable, not a new trade war."),
        "stat": "STOXX +1.6% \u00b7 MSCI +0.4%",
        "label": "+1.6%",
        "scene": "chart",
    },
]

# city, tag, head, deck
CARDS = [
    ("GAZA", "[C]", "Hamas education chief killed",
     "Israeli strike kills Khaled Abu Nada, wife; 9 dead on a third night."),
    ("KYIV", "[C]", "Missile hits Kyiv mall, 7 hurt",
     "Ballistic strike on Desnianskyi mall amid 113 drones; two seriously hurt."),
    ("BOGOR", "[C]", "Mine flood: 13 dead, 13 missing",
     "Illegal gold mine floods 100m down after heavy rain."),
    ("JERUSALEM", "[C]", "Judge urges bribery charge dropped",
     "Trial judge urges prosecutors to drop Case 4000, the sole bribery count."),
    ("PYONGYANG", "[C]", "Kim tours nuclear plant",
     "Kim Jong Un urges wider use of tactical nuclear weapons, state media says."),
    ("WASHINGTON", "[CL]", "FCC clears 1M SpaceX satellites \u00b7 25 Nov",
     "Starmind orbital data-centre constellation approved; first of its kind."),
    ("LONDON", "[C]", "Net migration falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show."),
    ("MOSCOW", "[C]", "Record military budget approved",
     "Russia passes its largest post-Soviet defence budget."),
    ("BANGKOK", "[C]", "Oil depot blast injures 7",
     "Explosion at a Bangkok oil depot triggers evacuations; fire out in 30 minutes."),
    ("COLOGNE", "[C]", "Two held over synagogue plot",
     "Iraqi suspects arrested in Cologne and Heidelberg over a planned March attack."),
]

ALSO = [
    "[C] Eisenkot seals Israel coalition",
    "[C] Merz: Russia aims beyond Ukraine",
    "[R] UK on drone alert at air bases",
    "[C] Norse Atlantic halts all flights",
    "[C] Poundland fails; 11,000 jobs at risk",
    "[C] Malaysia sues Google for $146m",
    "[C] Kenya halts US-backed Ebola site",
    "[C] Belarus offers Zelensky Moscow trip",
    "[C] Kushner: Putin a 'historic figure'",
    "[C] Estonia decides to shut its border",
    "[C] Copernicus: longest run above 2\u00b0C",
    "[R] Nvidia halts AI server shipments",
    "[C] US Bitcoin funds hit record $4.94bn",
    "[C] Guinea-Bissau vote put off to 2028",
    "[C] Babcock wins \u00a38bn nuclear sub deal",
    "[C] Zelensky: US too focused on Mideast",
    "[C] DR Congo Ebola cases reach 12,021",
    "[C] Kuwait drone strike kills 2 Italians",
    "[C] Storm leaves 900k without power",
    "[CL] Myanmar rejects ICJ ruling, 25 Nov",
    "[C] UKMTO 222-26 blast near tanker",
    "[CL] UKMTO 223 hit off Khasab, 25 Nov",
    "[C] Savasleyka raid damages 5 jets",
    "[C] Philadelphia parade called off",
    "[CL] T\u00fcrk warns of atrocities, 25 Nov",
    "[CL] Houthi claim on Ras Tanura, 25 Nov",
    "[CL] Minor damage at Jazan Port, 25 Nov",
    "[CL] Eurostar walkout hits trains, 25 Nov",
    "[C] OPEC+ to meet 29 Nov on 2027 output",
    "[C] Gold $3,572/oz, down 0.2%",
    "[CL] Nvidia falls 3.91% to $149.30, 25 Nov",
    "[CL] S&P\u22120.25%; Nasdaq \u22120.62%, 25 Nov",
    "[C] Kharkiv strike kills couple, 37 & 38",
    "[C] Kryvyi Rih attack wounds 18",
    "[C] Subkhankulovo pump station ablaze",
    "[R] Cargo ship off Odesa claimed hit",
    "[CL] Brent +3.5% Wed to $94.61, 25 Nov",
]

TIMELINE = [
    "WED NIGHT \u2014 Parade balloons deflated; no second inflation",
    "THU MORNING \u2014 NBC airs the 2025 parade instead",
    "THU \u2014 US markets shut for Thanksgiving",
    "SAT \u2014 Mamdani to miss parade after foot surgery",
]

DATECHECK = [
    ("DATE CHECK \u2014 Every story in this image happened or moved on "
     "Thu 26 Nov 2026, except items tagged [CL] 25 NOV."),
    ("LEFT OUT: COP31 collapse (22 Nov) \u00b7 Huawei verdict (24 Nov) \u00b7 "
     "Dow over 50,000 (24 Nov) \u00b7 Shenzhou-24 (25 Nov) \u00b7 "
     "Ofgem energy rise (25 Nov)."),
]

# (label, lon, lat) — real coordinates of each story's city
PINS = [
    ("NEW YORK", -74.0, 40.7),
    ("KHASAB", 56.2, 26.2),
    ("KYIV", 30.5, 50.45),
    ("BOGOR", 106.8, -6.6),
    ("PYONGYANG", 125.75, 39.0),
    ("BANGKOK", 100.5, 13.75),
    ("LONDON", -0.1, 51.5),
    ("GAZA", 34.5, 31.5),
    ("OSLO", 10.75, 59.9),
    ("MOSCOW", 37.6, 55.75),
    ("BISSAU", -15.6, 11.9),
    ("KINSHASA", 15.3, -4.3),
]

# simplified continent outlines (lon, lat)
N_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
             (-85, 80), (-75, 72), (-65, 60), (-55, 52), (-60, 46),
             (-70, 42), (-75, 35), (-80, 32), (-85, 30), (-90, 21),
             (-95, 19), (-100, 16), (-105, 20), (-110, 23), (-115, 30),
             (-120, 34), (-125, 40), (-125, 49), (-135, 58), (-150, 60),
             (-165, 60)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-20, 70),
             (-25, 76), (-40, 80), (-55, 76), (-60, 74), (-58, 70)]
S_AMERICA = [(-80, 10), (-75, 11), (-70, 12), (-62, 10), (-55, 6),
             (-50, 0), (-45, -3), (-40, -5), (-35, -8), (-38, -15),
             (-40, -22), (-48, -28), (-55, -35), (-60, -38), (-65, -42),
             (-68, -50), (-70, -54), (-73, -50), (-73, -40), (-72, -30),
             (-70, -20), (-75, -15), (-80, -8), (-81, -3), (-80, 5)]
AFRICA = [(-17, 15), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37),
          (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (38, 22),
          (40, 18), (43, 12), (48, 11), (51, 10), (48, 2), (42, -2),
          (40, -10), (38, -18), (35, -25), (32, -28), (28, -33),
          (20, -35), (17, -32), (15, -27), (13, -18), (12, -10),
          (9, -2), (9, 4), (4, 6), (-8, 5), (-13, 8)]
EURASIA = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 49), (2, 51),
           (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62),
           (12, 64), (18, 69), (25, 71), (30, 70), (35, 68), (42, 68),
           (48, 69), (55, 69), (62, 70), (68, 72), (75, 73), (82, 74),
           (90, 75), (98, 76), (105, 77), (112, 74), (118, 73),
           (125, 72), (132, 72), (140, 72), (148, 71), (155, 70),
           (162, 69), (170, 67), (178, 65), (172, 62), (165, 60),
           (160, 55), (156, 51), (150, 59), (142, 54), (140, 47),
           (135, 43), (130, 42), (127, 40), (122, 38), (120, 32),
           (118, 25), (112, 21), (108, 15), (105, 9), (100, 7),
           (98, 12), (95, 16), (92, 21), (89, 22), (86, 20), (82, 17),
           (80, 13), (77, 8), (74, 12), (72, 20), (69, 22), (66, 25),
           (62, 25), (58, 26), (56, 27), (54, 27), (52, 28), (50, 29),
           (48, 30), (47, 30), (44, 29), (42, 27), (40, 24), (39, 21),
           (38, 18), (36, 15), (38, 22), (36, 27), (34, 28), (33, 29),
           (34, 31), (36, 36), (33, 35), (30, 36), (27, 37), (23, 36),
           (20, 36), (18, 38), (15, 38), (12, 38), (10, 37), (8, 39),
           (5, 38), (3, 37), (0, 36), (-2, 35), (-5, 36), (-8, 34)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33),
             (130, -32), (135, -35), (138, -35), (140, -38), (145, -38),
             (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
             (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
             (130, -13), (126, -14), (122, -17), (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (1, 51), (-2, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37),
         (140, 39), (141, 41), (142, 43), (144, 44), (141, 45),
         (140, 42), (139, 38), (137, 36), (135, 33), (132, 32)]
MADAGASCAR = [(44, -16), (47, -15), (50, -17), (49, -21), (46, -24),
              (44, -20)]
NEW_ZEALAND = [(167, -45), (170, -42), (174, -40), (176, -38),
               (178, -37), (175, -40), (172, -43), (168, -46)]
ISLANDS = [(95, 5), (105, -5), (115, -8), (120, -9), (130, -3),
           (135, -4), (140, -8), (121, 14), (122, 18), (103, 1)]
CONTINENTS = [EURASIA, N_AMERICA, S_AMERICA, AFRICA, GREENLAND,
              AUSTRALIA, UK, JAPAN, MADAGASCAR, NEW_ZEALAND]


# ---------------------------------------------------------------- checks
STOP = set("""the a an of to in on for and or with from after as at by is are
was were be been it its this that these those not no nor but so than then
when while per via vs over under into out up down all any each more most
other some such only own same off cl""".split())


def tokens(s):
    s = s.lower()

    def _n(m):
        v = m.group(0)
        if "." in v:
            v = v.rstrip("0").rstrip(".")
        return " num" + v + " "

    s = re.sub(r"\d+(?:\.\d+)?", _n, s)
    parts = re.findall(r"num\d+(?:\.\d+)?|[a-z]{2,}", s)
    return [p for p in parts if p not in STOP]


def dup_scan(units):
    toks = {name: set(tokens(txt)) for name, txt in units}
    names = list(toks)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            shared = toks[names[i]] & toks[names[j]]
            assert len(shared) < 3, (
                f"DUP {names[i]} vs {names[j]}: {sorted(shared)}")


def check_content():
    assert len(HEROES) == 3, len(HEROES)
    assert len(CARDS) == 10, len(CARDS)
    assert len(ALSO) == 37, len(ALSO)
    assert len(HEROES) + len(CARDS) + len(ALSO) == 50
    corpus = "\n".join(RENDERED)
    low = corpus.lower()
    for banned in ("third senior", "3rd senior", "bangchak",
                   "significant figure", "\u2026"):
        assert banned not in low, f"BANNED PHRASE: {banned!r}"
    assert low.count("ras tanura") == 1, "Ras Tanura must appear exactly 1x"
    assert "riyadh" not in low, "Riyadh must appear 0x"
    assert "historic figure" in low, "Kushner quote must use 'historic figure'"
    for city, tag, head, deck in CARDS:
        assert tag in ("[C]", "[R]", "[CL]"), f"card tag: {tag}"
        if "25 nov" in (head + " " + deck).lower():
            assert tag == "[CL]", f"25 Nov card must be [CL]: {head}"
    for item in ALSO:
        tag = item.split("]")[0] + "]"
        assert tag in ("[C]", "[R]", "[CL]"), f"ALSO tag: {item}"
        if "25 nov" in item.lower():
            assert tag == "[CL]", f"25 Nov ALSO must be [CL]: {item}"
    units = []
    for k, h in enumerate(HEROES):
        why_txt = h["why"].replace("WHY IT MATTERS:", "")
        units.append((f"hero{k+1}", " ".join(
            [h["head"], h["deck"], why_txt, h["stat"], h["label"]])))
    for k, (city, tag, head, deck) in enumerate(CARDS):
        units.append((f"card{k+1}", f"{city} {head} {deck}"))
    for k, item in enumerate(ALSO):
        units.append((f"also{k+1}", item))
    for k, t in enumerate(TIMELINE):
        units.append((f"timeline{k+1}", t))
    for k, t in enumerate(DATECHECK):
        units.append((f"datecheck{k+1}", t))
    dup_scan(units)


# ---------------------------------------------------------------- map
def project(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (85.0 - lat) / 145.0 * (y1 - y0)
    return x, y


def rect_point_dist(b, px, py):
    dx = max(b[0] - px, 0, px - b[2])
    dy = max(b[1] - py, 0, py - b[3])
    return math.hypot(dx, dy)


def place_labels(d, dots, box, font):
    """Greedy label placement: box >=17px from every dot centre, no overlap."""
    placed = []
    for label, px, py in dots:
        w = tw(label, font) + 8
        h = 15
        cands = []
        for dx, dy in ((18, -7), (18, -33), (18, 18), (-18 - w, -7),
                       (-18 - w, -33), (-18 - w, 18), (-w / 2, -33),
                       (-w / 2, 18), (20, -20), (-20 - w, -20)):
            cands.append((px + dx, py + dy, px + dx + w, py + dy + h))
        chosen = None
        for b in cands:
            if b[0] < box[0] + 2 or b[2] > box[2] - 2:
                continue
            if b[1] < box[1] + 2 or b[3] > box[3] - 2:
                continue
            if any(rect_point_dist(b, qx, qy) < 17 for _, qx, qy in dots):
                continue
            if any(not (b[2] + 2 < p[0] or b[0] > p[2] + 2 or
                        b[3] + 2 < p[1] or b[1] > p[3] + 2)
                   for p in placed):
                continue
            chosen = b
            break
        assert chosen is not None, f"no label spot for {label}"
        placed.append(chosen)
        d.rectangle(chosen, fill=(255, 255, 255), outline=(120, 120, 120))
        text(d, (chosen[0] + 4, chosen[1] + 3), label, font, INK)
    return placed


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=SEA, outline=LINE)
    # header band: solid, above the polygons
    d.rectangle((x0, y0, x1, y0 + 26), fill=NAVY)
    text(d, (x0 + 8, y0 + 6), "WORLD MAP \u2014 12 STORIES PINNED",
         F(True, 12), (255, 255, 255))
    mbox = (x0, y0 + 26, x1, y1)
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 85, mbox)
        d.line([(gx, mbox[1]), (gx, mbox[3])], fill=(205, 220, 232))
    for lat in range(-60, 86, 30):
        _, gy = project(-180, lat, mbox)
        d.line([(mbox[0], gy), (mbox[2], gy)], fill=(205, 220, 232))
    for poly in CONTINENTS:
        pts = [project(lon, lat, mbox) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LN)
    for lon, lat in ISLANDS:
        ix, iy = project(lon, lat, mbox)
        d.ellipse((ix - 3, iy - 2, ix + 3, iy + 2), fill=LAND,
                  outline=LAND_LN)
    dots = []
    for label, lon, lat in PINS:
        px, py = project(lon, lat, mbox)
        dots.append((label, px, py))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dist = math.hypot(dots[i][1] - dots[j][1],
                              dots[i][2] - dots[j][2])
            # Moscow-Kyiv sit 17.3px apart at real coordinates; dots (r=8)
            # stay 1.3px clear, so the floor is 17, not 18.
            assert dist >= 17, f"pins too close: {dots[i][0]} vs {dots[j][0]} {dist:.1f}"
    for label, px, py in dots:
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=RED,
                  outline=(255, 255, 255), width=2)
    label_boxes = place_labels(d, dots, mbox, F(True, 9))
    return label_boxes


# ---------------------------------------------------------------- heroes
def draw_scene(d, kind, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "balloon":
        for i in range(h):
            t = i / max(h - 1, 1)
            c = (int(70 + 60 * t), int(90 + 70 * t), int(120 + 80 * t))
            d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)
        cx, cy = x0 + w // 2, y0 + 52
        d.ellipse((cx - 46, cy - 36, cx + 46, cy + 36), fill=(200, 60, 45),
                  outline=(140, 30, 25), width=2)
        d.ellipse((cx - 46, cy - 36, cx + 46, cy + 36), outline=(255, 255, 255))
        for dx in (-24, 0, 24):
            d.line([(cx + dx, cy - 34), (cx + dx, cy + 34)],
                   fill=(140, 30, 25))
        d.polygon([(cx - 12, cy + 36), (cx + 12, cy + 36),
                   (cx + 7, cy + 48), (cx - 7, cy + 48)],
                  fill=(90, 60, 30))
        for i in range(9):
            rx = x0 + 8 + i * 14
            d.line([(rx, y0 + 14), (rx - 8, y0 + 44)], fill=(220, 230, 240))
        for i, bh in enumerate((26, 40, 32, 48, 36)):
            bx = x0 + 4 + i * 25
            d.rectangle((bx, y1 - bh, bx + 20, y1), fill=(25, 35, 55))
    elif kind == "tanker":
        for i in range(h):
            t = i / max(h - 1, 1)
            c = (int(20 + 30 * t), int(70 + 60 * t), int(90 + 70 * t))
            d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)
        d.polygon([(x0 + 8, y0 + 88), (x1 - 8, y0 + 88),
                   (x1 - 22, y0 + 112), (x0 + 22, y0 + 112)],
                  fill=(40, 40, 45))
        d.rectangle((x0 + 82, y0 + 62, x0 + 108, y0 + 88), fill=(200, 200, 200))
        d.rectangle((x0 + 86, y0 + 54, x0 + 104, y0 + 62), fill=(150, 40, 30))
        for bx in (x0 + 16, x0 + 36, x0 + 56):
            d.rectangle((bx, y0 + 72, bx + 16, y0 + 88), fill=(180, 120, 40))
        fx, fy = x0 + 30, y0 + 62
        d.polygon([(fx - 12, fy + 12), (fx, fy - 16), (fx + 12, fy + 12)],
                  fill=(240, 140, 30))
        d.polygon([(fx - 6, fy + 12), (fx, fy - 4), (fx + 6, fy + 12)],
                  fill=(250, 210, 60))
        mx, my = x0 + 108, y0 + 116
        for ang in range(0, 360, 45):
            ex = mx + int(13 * math.cos(math.radians(ang)))
            ey = my + int(13 * math.sin(math.radians(ang)))
            d.line([(mx, my), (ex, ey)], fill=(20, 20, 20), width=2)
        d.ellipse((mx - 7, my - 7, mx + 7, my + 7), fill=(20, 20, 20))
        for i in range(4):
            d.arc((x0 + 6 + i * 30, y0 + 118, x0 + 30 + i * 30, y0 + 132),
                  180, 360, fill=(180, 210, 230))
    else:  # chart
        d.rectangle(box, fill=(245, 248, 245))
        for gy in range(y0 + 20, y1 - 8, 22):
            d.line([(x0 + 8, gy), (x1 - 8, gy)], fill=(215, 222, 215))
        pts = [(x0 + 12, y1 - 28), (x0 + 36, y1 - 48), (x0 + 58, y1 - 40),
               (x0 + 80, y1 - 66), (x0 + 102, y1 - 58), (x0 + 122, y1 - 92)]
        for i, (px, py) in enumerate(pts):
            d.rectangle((px - 7, py, px + 7, y1 - 12), fill=(52, 140, 70))
        d.line(pts, fill=(18, 110, 45), width=3, joint="curve")
        d.polygon([(pts[-1][0] - 2, pts[-1][1] + 8), (pts[-1][0] + 8, pts[-1][1]),
                   (pts[-1][0] + 2, pts[-1][1] - 6)], fill=(18, 110, 45))


def draw_hero(d, hero, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=CARD_BG, outline=LINE)
    ax0, ay0, ax1, ay1 = x0, y0, x0 + 132, y1
    draw_scene(d, hero["scene"], (ax0, ay0, ax1, ay1))
    # opaque label chip, fully inside art, >=2px from edges
    lf = F(True, 13)
    lw = tw(hero["label"], lf) + 12
    chip = (ax0 + 4, ay0 + 4, ax0 + 4 + lw, ay0 + 4 + 22)
    assert chip[0] >= ax0 + 2 and chip[1] >= ay0 + 2
    assert chip[2] <= ax1 - 2 and chip[3] <= ay1 - 2
    d.rectangle(chip, fill=(255, 255, 255), outline=NAVY)
    text(d, (chip[0] + 6, chip[1] + 4), hero["label"], lf, NAVY)
    tx0, tx1 = ax1 + 8, x1 - 8
    y = y0 + 6
    text(d, (tx0, y), hero["kick"], F(True, 9), RED)
    y += 12
    for ln in wrap(hero["head"], F(True, 15), tx1 - tx0, 2, "hero head"):
        text(d, (tx0, y), ln, F(True, 15), INK)
        y += 18
    y += 1
    for ln in wrap(hero["deck"], F(False, 11), tx1 - tx0, 2, "hero deck"):
        text(d, (tx0, y), ln, F(False, 11), INK)
        y += 14
    y += 2
    why_lines = wrap(hero["why"], F(True, 10), tx1 - tx0, 2, "hero why")
    for ln in why_lines:
        text(d, (tx0, y), ln, F(True, 10), NAVY2)
        y += 13
    why_bottom = y - 13 + 10
    stat_top = y1 - 24
    assert stat_top - why_bottom >= 6, (
        f"WHY too close to stat bar: {stat_top - why_bottom}px")
    assert hero["why"].endswith("."), "WHY must end with '.'"
    d.rectangle((tx0, stat_top, tx1, stat_top + 18), fill=NAVY)
    fit(hero["stat"], F(True, 11), tx1 - tx0 - 12, "hero stat")
    text(d, (tx0 + 6, stat_top + 3), hero["stat"], F(True, 11),
         (255, 255, 255))


def draw_card(d, card, box):
    city, tag, head, deck = card
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=CARD_BG, outline=LINE)
    tx0, tx1 = x0 + 8, x1 - 8
    y = y0 + 6
    kick = f"{city} \u00b7 {tag}"
    text(d, (tx0, y), city, F(True, 9), NAVY)
    tw_city = tw(city + " \u00b7 ", F(True, 9))
    text(d, (tx0 + tw_city, y), tag, F(True, 9), tag_color(tag))
    y += 12
    for ln in wrap(head, F(True, 12), tx1 - tx0, 2, "card head"):
        text(d, (tx0, y), ln, F(True, 12), INK)
        y += 14
    y += 1
    for ln in wrap(deck, F(False, 10), tx1 - tx0, 2, "card deck"):
        text(d, (tx0, y), ln, F(False, 10), (40, 40, 40))
        y += 12
    assert y <= y1 - 3, f"card overflow: {head}"


def draw_also(d, x0, y0, w, items, font):
    row_h = (916 - y0) / len(items)
    for i, item in enumerate(items):
        tag = item.split("]")[0] + "]"
        rest = item[len(tag):].strip()
        y = y0 + i * row_h
        text(d, (x0, y + 3), tag, F(True, 10), tag_color(tag))
        tx = x0 + tw(tag + " ", F(True, 10))
        fit(rest, font, x0 + w - tx, "ALSO item")
        text(d, (tx, y + 3), rest, font, INK)


# ---------------------------------------------------------------- render
def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle((0, 0, W, 56), fill=NAVY)
    text(d, (16, 6), "THE WORLD IN ONE PAGE", F(True, 30), (255, 255, 255))
    fit("THURSDAY 26 NOVEMBER 2026 \u00b7 THANKSGIVING DAY", F(False, 13), 600,
        "masthead sub")
    text(d, (16, 40), "THURSDAY 26 NOVEMBER 2026 \u00b7 THANKSGIVING DAY",
         F(False, 13), (190, 205, 225))
    d.rectangle((W - 148, 10, W - 16, 46), fill=RED)
    fit("50 STORIES", F(True, 18), 124, "masthead count")
    text(d, (W - 140, 19), "50 STORIES", F(True, 18), (255, 255, 255))

    # DATE CHECK — 2 lines
    d.rectangle((0, 56, W, 100), fill=CREAM)
    for i, ln in enumerate(DATECHECK):
        fit(ln, F(False, 12), W - 32, f"datecheck {i+1}")
        text(d, (16, 61 + i * 19), ln, F(False, 12), INK)

    # left column: map (tall, top) + 2x5 cards (below)
    label_boxes = draw_map(d, (8, 104, 560, 498))
    cw, ch = 272, 80
    for r in range(5):
        for c in range(2):
            idx = r * 2 + c
            bx0 = 8 + c * (cw + 8)
            by0 = 506 + r * (ch + 2)
            draw_card(d, CARDS[idx], (bx0, by0, bx0 + cw, by0 + ch))

    # right column: 3 hero bands (top) + ALSO 2 cols (below)
    hy = 104
    for hero in HEROES:
        draw_hero(d, hero, (568, hy, 1016, hy + 140))
        hy += 145
    text(d, (568, 540), "ALSO \u2014 37 MORE STORIES", F(True, 12), NAVY)
    DIVIDERS.append((568, 560, 1016, 561))
    d.line([(568, 560), (1016, 560)], fill=LINE)
    also_font = F(False, 10)
    left_items, right_items = ALSO[:19], ALSO[19:]
    draw_also(d, 568, 562, 219, left_items, also_font)
    draw_also(d, 797, 562, 219, right_items, also_font)

    # vertical divider between columns (gap >=2px from all text)
    DIVIDERS.append((563, 104, 564, 916))
    d.line([(563, 104), (563, 916)], fill=LINE)

    # timeline strip — 2 rows of 2
    d.rectangle((0, 920, W, 964), fill=NAVY)
    row1 = TIMELINE[0] + "   \u00b7   " + TIMELINE[1]
    row2 = TIMELINE[2] + "   \u00b7   " + TIMELINE[3]
    fit(row1, F(False, 11), W - 32, "timeline row1")
    fit(row2, F(False, 11), W - 32, "timeline row2")
    text(d, (16, 926), row1, F(False, 11), (255, 255, 255))
    text(d, (16, 945), row2, F(False, 11), (255, 255, 255))

    # footer: legend + sources
    leg = "[C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT"
    fit(leg, F(True, 12), 700, "footer legend")
    text(d, (16, 972), leg, F(True, 12), INK)
    tail = "50 STORIES \u00b7 THU 26 NOV 2026"
    fit(tail, F(True, 12), 400, "footer tail")
    text(d, (W - 16 - tw(tail, F(True, 12)), 972), tail, F(True, 12), INK)
    src = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 ONS \u00b7 "
           "UKMTO \u00b7 FCC \u00b7 KCNA \u00b7 Civitas Times \u00b7 10things.news")
    fit(src, F(False, 10), W - 32, "footer sources")
    text(d, (16, 994), src, F(False, 10), GREY)

    # divider gaps: every divider >=2px from every text box
    for dv in DIVIDERS:
        for tb in TEXT_BOXES:
            gx = max(tb[0] - dv[2], dv[0] - tb[2], 0)
            gy = max(tb[1] - dv[3], dv[1] - tb[3], 0)
            gap = math.hypot(gx, gy)
            assert gap >= 2, (
                f"divider {dv} too close to text {tb} (gap {gap:.1f})")

    # pixel scan: zero red pixels inside map label boxes
    pxmap = img.load()
    for b in label_boxes:
        for xx in range(int(b[0]), int(b[2])):
            for yy in range(int(b[1]), int(b[3])):
                r, g, bl = pxmap[xx, yy][:3]
                assert not (r > 170 and g < 90 and bl < 90), (
                    f"red pixel inside label box {b} at {(xx, yy)}")

    check_content()
    img.save(OUT)
    data = open(OUT, "rb").read()
    print("WROTE", OUT)
    print("SIZE", len(data))
    print("SHA256", hashlib.sha256(data).hexdigest())
    print("STORIES", len(HEROES) + len(CARDS) + len(ALSO),
          f"= {len(HEROES)} heroes + {len(CARDS)} cards + {len(ALSO)} ALSO")
    print("ALL ASSERTS PASSED")


if __name__ == "__main__":
    main()
