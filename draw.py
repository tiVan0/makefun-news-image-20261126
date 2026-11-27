#!/usr/bin/env python3
"""Draw the 26 November 2026 world-news broadsheet, 1024x1024 PNG.

Builder A design: classic broadsheet. Masthead + giant date, deck of the
three leads, three big illustrated features, twelve small illustrated
secondaries, a numbered world map, a UTC timeline, a BY THE NUMBERS band,
a numbered list of the remaining forty stories, a DATE CHECK box and an
honesty footer. Every story carries one complete sentence: nothing is cut
mid-sentence. All art is drawn here with PIL primitives, scaled relative
to each panel, so the same scene works at feature size and at thumb size.
Nothing is loaded from disk except the DejaVu fonts shipped with the system.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (20, 20, 20)
RED = (163, 18, 18)
BLUE = (27, 58, 107)
GREY = (110, 108, 100)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, width, draw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, width, fill=INK, leading=None):
    if leading is None:
        leading = fnt.size + 3
    lines = wrap(text, fnt, width, draw)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x, y, w, fill=INK, h=2):
    draw.rectangle([x, y, x + w, y + h], fill=fill)


def badge(draw, x, y, n, r=9):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=(255, 255, 255))
    t = str(n)
    f = font(SANSB, 10 if len(t) < 2 else 9)
    tw = draw.textlength(t, font=f)
    draw.text((x + r - tw / 2, y + r - 7), t, font=f, fill=(255, 255, 255))


FEATURES = [
    (1, "EU SUMMIT STALLS",
     "EU leaders closed the Brussels summit with no deal on the 1.58 trillion euro "
     "2028-34 budget or the 45 billion euro Ukraine loan, and will try again on 17-18 December.",
     "CONFIRMED", "Reuters", "eu"),
    (2, "GUKESH-SINDAROV DRAW",
     "Game 3 of the World Chess Championship in Geneva ended in a draw after a tense "
     "60-move Berlin defence, leaving the match level at 1.5-1.5 before the first rest day.",
     "CONFIRMED", "Chess.com", "chess"),
    (3, "BANGKOK REFINERY BLAST",
     "An explosion and fire at the Bangchak refinery in Bangkok hurt nine people, three "
     "critically, and forced every production unit to shut while the cause is probed.",
     "CONFIRMED", "AP / CNN", "fire"),
]

SECONDARY = [
    (4, "INDIA REMEMBERS 26/11",
     "India marked Constitution Day and 18 years since the Mumbai attacks.",
     "OFFICIAL", "ANI", "india"),
    (5, "KYIV HIT BY MISSILES",
     "Overnight ballistic strikes wounded seven; 113 drones came, 87 were downed.",
     "CONFIRMED", "Reuters", "kyiv"),
    (6, "KOREA HIKES TO 3.25%",
     "Bank of Korea raised rates 25bp, its third hike of 2026.",
     "OFFICIAL", "Reuters", "bank"),
    (7, "GAZA: HAMAS OFFICIAL KILLED",
     "Israel killed Hamas official Khaled Abu Nada; nine died overnight.",
     "CONFIRMED", "Reuters", "gaza"),
    (8, "JAZAN STRIKE KILLS ONE",
     "A projectile hit a Saudi refinery, killing a Nepalese worker.",
     "CONFIRMED", "CNN", "oil"),
    (9, "KIM SHOWS NUCLEAR HAND",
     "KCNA says Kim toured enrichment plants and ordered wider tactical deployment.",
     "REPORTED", "KCNA", "atom"),
    (10, "THANKSGIVING WITHOUT PARADE",
     "A nor'easter hit New York; US markets shut and 350 flights were axed.",
     "CONFIRMED", "Barron's", "storm"),
    (11, "PARIS STUDENTS MARCH",
     "About 2,000 marched Bastille to Pantheon for education funding.",
     "CONFIRMED", "Franceinfo", "paris"),
    (12, "PAKISTAN'S MAN IN ORBIT",
     "Zeeshan Ali spent his first full day aboard Tiangong station.",
     "CONFIRMED", "AP", "space"),
    (13, "DHAKA GARMENT UNREST",
     "Police fired tear gas as workers blocked highways; 360 factories shut.",
     "CONFIRMED", "Reuters", "factory"),
    (14, "CHAMPIONS LEAGUE NIGHT",
     "Lille stunned Bayern 2-1; Liverpool won 3-0 at Brugge.",
     "CONFIRMED", "myKhel", "ball"),
    (15, "AUSTRALIA'S AI BUILD-OUT",
     "Private capex jumped 12.2% in Q3, the biggest rise since 2011.",
     "OFFICIAL", "ABS", "chart"),
]

LISTED = [
    (16, "KHARKIV: TWO KILLED", "Russian drones hit flats in Kharkiv, killing two and cutting power in seven regions.", "CONFIRMED"),
    (17, "250 FALLEN RETURNED", "Ukraine received the bodies of 250 fallen soldiers; 22 went the other way.", "OFFICIAL"),
    (18, "ZELENSKY WARNS OF NEW STRIKE", "Russia is preparing another mass strike in the coming days, the president said.", "OFFICIAL"),
    (19, "UKRAINE HITS BACK DEEP", "Drones struck the Nevinnomyssk power plant and Subkhankulovo pumping station.", "REPORTED"),
    (20, "MARINOVKA AIRFIELD STRUCK", "Ukraine says its drones hit Marinovka air base and a Krasnodar refinery.", "CLAIM"),
    (21, "F-16 HELP APPROVED", "The US approved a $621.9m F-16 maintenance package for Ukraine.", "OFFICIAL"),
    (22, "VIRGIN STAFF WALK OUT", "Ground staff struck at four Australian airports in a pay dispute.", "CONFIRMED"),
    (23, "CAIRO TOLL RISES", "The driver in the tanker fire was detained; the toll is now 31 dead, 26 hurt.", "CONFIRMED"),
    (24, "OLI SLAMS NEPAL VISIT", "Ex-PM Oli called PM Balen Shah's India visit unproductive.", "REPORTED"),
    (25, "HASINA TALK 'ONLY TALK'", "No concrete move yet on the ex-PM's planned December return, a party leader said.", "REPORTED"),
    (26, "BRONZES COME HOME", "India received three repatriated bronze idols from the US and Netherlands.", "OFFICIAL"),
    (27, "INDIA'S WOMEN WIN", "India's women's hockey team beat Japan on Thursday.", "REPORTED"),
    (28, "SENSEX RALLIES", "Indian shares rose while US markets shut for Thanksgiving.", "REPORTED"),
    (29, "KOREA'S SEVEN SEEDS", "President Lee ordered faster work on seven seed growth projects.", "OFFICIAL"),
    (30, "KORAIL WORK-TO-RULE", "Rail union members staged a work-to-rule protest over pay.", "REPORTED"),
    (31, "K-CULTURE PLEDGE", "Culture minister nominee Kang Yu-jung vowed support for K-culture exports.", "OFFICIAL"),
    (32, "BRENT NEARS $95", "Brent rose to $94.71 on supply fears after the Saudi strikes.", "CONFIRMED"),
    (33, "GULF MARKETS MUTED", "Gulf shares were flat as Saudi energy strikes raised maritime danger.", "CONFIRMED"),
    (34, "OPEC+ TO MEET SUNDAY", "Ministers gather on 29 November to set 2027 output policy.", "OFFICIAL"),
    (35, "RAS TANURA LOADINGS HALTED", "A shipping source told CNN oil loadings at Ras Tanura were suspended.", "REPORTED"),
    (36, "RISING STARS SEMI", "India A faced Sri Lanka A in the semi-final; Sooryavanshi fell for 40.", "CONFIRMED"),
    (37, "BULGARIA JOINS LOAN", "Bulgaria will join the 20bn euro non-military part of the Ukraine loan.", "OFFICIAL"),
    (38, "MERZ'S VETO WARNING", "Chancellor Merz said all 27 states must back the Ukraine loan.", "OFFICIAL"),
    (39, "MACRON DEFENDS FARM CASH", "'Not a single euro of CAP must be withheld from France,' Macron said.", "OFFICIAL"),
    (40, "COSTA'S DECEMBER DEADLINE", "Council chief Costa urged leaders to settle the budget by year's end.", "OFFICIAL"),
    (41, "RBA: MOSTLY IMPORTED", "Australia's central bank says about 70% of the capex surge is imported gear.", "OFFICIAL"),
    (42, "ASX UP 0.82%", "Australian shares rose to 8,763.8, led by miners BHP, Rio and South32.", "REPORTED"),
    (43, "BANGCHAK: SUPPLY SAFE", "Thailand's energy minister said fuel supply was unaffected by the shutdown.", "OFFICIAL"),
    (44, "JAISHANKAR: ZERO TOLERANCE", "India's foreign minister marked 26/11 with a zero-tolerance pledge.", "OFFICIAL"),
    (45, "BAPTISTE: END BLOCKADES", "France's minister urged an end to campus blockades hurting first-years.", "OFFICIAL"),
    (46, "27,619 FLIGHTS, 350 AXED", "The FAA scheduled 27,619 US flights for Thanksgiving; 350 were cancelled.", "OFFICIAL"),
    (47, "WALL ST SHUT", "The NYSE and Nasdaq closed for Thanksgiving, as did most banks.", "OFFICIAL"),
    (48, "MODI HONOURS AMBEDKAR", "PM Modi paid tribute to Dr Ambedkar on Constitution Day.", "REPORTED"),
    (49, "CONGRESS MARCHES", "Congress held a nationwide Samvidhan Raksha March on Constitution Day.", "REPORTED"),
    (50, "INDIA AT UN ON AI ARMS", "India spoke at the UN about AI in warfare.", "REPORTED"),
    (51, "RUSSIA: 343 DRONES DOWN", "Moscow claimed 343 Ukrainian drones were intercepted.", "CLAIM"),
    (52, "PRISONER SWAP TALKS ADVANCE", "Moscow said lists for another large prisoner exchange are being finalised.", "REPORTED"),
    (53, "RUSSIA'S DAILY LOSSES", "Ukraine's General Staff put Russian losses at 2,091 personnel in a day.", "CLAIM"),
    (54, "LACH HUYEN BREAKS GROUND", "PSA Vietnam began a new container terminal at Hai Phong.", "CONFIRMED"),
    (55, "KOREA-GULF TIES", "Korea's cooperation talks with Gulf states continued on Thursday.", "REPORTED"),
]

UTC = [
    ("01:43", "SEOUL hikes to 3.25%"),
    ("07:45", "BANGKOK blast, 9 hurt"),
    ("08:00", "KYIV: 87 of 113 drones downed"),
    ("12:57", "BRUSSELS summit opens"),
    ("14:00", "PARIS students march"),
    ("20:53", "JAZAN strike reported"),
]

DATECHECK = ("DATE CHECK — LEFT OUT ON PURPOSE:  Macy's parade postponement (25 Nov)  •  "
             "Cairo tanker fire (25 Nov)  •  Bangladesh wage award (25 Nov)  •  Shenzhou-24 launch (25 Nov)  •  "
             "Swiss office expelled (25 Nov)  •  US Section 301 tariffs (25 Nov)  •  Ras Tanura claim (25 Nov)  •  "
             "S. Africa Test sweep (25 Nov)  •  Sooryavanshi 204 (24 Nov)  •  Kamarajar Port (25 Nov)  •  "
             "Nepal aid (23 Nov)  •  Hasina return plan (24 Nov)  •  Vance on Huang (25 Nov)  •  Blysk laser (25 Nov)")


def scene(draw, kind, x, y, w, h):
    """One small drawn illustration, all coordinates relative to its panel."""
    def X(f):
        return x + int(f * w)
    def Y(f):
        return y + int(f * h)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)
    cx, cy = X(0.5), Y(0.5)
    if kind == "eu":
        draw.rectangle([x, y, x + w, y + h], fill=(30, 60, 140))
        for i in range(12):
            a = math.pi * 2 * i / 12 - math.pi / 2
            px = cx + int(0.32 * w * math.cos(a))
            py = cy + int(0.28 * h * math.sin(a))
            draw.regular_polygon((px, py, max(2, w // 48)), 5, fill=(255, 210, 60))
    elif kind == "chess":
        side = min(w // 4, h)
        s = side // 8
        ox = x + 4
        for r in range(8):
            for c in range(8):
                if (r + c) % 2 == 0:
                    draw.rectangle([ox + c * s, y + r * s,
                                    ox + (c + 1) * s, y + (r + 1) * s],
                                   fill=(40, 40, 40))
        draw.ellipse([ox + 2 * s, y + 1 * s, ox + 3 * s, y + 2 * s],
                     fill=(255, 255, 255), outline=INK)
        draw.ellipse([ox + 5 * s, y + 6 * s, ox + 6 * s, y + 7 * s], fill=INK)
        draw.rectangle([ox, y, ox + side, y + side], outline=INK, width=1)
        d2 = font(SANSB, max(12, h // 3))
        draw.text((ox + side + 10, y + h // 2 - 10), "1.5 - 1.5",
                  font=d2, fill=INK)
        draw.text((ox + side + 10, y + h // 2 + 12), "GAME 3 • 60 MOVES",
                  font=font(SANSB, max(9, h // 6)), fill=GREY)
    elif kind == "fire":
        draw.rectangle([x, y, x + w, y + h], fill=(60, 30, 20))
        for f in (0.10, 0.35, 0.60, 0.85):
            draw.rectangle([X(f) - 6, Y(0.45), X(f) + 6, y + h - 2], fill=(120, 120, 120), outline=INK)
        draw.polygon([(cx - w // 5, Y(0.55)), (cx, Y(0.05)), (cx + w // 5, Y(0.55))], fill=(255, 140, 0))
        draw.polygon([(cx - w // 10, Y(0.55)), (cx, Y(0.25)), (cx + w // 10, Y(0.55))], fill=(255, 220, 0))
        draw.ellipse([X(0.55), Y(0.02), X(0.70), Y(0.16)], fill=(90, 90, 90))
        draw.ellipse([X(0.68), Y(0.08), X(0.82), Y(0.20)], fill=(110, 110, 110))
    elif kind == "india":
        draw.rectangle([x, y, x + w, y + h // 3], fill=(255, 153, 51))
        draw.rectangle([x, y + h // 3, x + w, y + 2 * h // 3], fill=(255, 255, 255))
        draw.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(19, 136, 8))
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=(0, 0, 128), width=2)
    elif kind == "kyiv":
        draw.rectangle([x, y, x + w, y + h], fill=(120, 160, 210))
        for f, fh in [(0.05, 0.55), (0.38, 0.75), (0.70, 0.45)]:
            draw.rectangle([X(f), Y(1 - fh), X(f + 0.25), y + h - 2], fill=(190, 190, 190), outline=INK)
        for f in (0.15, 0.55, 0.80):
            draw.ellipse([X(f), Y(0.08), X(f + 0.18), Y(0.22)], fill=(90, 90, 90))
    elif kind == "bank":
        draw.rectangle([x, y, x + w, y + h], fill=(230, 225, 200))
        draw.polygon([(X(0.05), Y(0.40)), (cx, Y(0.08)), (X(0.95), Y(0.40))], fill=(120, 30, 30))
        for f in (0.12, 0.34, 0.56, 0.78):
            draw.rectangle([X(f), Y(0.42), X(f + 0.10), y + h - 4], fill=(240, 240, 240), outline=INK)
    elif kind == "gaza":
        draw.rectangle([x, y, x + w, y + h], fill=(200, 195, 180))
        for f, fh in [(0.05, 0.45), (0.32, 0.65), (0.60, 0.40), (0.82, 0.55)]:
            draw.rectangle([X(f), Y(1 - fh), X(f + 0.16), y + h - 2], fill=(150, 145, 130), outline=INK)
        draw.ellipse([X(0.35), Y(0.05), X(0.50), Y(0.22)], fill=(120, 120, 120))
    elif kind == "oil":
        draw.rectangle([x, y, x + w, y + h], fill=(40, 50, 70))
        draw.line([X(0.15), Y(0.95), X(0.28), Y(0.20), X(0.41), Y(0.95)], fill=(200, 200, 200), width=3)
        draw.polygon([(X(0.68), Y(0.45)), (X(0.74), Y(0.15)), (X(0.80), Y(0.45))], fill=(255, 140, 0))
        draw.rectangle([X(0.62), Y(0.45), X(0.88), y + h - 2], fill=(140, 140, 140), outline=INK)
    elif kind == "atom":
        draw.rectangle([x, y, x + w, y + h], fill=(25, 25, 35))
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 210, 60))
        draw.ellipse([X(0.22), Y(0.30), X(0.78), Y(0.70)], outline=(120, 200, 255), width=2)
        draw.ellipse([X(0.30), Y(0.22), X(0.70), Y(0.78)], outline=(120, 200, 255), width=2)
    elif kind == "storm":
        draw.rectangle([x, y, x + w, y + h], fill=(90, 110, 140))
        draw.ellipse([X(0.10), Y(0.12), X(0.45), Y(0.45)], fill=(60, 60, 70))
        draw.ellipse([X(0.38), Y(0.05), X(0.75), Y(0.40)], fill=(80, 80, 90))
        for f in (0.15, 0.40, 0.65, 0.85):
            draw.line([X(f), Y(0.55), X(f - 0.05), Y(0.80)], fill=(180, 220, 255), width=2)
    elif kind == "paris":
        draw.rectangle([x, y, x + w, y + h], fill=(210, 225, 245))
        draw.polygon([(X(0.30), Y(0.95)), (cx, Y(0.05)), (X(0.70), Y(0.95))], outline=INK, width=2)
        draw.line([cx, Y(0.05), cx, Y(0.95)], fill=INK, width=2)
        for f in (0.15, 0.30, 0.45, 0.60, 0.75, 0.90):
            draw.ellipse([X(f) - 2, Y(0.88), X(f) + 2, Y(0.94)], fill=RED)
    elif kind == "space":
        draw.rectangle([x, y, x + w, y + h], fill=(8, 8, 24))
        for f, g in [(0.10, 0.15), (0.30, 0.30), (0.55, 0.12), (0.80, 0.25), (0.20, 0.60), (0.70, 0.55)]:
            draw.ellipse([X(f), Y(g), X(f) + 3, Y(g) + 3], fill=(255, 255, 255))
        draw.rectangle([X(0.35), Y(0.35), X(0.65), Y(0.55)], fill=(180, 180, 190), outline=(255, 255, 255))
        draw.rectangle([X(0.15), Y(0.42), X(0.35), Y(0.48)], fill=(60, 120, 200))
        draw.rectangle([X(0.65), Y(0.42), X(0.85), Y(0.48)], fill=(60, 120, 200))
        draw.ellipse([cx - 5, Y(0.62), cx + 5, Y(0.82)], fill=(0, 150, 80), outline=(255, 255, 255))
    elif kind == "factory":
        draw.rectangle([x, y, x + w, y + h], fill=(220, 210, 190))
        draw.rectangle([X(0.06), Y(0.40), X(0.60), y + h - 2], fill=(160, 60, 60), outline=INK)
        draw.rectangle([X(0.65), Y(0.15), X(0.72), Y(0.40)], fill=(120, 120, 120))
        draw.rectangle([X(0.76), Y(0.25), X(0.83), Y(0.40)], fill=(120, 120, 120))
        for f in (0.62, 0.72, 0.82, 0.92):
            draw.ellipse([X(f) - 2, Y(0.85), X(f) + 2, Y(0.92)], fill=INK)
    elif kind == "ball":
        draw.rectangle([x, y, x + w, y + h], fill=(40, 140, 60))
        draw.rectangle([x + 3, y + 3, x + w - 3, y + h - 3], outline=(255, 255, 255), width=2)
        draw.line([cx, y + 3, cx, y + h - 3], fill=(255, 255, 255), width=1)
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=(255, 255, 255), width=2)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255), outline=INK)
    elif kind == "chart":
        draw.rectangle([x, y, x + w, y + h], fill=(240, 240, 230))
        base = y + h - 6
        for i, fh in enumerate([0.18, 0.30, 0.26, 0.48, 0.62]):
            bx = X(0.08 + i * 0.18)
            draw.rectangle([bx, base - int(fh * h), bx + int(0.11 * w), base], fill=BLUE)
        draw.line([X(0.06), Y(0.30), X(0.94), Y(0.18)], fill=RED, width=2)


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(190, 215, 235), outline=INK, width=1)
    land = (222, 208, 170)
    draw.polygon([(x + 30, y + 18), (x + 150, y + 8), (x + 190, y + 30), (x + 150, y + 55),
                  (x + 90, y + 60), (x + 40, y + 45)], fill=land)
    draw.polygon([(x + 150, y + 62), (x + 185, y + 60), (x + 180, y + 88), (x + 155, y + 92)], fill=land)
    draw.polygon([(x + 470, y + 12), (x + 540, y + 8), (x + 555, y + 28), (x + 520, y + 42),
                  (x + 480, y + 38)], fill=land)
    draw.polygon([(x + 480, y + 46), (x + 540, y + 44), (x + 560, y + 70), (x + 520, y + 92),
                  (x + 490, y + 78)], fill=land)
    draw.polygon([(x + 560, y + 10), (x + 760, y + 6), (x + 830, y + 30), (x + 800, y + 62),
                  (x + 700, y + 70), (x + 600, y + 50), (x + 560, y + 32)], fill=land)
    draw.polygon([(x + 850, y + 72), (x + 905, y + 70), (x + 910, y + 88), (x + 860, y + 90)], fill=land)
    pins = [(1, 508, 18), (2, 520, 38), (3, 742, 56), (4, 668, 58), (5, 552, 18),
            (6, 800, 30), (7, 578, 44), (8, 592, 56), (9, 812, 22), (10, 148, 30),
            (11, 488, 36), (12, 700, 42), (13, 718, 60), (14, 472, 16), (15, 882, 80)]
    for n, px, py in pins:
        badge(draw, x + px - 9, y + py - 9, n)
    draw.text((x + 8, y + 4), "THE WORLD TODAY — WHERE IT HAPPENED (pins = story numbers)",
              font=font(SANSB, 10), fill=INK)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.text((14, 6), "THE WORLD IN ONE DAY", font=font(SERIF, 44), fill=INK)
    d.text((W - 218, 16), "No. 330 — ONE DAY ONLY", font=font(SANSB, 11), fill=GREY)
    rule(d, 12, 58, W - 24, fill=RED, h=3)
    date_f = font(SERIF, 30)
    dtxt = "THURSDAY 26 NOVEMBER 2026"
    d.text(((W - d.textlength(dtxt, font=date_f)) / 2, 64), dtxt, font=date_f, fill=RED)
    deck = ("EU SUMMIT STALLS ON BUDGET AND UKRAINE CASH  •  GUKESH AND SINDAROV DRAW GAME 3 IN GENEVA  •  "
            "BANGKOK REFINERY BLAST HURTS NINE")
    d.text(((W - d.textlength(deck, font=font(SANSB, 11))) / 2, 100), deck,
           font=font(SANSB, 11), fill=INK)
    rule(d, 12, 118, W - 24, fill=INK, h=2)
    fy, fh = 126, 140
    fw = 326
    for i, (n, head, body, tag, src, kind) in enumerate(FEATURES):
        fx = 12 + i * (fw + 8)
        scene(d, kind, fx, fy, fw, 66)
        badge(d, fx + 4, fy + 4, n)
        yy = fy + 72
        yy = para(d, fx, yy, head, font(SANSB, 12), fw, leading=15)
        yy = para(d, fx, yy + 1, body, font(SANS, 10), fw, leading=13)
        d.text((fx, fy + fh - 13), "%s  •  %s" % (tag, src), font=font(SANSB, 8), fill=RED)
    d.rectangle([12, 274, W - 12, 300], fill=INK)
    nums = "55 STORIES   •   15 DRAWN SCENES   •   9 REGIONS   •   30+ SOURCES   •   16 FIELDS   •   113 DRONES OVER KYIV"
    d.text(((W - d.textlength(nums, font=font(SANSB, 13))) / 2, 279), nums,
           font=font(SANSB, 13), fill=(255, 255, 255))
    sy = 308
    cw, chh = 244, 56
    for i, (n, head, body, tag, src, kind) in enumerate(SECONDARY):
        col, row = i % 4, i // 4
        sx = 12 + col * (cw + 8)
        syy = sy + row * (chh + 4)
        scene(d, kind, sx, syy, 52, 52)
        badge(d, sx + 2, syy + 2, n, r=8)
        tx = sx + 58
        d.text((tx, syy), head, font=font(SANSB, 9), fill=INK)
        para(d, tx, syy + 12, body, font(SANS, 8), cw - 58, leading=10)
        d.text((tx, syy + 44), "%s • %s" % (tag, src), font=font(SANSB, 7), fill=RED)
    draw_map(d, 12, 486, W - 24, 82)
    d.text((12, 574), "THE DAY IN UTC", font=font(SANSB, 10), fill=RED)
    utc_txt = "   |   ".join("%s  %s" % (t, label) for t, label in UTC)
    para(d, 118, 574, utc_txt, font(SANS, 9), W - 130, leading=11)
    rule(d, 12, 592, W - 24, fill=INK, h=1)
    ly = 600
    colw = 244
    for i, (n, head, body, tag) in enumerate(LISTED):
        col, row = i // 10, i % 10
        lx = 12 + col * (colw + 8)
        lyy = ly + row * 36
        d.text((lx, lyy), "%d. %s" % (n, head), font=font(SANSB, 8), fill=INK)
        para(d, lx, lyy + 11, body, font(SANS, 8), colw, leading=10)
        d.text((lx, lyy + 30), tag, font=font(SANSB, 6), fill=GREY)
    d.rectangle([12, 960, W - 12, 998], outline=RED, width=1)
    para(d, 18, 964, DATECHECK, font(SANS, 8), W - 36, leading=10)
    foot = ("Every story happened or was first reported on Thursday 26 November 2026.  •  "
            "Drawn illustrations, not photographs.  •  HOW SURE: CONFIRMED = verified by source; "
            "OFFICIAL = from an authority; REPORTED = as reported; CLAIM = one side's claim.")
    para(d, 12, 1002, foot, font(SANS, 8), W - 24, leading=10)
    return img


if __name__ == "__main__":
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")
