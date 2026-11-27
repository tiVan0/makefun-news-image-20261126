#!/usr/bin/env python3
"""Draw 'The World in One Day' -- news-image-20261126, candidate v2.

Broadsheet, 1024x1024. Top half rebuilt around the three consensus stories
(Macy's parade grounding, India 26/11 + Constitution Day, Gukesh Game 3)
plus a BY THE NUMBERS band; bottom half keeps the 55-story complete-sentence
structure, DATE CHECK, map and UTC strip.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 10                      # outer margin
CW = W - 2 * M              # content width = 1004

INK = (28, 28, 28)
PAPER = (248, 244, 233)
RED = (176, 32, 32)
DARKRED = (140, 20, 20)
BLACK = (16, 16, 16)
GREY = (90, 88, 82)
RULE = (60, 58, 52)
NUMBG = (233, 227, 210)     # by-the-numbers band
NUMBD = (190, 180, 158)
SEA = (148, 182, 210)       # map sea, raised contrast
LAND = (216, 188, 138)      # map land, raised contrast
LANDLINE = (146, 116, 66)
PIN = (178, 30, 30)
CREAM = (250, 246, 236)

FONTDIR = "/usr/share/fonts/truetype/dejavu"


def font(size, bold=False, serif=False):
    name = "DejaVuSerif" if serif else "DejaVuSans"
    if bold:
        name += "-Bold"
    return ImageFont.truetype(os.path.join(FONTDIR, name + ".ttf"), size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, width):
    """Greedy wrap; splits over-long words so nothing ever overflows."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            while text_w(draw, word, f) > width and len(word) > 1:
                cut = len(word)
                while cut > 1 and text_w(draw, word[:cut], f) > width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, fill=INK, leading=None):
    if leading is None:
        leading = f.size + 2
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, wdt=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=wdt)


def badge(draw, cx, cy, r, num, fill=RED):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
                 outline=(255, 255, 255), width=1)
    f = font(11 if r >= 10 else 8, bold=True)
    tw = text_w(draw, str(num), f)
    th = f.size
    draw.text((cx - tw / 2, cy - th / 2 - 1), str(num), font=f,
              fill=(255, 255, 255))


# ---------------------------------------------------------------- data ----
# BY THE NUMBERS -- figures already inside the v1 stories, no new research.
NUMBERS = [
    ("60 MPH", "NOR'EASTER GUSTS\nGROUND THE PARADE"),
    ("€45BN", "EU UKRAINE LOAN\nSTALLED IN BRUSSELS"),
    ("3.25%", "BANK OF KOREA\nKEY RATE"),
    ("18 YRS", "SINCE THE 26/11\nMUMBAI ATTACKS"),
    ("+12.2%", "AUSTRALIA CAPEX\nRISE, Q3"),
    ("250", "FALLEN SOLDIERS\nRETURNED TO UKRAINE"),
]

# 3 big features. Body: complete sentences, written for this candidate.
FEATURES = [
    dict(
        num=1, head="MACY'S 100TH PARADE GROUNDED",
        body=("Nor'easter winds of 60 mph grounded the Macy's Thanksgiving "
              "Day Parade in New York on its 100th anniversary -- the first "
              "weather delay in a century -- as 350 flights were cancelled."),
        tag="CONFIRMED", src="Barron's / FastCompany", scene="macys"),
    dict(
        num=2, head="INDIA REMEMBERS 26/11",
        body=("India marked Constitution Day and 18 years since the 26/11 "
              "Mumbai attacks, with CM Fadnavis paying tribute to the "
              "martyrs at the Gateway of India."),
        tag="OFFICIAL", src="ANI / IANS", scene="india"),
    dict(
        num=3, head="GUKESH-SINDAROV DRAW",
        body=("Game 3 of the World Chess Championship in Geneva ended in a "
              "draw after 60 moves of tense Berlin defence, leaving the "
              "match level at 1.5-1.5 before the first rest day."),
        tag="CONFIRMED", src="Chess.com", scene="chess"),
]

# 12 illustrated secondaries: (num, headline, body, tag, source, icon)
SECONDARIES = [
    (4, "EU SUMMIT STALLS",
     "EU leaders ended the Brussels summit with no deal on the budget or Ukraine loan.",
     "CONFIRMED", "Reuters", "eu"),
    (5, "BANGKOK REFINERY BLAST",
     "An explosion and fire at the Bangchak refinery hurt nine, three critically.",
     "CONFIRMED", "AP / CNN", "refinery"),
    (6, "KYIV HIT BY MISSILES",
     "Overnight ballistic missiles wounded seven; 113 drones came, 87 were downed.",
     "CONFIRMED", "Reuters", "kyiv"),
    (7, "KOREA HIKES TO 3.25%",
     "Bank of Korea raised its key rate 25bp to 3.25%, its third hike of 2026.",
     "OFFICIAL", "Reuters", "bank"),
    (8, "GAZA: HAMAS OFFICIAL KILLED",
     "Israel killed Hamas official Khaled Abu Nada; nine died overnight.",
     "CONFIRMED", "Reuters", "gaza"),
    (9, "JAZAN STRIKE KILLS ONE",
     "A projectile hit a Jazan refinery, killing a Nepali worker.",
     "CONFIRMED", "CNN", "jazan"),
    (10, "KIM SHOWS NUCLEAR HAND",
     "KCNA says Kim toured nuclear plants and ordered wider tactical deployment.",
     "REPORTED", "KCNA", "atom"),
    (11, "PARIS STUDENTS MARCH",
     "About 2,000 students marched from Bastille to Pantheon for education funding.",
     "CONFIRMED", "Franceinfo", "eiffel"),
    (12, "PAKISTAN'S MAN IN ORBIT",
     "Zeeshan Ali spent his first full day aboard Tiangong station.",
     "CONFIRMED", "AP", "station"),
    (13, "DHAKA GARMENT UNREST",
     "Police fired tear gas as garment workers blocked highways; 360 factories shut.",
     "CONFIRMED", "Reuters", "factory"),
    (14, "CHAMPIONS LEAGUE NIGHT",
     "Lille stunned Bayern 2-1; Liverpool won 3-0 at Brugge.",
     "CONFIRMED", "myKhel", "ball"),
    (15, "AUSTRALIA'S AI BUILD-OUT",
     "Private capex jumped 12.2% in Q3, the biggest rise since 2011.",
     "OFFICIAL", "ABS", "chart"),
]

# ALSO list, 40 items: (num, headline, body, tag) -- complete sentences.
ALSO = [
    (16, "KHARKIV: TWO KILLED",
     "Russian drones hit flats in Kharkiv, killing two and cutting power in seven regions.",
     "CONFIRMED"),
    (17, "250 FALLEN RETURNED",
     "Ukraine received the bodies of 250 fallen soldiers from Russia; 22 went the other way.",
     "OFFICIAL"),
    (18, "ZELENSKY WARNS OF STRIKE",
     "President Zelensky said Russia is preparing a new mass strike in the coming days.",
     "OFFICIAL"),
    (19, "UKRAINE HITS BACK DEEP",
     "Ukrainian drones struck the Nevinnomyssk power plant and Subkhankulovo pumping station.",
     "REPORTED"),
    (20, "MARINOVKA AIRFIELD STRUCK",
     "Ukraine said its drones hit Marinovka air base and a refinery in Krasnodar.",
     "CLAIM"),
    (21, "F-16 HELP APPROVED",
     "The US approved a $621.9m F-16 maintenance package for Ukraine, funded by Europe.",
     "OFFICIAL"),
    (22, "VIRGIN STAFF WALK OUT",
     "Virgin Australia ground staff struck at four airports in a pay dispute.",
     "CONFIRMED"),
    (23, "CAIRO TOLL RISES",
     "The driver in the Cairo tanker fire was detained; the toll is now 31 dead, 26 hurt.",
     "CONFIRMED"),
    (24, "OLI SLAMS NEPAL VISIT",
     "Former PM Oli called PM Shah's India visit unproductive and border-blind.",
     "REPORTED"),
    (25, 'HASINA TALK "ONLY TALK"',
     "Awami League leaders said Sheikh Hasina's return plans remain talk only, for now.",
     "REPORTED"),
    (26, "BRONZES COME HOME",
     "India handed three repatriated bronze idols back to Tamil Nadu police.",
     "OFFICIAL"),
    (27, "INDIA'S WOMEN WIN",
     "India's women's hockey team beat Japan on 26 November.",
     "REPORTED"),
    (28, "SENSEX RALLIES",
     "Indian shares rose on Thursday, with the Sensex and Nifty up as US markets shut.",
     "REPORTED"),
    (29, "KOREA'S SEVEN SEEDS",
     "President Lee ordered faster work on seven seed growth projects.",
     "OFFICIAL"),
    (30, "KORAIL WORK-TO-RULE",
     "Korail rail workers staged a work-to-rule protest over pay and conditions.",
     "REPORTED"),
    (31, "K-CULTURE PLEDGE",
     "Culture minister nominee Kang Yu-jung vowed support for K-culture exports.",
     "OFFICIAL"),
    (32, "BRENT NEARS $95",
     "Brent rose to $94.71 a barrel on supply fears after the Saudi strikes.",
     "CONFIRMED"),
    (33, "GULF MARKETS MUTED",
     "Gulf markets were flat as Saudi energy strikes raised maritime dangers.",
     "CONFIRMED"),
    (34, "OPEC+ TO MEET SUNDAY",
     "OPEC+ ministers gather on 29 November to set 2027 output policy.",
     "OFFICIAL"),
    (35, "RAS TANURA LOADINGS HALTED",
     "A shipping source told CNN oil loadings at Ras Tanura were halted after the strike.",
     "REPORTED"),
    (36, "RISING STARS SEMI",
     "India A faced Sri Lanka A in the semi-final; Sooryavanshi fell for 40.",
     "CONFIRMED"),
    (37, "BULGARIA JOINS LOAN",
     "Bulgaria will join the 20bn euro non-military part of the Ukraine loan.",
     "OFFICIAL"),
    (38, "MERZ'S VETO WARNING",
     "Chancellor Merz said all 27 states must back the Ukraine loan, hinting a veto.",
     "OFFICIAL"),
    (39, "MACRON DEFENDS FARM CASH",
     "President Macron said not one euro of CAP farm cash must be withheld from France.",
     "OFFICIAL"),
    (40, "COSTA'S DECEMBER DEADLINE",
     "European Council chief Costa urged leaders to settle the budget by year's end.",
     "OFFICIAL"),
    (41, "RBA: MOSTLY IMPORTED",
     "Australia's central bank governor said about 70% of the capex surge was imported gear.",
     "OFFICIAL"),
    (42, "ASX UP 0.82%",
     "Australian shares rose 0.82% to 8,763.8, led by miners BHP, Rio Tinto and South32.",
     "REPORTED"),
    (43, "BANGCHAK: SUPPLY SAFE",
     "Thailand's energy minister said fuel supply was unaffected despite the shutdown.",
     "OFFICIAL"),
    (44, "JAISHANKAR: ZERO TOLERANCE",
     "Foreign minister Jaishankar marked 26/11 with a zero-tolerance pledge on terrorism.",
     "OFFICIAL"),
    (45, "BAPTISTE: END BLOCKADES",
     "Higher education minister Baptiste urged an end to campus blockades hurting first-years.",
     "OFFICIAL"),
    (46, "27,619 FLIGHTS, 350 AXED",
     "The FAA scheduled 27,619 US flights for Thanksgiving; 350 were cancelled.",
     "OFFICIAL"),
    (47, "WALL ST SHUT",
     "The NYSE and Nasdaq closed for Thanksgiving, as did most banks and post offices.",
     "OFFICIAL"),
    (48, "MODI HONOURS AMBEDKAR",
     "PM Modi paid tribute to Dr. B. R. Ambedkar as India marked Constitution Day.",
     "REPORTED"),
    (49, "CONGRESS MARCHES",
     "Congress held a nationwide Samvidhan Raksha March on Constitution Day.",
     "REPORTED"),
    (50, "INDIA AT UN ON AI ARMS",
     "India spoke at the UN about AI in warfare.",
     "REPORTED"),
    (51, "RUSSIA: 343 DRONES DOWN",
     "Moscow claimed 343 Ukrainian drones were intercepted across several regions.",
     "CLAIM"),
    (52, "PRISONER SWAP ADVANCES",
     "Moscow said the list for the next large prisoner exchange is being finalised.",
     "REPORTED"),
    (53, "RUSSIA'S DAILY LOSSES",
     "Ukraine's General Staff put Russian losses at 2,091 personnel in the past day.",
     "CLAIM"),
    (54, "LACH HUYEN BREAKS GROUND",
     "PSA Vietnam and Lach Huyen began building a new container terminal at Hai Phong.",
     "CONFIRMED"),
    (55, "KOREA-GULF TIES",
     "Korea's cooperation with Gulf states continued in talks on 26 November.",
     "REPORTED"),
]

DATE_CHECK = ("Macy's delay (25) \u2022 Cairo tanker fire (25) "
    "\u2022 Dhaka wage award (25) \u2022 Shenzhou-24 (25) "
    "\u2022 Swiss expelled (25) \u2022 Section 301 tariffs "
    "(25) \u2022 Ras Tanura (25) \u2022 SA Test (25) "
    "\u2022 Sooryavanshi 204 (24) \u2022 Kamarajar Port (25) "
    "\u2022 Nepal aid (23) \u2022 Hasina return plan (24) "
    "\u2022 Vance on Huang (25) \u2022 Blysk laser (25)")

UTC_STRIP = ("01:43 SEOUL hikes to 3.25%  |  07:45 BANGKOK blast, 9 hurt  |  "
    "08:00 KYIV: 87 of 113 drones downed  |  12:57 BRUSSELS summit opens  |  "
    "14:00 PARIS students march  |  20:53 JAZAN strike reported")

FOOTER = ("Every story happened or was first reported on Thursday 26 November "
    "2026. \u2022 Drawn illustrations, not photographs. \u2022 HOW SURE: "
    "CONFIRMED = verified by source; OFFICIAL = from an authority; "
    "REPORTED = as reported; CLAIM = one side's claim.")

# ------------------------------------------------------------- map data ---
# Simplified continent outlines, (lon, lat). Drawn from general knowledge.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-110, 73), (-95, 80),
     (-85, 76), (-75, 72), (-65, 62), (-55, 52), (-60, 47), (-65, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-90, 21), (-94, 17), (-97, 16), (-92, 14), (-87, 13), (-83, 9),
     (-79, 8), (-85, 11), (-90, 14), (-95, 16), (-97, 20), (-105, 22),
     (-110, 24), (-114, 29), (-120, 34), (-124, 40), (-124, 48), (-130, 55),
     (-140, 60), (-150, 61), (-158, 58), (-165, 60), (-168, 66)],
    [(-45, 60), (-32, 68), (-22, 70), (-30, 76), (-45, 78), (-58, 76),
     (-55, 70), (-52, 64), (-45, 60)],
    [(-77, 8), (-80, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -50), (-66, -55),
     (-68, -52), (-65, -45), (-62, -38), (-57, -34), (-52, -32), (-48, -28),
     (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
     (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (1, 51), (4, 53), (7, 54),
     (8, 57), (10, 58), (12, 55), (18, 56), (21, 55), (23, 58), (25, 60),
     (28, 62), (30, 65), (28, 70), (22, 70), (18, 69), (14, 67), (10, 64),
     (6, 62), (5, 60), (5, 58), (0, 53), (-3, 54), (-6, 52), (-10, 54),
     (-10, 50), (-10, 43), (-10, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-2, 51),
     (-5, 50)],
    [(-17, 15), (-16, 20), (-13, 27), (-10, 31), (-5, 35), (0, 36), (5, 37),
     (10, 37), (15, 32), (20, 32), (25, 31), (30, 31), (32, 31), (35, 28),
     (37, 22), (39, 18), (43, 12), (48, 11), (51, 12), (51, 10), (48, 5),
     (45, 0), (42, -5), (40, -10), (38, -15), (35, -20), (33, -26), (30, -30),
     (26, -33), (20, -35), (17, -32), (15, -27), (13, -22), (12, -18),
     (12, -14), (13, -10), (12, -6), (9, -1), (9, 4), (4, 6), (-4, 5),
     (-8, 4), (-12, 8), (-15, 11), (-17, 15)],
    [(28, 36), (30, 36), (33, 36), (36, 36), (39, 37), (42, 38), (44, 39),
     (47, 38), (48, 35), (50, 30), (52, 27), (55, 26), (57, 26), (60, 25),
     (63, 25), (66, 25), (69, 23), (72, 20), (74, 16), (76, 10), (77, 8),
     (80, 10), (80, 15), (84, 19), (87, 21), (89, 22), (91, 22), (93, 18),
     (94, 17), (97, 16), (99, 12), (100, 8), (101, 6), (103, 2), (104, 2),
     (105, 9), (107, 11), (109, 13), (109, 17), (108, 19), (106, 20),
     (108, 21), (110, 20), (113, 22), (116, 23), (118, 25), (120, 28),
     (121, 32), (122, 34), (124, 38), (126, 40), (128, 38), (130, 42),
     (132, 43), (135, 44), (137, 46), (139, 47), (141, 50), (141, 53),
     (142, 56), (141, 59), (142, 59), (140, 56), (138, 52), (136, 48),
     (134, 44), (131, 42), (128, 38), (126, 37), (122, 37), (120, 35),
     (118, 32), (116, 30), (112, 28), (110, 24), (108, 21), (106, 19),
     (104, 16), (102, 13), (100, 10), (98, 12), (96, 15), (94, 17),
     (92, 20), (90, 22), (88, 22), (86, 20), (84, 19), (82, 16), (80, 13),
     (78, 9), (76, 10), (74, 15), (72, 20), (70, 23), (67, 25), (64, 25),
     (61, 25), (58, 26), (55, 27), (52, 28), (50, 29), (48, 30), (46, 29),
     (44, 29), (42, 31), (40, 32), (38, 34), (36, 36), (33, 36), (30, 36),
     (28, 36)],
    [(113, -22), (114, -28), (115, -33), (117, -35), (120, -34), (124, -33),
     (128, -32), (132, -32), (135, -35), (137, -35), (139, -37), (141, -38),
     (145, -38), (147, -39), (150, -37), (152, -34), (153, -30), (153, -27),
     (151, -24), (149, -20), (146, -19), (143, -15), (142, -11), (140, -13),
     (137, -12), (135, -12), (132, -12), (129, -14), (126, -14), (124, -16),
     (122, -18), (119, -20), (116, -21), (113, -22)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (142, 43), (143, 44), (145, 44), (144, 42), (141, 39),
     (139, 36), (137, 34), (134, 33), (131, 32), (130, 31)],
    [(167, -45), (170, -42), (173, -40), (176, -38), (178, -38), (176, -40),
     (174, -42), (171, -43), (168, -46), (167, -45)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (43, -22), (43, -18), (44, -16)],
    [(120, 18), (122, 16), (122, 12), (121, 8), (122, 6), (124, 9),
     (126, 12), (124, 16), (122, 18)],
    [(95, 4), (98, 2), (101, -1), (104, -3), (106, -6), (103, -6),
     (100, -3), (97, 1), (95, 4)],
    [(109, -1), (113, -2), (117, -3), (119, -2), (116, 1), (112, 1),
     (109, -1)],
    [(105, -6), (108, -7), (112, -7), (114, -8), (111, -9), (107, -8),
     (105, -6)],
    [(131, -1), (135, -2), (139, -4), (141, -6), (141, -8), (137, -8),
     (133, -6), (131, -3), (131, -1)],
]

# Pin positions: (story number, lon, lat, nudge_x, nudge_y). Europe + Korea
# clusters get 2-D nudges so the numbered pins stay readable.
PINS = [
    (1, -74.0, 40.7, 0, 0), (2, 77.2, 28.6, 0, 0), (3, 6.1, 46.2, 16, -4),
    (4, 4.4, 50.8, 2, 12), (5, 100.5, 13.7, 0, 0), (6, 30.5, 50.4, 0, 0),
    (7, 127.0, 37.5, 10, 0), (8, 34.5, 31.5, 0, 0), (9, 42.5, 17.0, 0, 0),
    (10, 125.7, 39.0, -10, 0), (11, 2.35, 48.85, -16, 8),
    (12, 73.1, 33.7, 0, 0), (13, 90.4, 23.8, 0, 0), (14, -0.1, 51.5, 0, -8),
    (15, 151.2, -33.9, 0, 0),
]


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    y = y0 + (85.0 - lat) / 145.0 * (y1 - y0)
    return x, y


# ------------------------------------------------------- scene drawing ----
def scene_macys(d, x, y, w, h):
    """Balloons over a rain-swept New York skyline, dusk."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 68, 92))
    d.rectangle([x, y, x + w, y + h * 0.45], fill=(74, 92, 122))
    # clouds
    for cx, cy, cw in [(x + 20, y + 8, 70), (x + 150, y + 4, 90),
                       (x + 260, y + 10, 60)]:
        d.ellipse([cx, cy, cx + cw, cy + 12], fill=(96, 112, 140))
    # balloons: big red and blue blobs with strings
    for bx, by, br, col in [(x + 70, y + 8, 17, (198, 52, 48)),
                            (x + 165, y + 2, 20, (52, 110, 178))]:
        d.ellipse([bx - br, by, bx + br, by + br * 1.25], fill=col,
                  outline=(30, 30, 30))
        d.line([(bx, by + br * 1.25), (bx + 4, y + h - 18)],
               fill=(220, 220, 220), width=1)
    # skyline
    base = y + h
    towers = [(0, 34, 26, 22), (30, 46, 22, 30), (56, 30, 30, 18),
              (90, 50, 24, 34), (118, 36, 26, 24), (148, 52, 22, 36),
              (174, 32, 28, 20), (206, 48, 24, 32), (234, 34, 26, 22),
              (264, 50, 22, 34), (290, 38, 26, 26), (318, 46, 11, 30)]
    for tx, th, tw, lit in towers:
        d.rectangle([x + tx, base - th, x + tx + tw, base], fill=(24, 28, 38))
        for wy in range(base - th + 5, base - 4, 9):
            for wx in range(x + tx + 4, x + tx + tw - 3, 8):
                if (wx * 7 + wy * 3) % 11 < 4:
                    d.rectangle([wx, wy, wx + 3, wy + 4],
                                fill=(232, 196, 90))
    # rain streaks
    for i in range(26):
        rx = x + (i * 37) % w
        ry = y + (i * 19) % (h - 22)
        d.line([(rx, ry), (rx - 4, ry + 9)], fill=(180, 200, 225), width=1)
    # 100 badge
    d.ellipse([x + w - 46, y + 6, x + w - 8, y + 44], fill=(232, 196, 90),
              outline=(30, 30, 30), width=2)
    f = font(15, bold=True)
    d.text((x + w - 40, y + 14), "100", font=f, fill=(30, 30, 30))
    f2 = font(7, bold=True)
    d.text((x + w - 43, y + 31), "YEARS", font=f2, fill=(30, 30, 30))


def scene_india(d, x, y, w, h):
    """India Gate at dusk with candles in the foreground."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 110, 52))
    d.rectangle([x, y, x + w, y + h * 0.5], fill=(226, 156, 78))
    # India Gate: plinth + arch, dark silhouette
    gx, gw = x + w // 2 - 52, 104
    base = y + h
    d.rectangle([gx - 8, base - 14, gx + gw + 8, base], fill=(74, 44, 30))
    d.rectangle([gx, base - 58, gx + gw, base - 14], fill=(74, 44, 30))
    d.rectangle([gx + 12, base - 74, gx + gw - 12, base - 58],
                fill=(74, 44, 30))
    d.rectangle([gx + 38, base - 88, gx + gw - 38, base - 74],
                fill=(74, 44, 30))
    # arch opening (sky through the gate)
    d.rectangle([gx + 40, base - 56, gx + gw - 40, base - 14],
                fill=(226, 156, 78))
    d.pieslice([gx + 40, base - 74, gx + gw - 40, base - 38],
               180, 360, fill=(226, 156, 78))
    # candles row
    for i in range(9):
        cx = x + 14 + i * 34
        d.rectangle([cx, base - 12, cx + 7, base - 2], fill=(240, 236, 220))
        d.ellipse([cx + 1, base - 20, cx + 6, base - 11],
                  fill=(250, 200, 60))
        d.ellipse([cx + 2, base - 17, cx + 5, base - 12],
                  fill=(250, 120, 30))
    # big "18 YEARS" at right
    f = font(20, bold=True)
    d.text((x + w - 108, y + 8), "18", font=f, fill=(255, 244, 214))
    f2 = font(11, bold=True)
    d.text((x + w - 108, y + 32), "YEARS", font=f2, fill=(255, 244, 214))


def scene_chess(d, x, y, w, h):
    """Chessboard strip with kings and the 1.5-1.5 score."""
    d.rectangle([x, y, x + w, y + h], fill=(34, 52, 40))
    sq = 8
    bx, by = x + 8, y + 4
    for r in range(8):
        for c in range(8):
            col = (232, 222, 198) if (r + c) % 2 == 0 else (52, 78, 60)
            d.rectangle([bx + c * sq, by + r * sq,
                         bx + (c + 1) * sq, by + (r + 1) * sq], fill=col)
    # white king (e-file) and black king (d-file), simple crowns
    for kx, ky, col, out in [(bx + 4 * sq + 4, by + 7 * sq + 4,
                              (248, 248, 248), (20, 20, 20)),
                             (bx + 3 * sq + 4, by + 0 * sq + 4,
                              (24, 24, 24), (220, 220, 220))]:
        d.ellipse([kx - 3, ky - 3, kx + 3, ky + 3], fill=col, outline=out)
        d.polygon([(kx - 3, ky - 2), (kx, ky - 6), (kx + 3, ky - 2)],
                  fill=col, outline=out)
    # score block at right
    f = font(24, bold=True)
    d.text((x + 92, y + 6), "1.5 - 1.5", font=f, fill=(244, 236, 214))
    f2 = font(11, bold=True)
    d.text((x + 92, y + 38), "GAME 3  \u2022  60 MOVES", font=f2,
           fill=(220, 205, 170))
    f3 = font(9)
    d.text((x + 92, y + 54), "GENEVA  \u2022  BERLIN DEFENCE", font=f3,
           fill=(190, 180, 155))


def draw_icon(d, kind, x, y, s):
    """Small 58x58 scene icons for the secondaries. All drawn, never pasted."""
    if kind == "eu":
        d.rectangle([x, y, x + s, y + s], fill=(32, 64, 142))
        import math
        cx, cy, r = x + s // 2, y + s // 2, s // 2 - 9
        for i in range(12):
            a = math.radians(i * 30 - 90)
            sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
            d.polygon([(sx, sy - 4), (sx + 1.4, sy - 1.2), (sx + 4, sy - 1),
                       (sx + 2, sy + 1), (sx + 2.6, sy + 3.4), (sx, sy + 2),
                       (sx - 2.6, sy + 3.4), (sx - 2, sy + 1),
                       (sx - 4, sy - 1), (sx - 1.4, sy - 1.2)],
                      fill=(250, 204, 0))
    elif kind == "refinery":
        d.rectangle([x, y, x + s, y + s], fill=(40, 40, 46))
        d.rectangle([x + 8, y + 22, x + 18, y + s - 6], fill=(120, 120, 128))
        d.rectangle([x + 24, y + 14, x + 34, y + s - 6], fill=(150, 150, 158))
        d.rectangle([x + 40, y + 28, x + 50, y + s - 6], fill=(100, 100, 108))
        d.polygon([(x + 28, y + 4), (x + 22, y + 16), (x + 34, y + 16)],
                  fill=(240, 140, 40))
        d.ellipse([x + 24, y + 8, x + 32, y + 16], fill=(250, 200, 60))
        d.ellipse([x + 38, y + 2, x + 52, y + 14], fill=(90, 90, 96))
    elif kind == "kyiv":
        d.rectangle([x, y, x + s, y + s], fill=(58, 66, 84))
        d.polygon([(x + 10, y + s - 6), (x + 10, y + 26), (x + 20, y + 18),
                   (x + 30, y + 26), (x + 30, y + s - 6)], fill=(30, 32, 40))
        d.polygon([(x + 34, y + s - 6), (x + 34, y + 34), (x + 48, y + 34),
                   (x + 48, y + s - 6)], fill=(44, 46, 56))
        d.polygon([(x + 24, y + 8), (x + 28, y + 18), (x + 20, y + 16)],
                  fill=(250, 200, 60))
        d.line([(x + 26, y + 8), (x + 40, y + 2)], fill=(240, 240, 240),
               width=2)
        d.ellipse([x + 38, y + 0, x + 46, y + 8], fill=(250, 200, 60))
    elif kind == "bank":
        d.rectangle([x, y, x + s, y + s], fill=(226, 222, 208))
        d.polygon([(x + 6, y + 16), (x + s // 2, y + 4), (x + s - 6, y + 16)],
                  fill=(96, 96, 100))
        for cx in (x + 12, x + 24, x + 36, x + 46):
            d.rectangle([cx, y + 18, cx + 5, y + s - 12], fill=(70, 70, 76))
        d.rectangle([x + 6, y + s - 12, x + s - 6, y + s - 6],
                    fill=(96, 96, 100))
        d.polygon([(x + 34, y + 30), (x + 44, y + 22), (x + 44, y + 27),
                   (x + 38, y + 27), (x + 38, y + 34), (x + 34, y + 34)],
                  fill=(34, 140, 70))
    elif kind == "gaza":
        d.rectangle([x, y, x + s, y + s], fill=(196, 178, 150))
        d.rectangle([x + 8, y + 24, x + 26, y + s - 6], fill=(120, 108, 92))
        d.rectangle([x + 32, y + 32, x + 50, y + s - 6], fill=(100, 90, 76))
        d.ellipse([x + 30, y + 6, x + 48, y + 22], fill=(120, 118, 116))
        d.ellipse([x + 38, y + 0, x + 52, y + 14], fill=(150, 148, 146))
        d.polygon([(x + 16, y + 14), (x + 20, y + 22), (x + 12, y + 22)],
                  fill=(240, 140, 40))
    elif kind == "jazan":
        d.rectangle([x, y, x + s, y + s], fill=(44, 44, 50))
        d.rectangle([x + 10, y + 18, x + 20, y + s - 6], fill=(140, 140, 148))
        d.rectangle([x + 26, y + 26, x + 36, y + s - 6], fill=(110, 110, 118))
        d.rectangle([x + 42, y + 12, x + 48, y + s - 6], fill=(160, 160, 168))
        d.ellipse([x + 14, y + 6, x + 24, y + 16], fill=(250, 180, 40))
        d.ellipse([x + 40, y + 2, x + 50, y + 12], fill=(90, 90, 96))
    elif kind == "atom":
        d.rectangle([x, y, x + s, y + s], fill=(24, 34, 56))
        cx, cy = x + s // 2, y + s // 2
        for ang in (0, 60, 120):
            import math
            pts = []
            for t in range(0, 360, 12):
                a = math.radians(t + ang)
                px = cx + 20 * math.cos(a)
                py = cy + 9 * math.sin(a)
                pts.append((px, py))
            d.line(pts + [pts[0]], fill=(140, 180, 230), width=1)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(250, 200, 60))
    elif kind == "eiffel":
        d.rectangle([x, y, x + s, y + s], fill=(188, 206, 226))
        cx = x + s // 2
        d.polygon([(cx, y + 4), (cx - 16, y + s - 4), (cx - 9, y + s - 4),
                   (cx - 4, y + 30), (cx + 4, y + 30), (cx + 9, y + s - 4),
                   (cx + 16, y + s - 4)], fill=(52, 52, 58))
        d.rectangle([cx - 10, y + 34, cx + 10, y + 38], fill=(52, 52, 58))
        d.rectangle([cx - 14, y + s - 10, cx + 14, y + s - 6],
                    fill=(52, 52, 58))
        for i in range(6):
            d.ellipse([x + 6 + i * 8, y + s - 16, x + 10 + i * 8, y + s - 12],
                      fill=(30, 30, 34))
    elif kind == "station":
        d.rectangle([x, y, x + s, y + s], fill=(16, 20, 34))
        d.rectangle([x + 6, y + 22, x + 16, y + 34], fill=(120, 140, 180))
        d.rectangle([x + 18, y + 26, x + 34, y + 32], fill=(190, 195, 205))
        d.rectangle([x + 36, y + 22, x + 46, y + 34], fill=(120, 140, 180))
        d.rectangle([x + 48, y + 26, x + 54, y + 32], fill=(90, 110, 150))
        d.ellipse([x + 24, y + 6, x + 30, y + 12], fill=(240, 240, 240))
        d.arc([x + 2, y + s - 26, x + s - 2, y + s + 6], 200, 340,
              fill=(110, 160, 210), width=3)
    elif kind == "factory":
        d.rectangle([x, y, x + s, y + s], fill=(210, 204, 188))
        d.rectangle([x + 6, y + 26, x + 34, y + s - 6], fill=(150, 140, 124))
        d.polygon([(x + 6, y + 26), (x + 14, y + 18), (x + 22, y + 26)],
                  fill=(120, 112, 98))
        d.polygon([(x + 22, y + 26), (x + 30, y + 18), (x + 38, y + 26)],
                  fill=(120, 112, 98))
        d.rectangle([x + 40, y + 12, x + 46, y + s - 6], fill=(110, 104, 92))
        d.ellipse([x + 38, y + 2, x + 52, y + 14], fill=(160, 158, 156))
        d.ellipse([x + 44, y + 8, x + 54, y + 20], fill=(140, 138, 136))
    elif kind == "ball":
        d.rectangle([x, y, x + s, y + s], fill=(52, 128, 70))
        cx, cy, r = x + s // 2, y + s // 2 + 2, 20
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(244, 244, 244),
                  outline=(30, 30, 30))
        d.polygon([(cx, cy - 8), (cx + 8, cy - 2), (cx + 5, cy + 7),
                   (cx - 5, cy + 7), (cx - 8, cy - 2)], fill=(30, 30, 30))
        d.line([(cx, cy - 8), (cx, cy - r)], fill=(30, 30, 30), width=2)
        d.line([(cx + 8, cy - 2), (cx + r, cy - 6)], fill=(30, 30, 30),
               width=2)
        d.line([(cx - 8, cy - 2), (cx - r, cy - 6)], fill=(30, 30, 30),
               width=2)
    elif kind == "chart":
        d.rectangle([x, y, x + s, y + s], fill=(238, 234, 222))
        bars = [(8, 18, 8), (20, 26, 8), (32, 14, 8), (44, 34, 8)]
        for bx, bh, bw in bars:
            d.rectangle([x + bx, y + s - 8 - bh, x + bx + bw, y + s - 8],
                        fill=(52, 110, 178))
        d.polygon([(x + 6, y + 34), (x + 20, y + 22), (x + 32, y + 28),
                   (x + 48, y + 10)], fill=(34, 140, 70))
        d.polygon([(x + 44, y + 8), (x + 52, y + 10), (x + 48, y + 16)],
                  fill=(34, 140, 70))

# ------------------------------------------------------------ layout -----
WARN = []


def check(cond, msg):
    if not cond:
        WARN.append(msg)


def draw_masthead(d):
    f = font(38, bold=True, serif=True)
    d.text((M, 6), "THE WORLD IN ONE DAY", font=f, fill=INK)
    f2 = font(10)
    tag = "No. 330 \u2014 ONE DAY ONLY"
    d.text((W - M - text_w(d, tag, f2), 12), tag, font=f2, fill=GREY)
    hline(d, M, W - M, 50, 3, RED)
    f3 = font(30, bold=True, serif=True)
    d.text((M, 54), "THURSDAY 26 NOVEMBER 2026", font=f3, fill=RED)
    f4 = font(11, bold=True)
    deck = ("MACY'S 100TH PARADE GROUNDED BY 60 MPH NOR'EASTER  \u2022  "
            "INDIA MARKS 18 YEARS SINCE 26/11  \u2022  GUKESH AND SINDAROV "
            "DRAW GAME 3 IN GENEVA")
    d.text((M, 90), deck, font=f4, fill=INK)
    hline(d, M, W - M, 108, 2, INK)


def draw_numbers(d):
    x0, y0, x1, y1 = M, 112, W - M, 160
    d.rectangle([x0, y0, x1, y1], fill=NUMBG, outline=NUMBD, width=1)
    lx = x0 + 8
    f = font(12, bold=True)
    d.text((lx, y0 + 8), "BY THE", font=f, fill=RED)
    d.text((lx, y0 + 24), "NUMBERS", font=f, fill=RED)
    cell_w = (x1 - (lx + 82)) / 6.0
    for i, (num, lab) in enumerate(NUMBERS):
        cx = lx + 82 + i * cell_w
        fn = font(19, bold=True)
        d.text((cx, y0 + 5), num, font=fn, fill=INK)
        fl = font(8)
        ly = y0 + 28
        for part in lab.split("\n"):
            d.text((cx, ly), part, font=fl, fill=GREY)
            ly += 9


def draw_features(d):
    y0, y1 = 164, 324
    col_w = (CW - 16) / 3.0
    for i, ft in enumerate(FEATURES):
        x = M + i * (col_w + 8)
        scene = {"macys": scene_macys, "india": scene_india,
                 "chess": scene_chess}[ft["scene"]]
        scene(d, int(x), y0, int(col_w), 64)
        badge(d, int(x) + 12, y0 + 12, 11, ft["num"])
        fh = font(13, bold=True)
        d.text((x, y0 + 70), ft["head"], font=fh, fill=INK)
        fb = font(11)
        lines = wrap(d, ft["body"], fb, col_w)
        check(len(lines) <= 5, "feature %d body wraps to %d lines"
              % (ft["num"], len(lines)))
        draw_lines(d, x, y0 + 88, lines[:5], fb, leading=12.5)
        ft2 = font(9, bold=True)
        d.text((x, y0 + 88 + min(len(lines), 5) * 12.5 + 3),
               "%s \u2022 %s" % (ft["tag"], ft["src"]), font=ft2, fill=RED)


def draw_stats(d):
    y0, y1 = 328, 348
    d.rectangle([M, y0, W - M, y1], fill=BLACK)
    f = font(11, bold=True)
    s = ("55 STORIES  \u2022  15 DRAWN SCENES  \u2022  9 REGIONS  \u2022  "
         "30+ SOURCES  \u2022  16 FIELDS  \u2022  113 DRONES OVER KYIV")
    d.text(((W - text_w(d, s, f)) / 2, y0 + 4), s, font=f, fill=(255, 255, 255))


def draw_secondaries(d):
    y0 = 352
    col_w = (CW - 24) / 4.0
    for idx, (num, head, body, tag, src, icon) in enumerate(SECONDARIES):
        r, c = divmod(idx, 4)
        x = M + c * (col_w + 8)
        y = y0 + r * 58
        draw_icon(d, icon, int(x), int(y) + 1, 58)
        badge(d, int(x) + 9, int(y) + 9, 9, num)
        tx = x + 66
        tw = col_w - 66
        fh = font(10, bold=True)
        d.text((tx, y), head, font=fh, fill=INK)
        fb = font(9)
        lines = wrap(d, body, fb, tw)
        check(len(lines) <= 3, "secondary %d body wraps to %d lines"
              % (num, len(lines)))
        draw_lines(d, tx, y + 13, lines[:3], fb, leading=11)
        ft = font(8, bold=True)
        d.text((tx, y + 13 + min(len(lines), 3) * 11 + 1),
               "%s \u2022 %s" % (tag, src), font=ft, fill=RED)


def draw_map(d):
    y0 = 530
    f = font(10, bold=True)
    d.text((M, y0), "THE WORLD TODAY \u2014 WHERE IT HAPPENED "
           "(pins = story numbers)", font=f, fill=INK)
    box = (M, y0 + 16, W - M, y0 + 80)
    d.rectangle(box, fill=SEA, outline=RULE, width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    for num, lon, lat, nudge_x, nudge_y in PINS:
        px, py = lonlat_to_xy(lon, lat, box)
        badge(d, int(px) + nudge_x, int(py) + nudge_y, 8, num)
    # UTC strip
    y1 = y0 + 88
    hline(d, M, W - M, y1, 1, RULE)
    f2 = font(9, bold=True)
    d.text((M, y1 + 4), "THE DAY IN UTC", font=f2, fill=RED)
    f3 = font(9)
    d.text((M + 108, y1 + 4), UTC_STRIP, font=f3, fill=INK)


def draw_also(d):
    # Tag rides on the headline line (right-aligned) so a 34px row holds
    # headline + 2 body lines with no collision.
    y0 = 640
    col_w = (CW - 24) / 4.0
    for idx, (num, head, body, tag) in enumerate(ALSO):
        r, c = divmod(idx, 4)
        x = M + c * (col_w + 8)
        y = y0 + r * 34
        fh = font(9.5, bold=True)
        d.text((x, y), "%d. %s" % (num, head), font=fh, fill=INK)
        ft = font(8, bold=True)
        d.text((x + col_w - text_w(d, tag, ft), y + 1), tag, font=ft,
               fill=RED)
        fb = font(9)
        lines = wrap(d, body, fb, col_w)
        check(len(lines) <= 2, "ALSO %d body wraps to %d lines"
              % (num, len(lines)))
        draw_lines(d, x, y + 12, lines[:2], fb, leading=10.5)


def draw_datecheck_footer(d):
    y0 = 984
    d.rectangle([M, y0, W - M, y0 + 22], fill=(232, 214, 214),
                outline=(200, 160, 160), width=1)
    f = font(8.5, bold=True)
    lab = "DATE CHECK \u2014 LEFT OUT ON PURPOSE: "
    d.text((M + 4, y0 + 2), lab, font=f, fill=DARKRED)
    f2 = font(8)
    lx = M + 4 + text_w(d, lab, f)
    lines = wrap(d, DATE_CHECK, f2, (W - M - 4) - lx)
    check(len(lines) <= 2, "DATE CHECK wraps to %d lines" % len(lines))
    draw_lines(d, lx, y0 + 2, lines[:2], f2, fill=INK, leading=10)
    f3 = font(7.5)
    check(text_w(d, FOOTER, f3) <= CW, "footer too wide")
    d.text((M, 1010), FOOTER, font=f3, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    draw_features(d)
    draw_stats(d)
    draw_secondaries(d)
    draw_map(d)
    draw_also(d)
    draw_datecheck_footer(d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    print("saved", out, img.size, os.path.getsize(out), "bytes")
    print("stories:", 3 + len(SECONDARIES) + len(ALSO),
          "| illustrated:", 3 + len(SECONDARIES),
          "| date-check items:", DATE_CHECK.count("\u2022") + 1)
    if WARN:
        print("OVERFLOW WARNINGS:")
        for wmsg in WARN:
            print(" -", wmsg)
    else:
        print("no overflow warnings")


if __name__ == "__main__":
    main()
