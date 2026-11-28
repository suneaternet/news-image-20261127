#!/usr/bin/env python3
"""Build the 27 November 2026 world-news poster (1024x1024 PNG).

Fresh design for the make.fun news-image-20261127 bounty: a one-page
broadsheet that sums up the day in a masthead, one lead story, four
half-width stories, six small cards and an "also" strip. All twelve
stories were verified against Reuters / CNN / WSJ / AP / ICC / Bloomberg
reporting of 26-27 Nov 2026 (see SOURCES.md).

Run:  python3 generate_poster.py [output-path]
Default output: out/entry.png next to this script.
Only Pillow is needed, and only for this build-time tooling -- the
entry program itself (main.py) uses the standard library only.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (246, 241, 231)
NAVY = (22, 35, 59)
NAVY_DARK = (15, 25, 43)
RED = (178, 38, 29)
GOLD = (198, 158, 40)
INK = (26, 26, 24)
GRAY = (96, 92, 84)
CARD = (255, 253, 248)
CARD_LINE = (213, 204, 186)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, xy, text, fnt, fill, max_width, line_h=None):
    """Draw wrapped text; returns the y just below the last line."""
    x, y = xy
    lh = line_h or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def tag(draw, x, y, label, fg, size=16):
    fnt = font(SANS_BOLD, size)
    draw.text((x, y), label, font=fnt, fill=fg)


def half_card(draw, x, y, w, h, tag_text, tag_color, headline, body):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD,
                           outline=CARD_LINE, width=1)
    draw.rectangle([x, y, x + w, y + 5], fill=tag_color)
    tx = x + 18
    ty = y + 16
    tag(draw, tx, ty, tag_text, tag_color, size=15)
    hf = font(SANS_BOLD, 24)
    y2 = draw_wrapped(draw, (tx, ty + 28), headline, hf, INK, w - 36,
                      line_h=29)
    bf = font(SANS, 18)
    draw_wrapped(draw, (tx, y2 + 6), body, bf, GRAY, w - 36, line_h=23)


def small_card(draw, x, y, w, h, tag_text, tag_color, headline, body):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD,
                           outline=CARD_LINE, width=1)
    tx = x + 14
    ty = y + 12
    tag(draw, tx, ty, tag_text, tag_color, size=13)
    hf = font(SANS_BOLD, 22)
    y2 = draw_wrapped(draw, (tx, ty + 26), headline, hf, INK, w - 28,
                      line_h=26)
    bf = font(SANS, 17)
    draw_wrapped(draw, (tx, y2 + 5), body, bf, GRAY, w - 28, line_h=21)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead: 0-104 ------------------------------------------
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 104, W, 108], fill=GOLD)
    d.text((28, 12), "THE WORLD", font=font(SERIF, 50), fill=WHITE)
    d.text((28, 70), "IN ONE IMAGE", font=font(SANS_BOLD, 20), fill=GOLD)
    right = "FRIDAY  •  27 NOVEMBER 2026"
    rw = d.textlength(right, font=font(SANS_BOLD, 23))
    d.text((W - 28 - rw, 22), right, font=font(SANS_BOLD, 23), fill=WHITE)
    sub = "12 STORIES  •  ONE DAY"
    sw = d.textlength(sub, font=font(SANS, 19))
    d.text((W - 28 - sw, 56), sub, font=font(SANS, 19), fill=(200, 205, 220))

    # ---- Ticker: 108-132 ------------------------------------------
    d.rectangle([0, 108, W, 132], fill=NAVY_DARK)
    ticker = ("GULF IN FLAMES   •   EUROPE DECIDES   •   UKRAINE ON ALERT   "
              "•   MARKETS SURGE   •   TECH SHIFTS")
    tw = d.textlength(ticker, font=font(SANS_BOLD, 15))
    d.text(((W - tw) / 2, 113), ticker, font=font(SANS_BOLD, 15),
           fill=(190, 196, 214))

    # ---- Lead story: 144-320 --------------------------------------
    lx, ly, lw, lh = 24, 144, W - 48, 176
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=8, fill=CARD,
                        outline=CARD_LINE, width=1)
    d.rectangle([lx, ly + 8, lx + 8, ly + lh - 8], fill=RED)
    tx = lx + 26
    tag(d, tx, ly + 14, "LEAD  —  MIDDLE EAST", RED, size=16)
    y = draw_wrapped(
        d, (tx, ly + 42),
        "Drone strike on Kuwait air base kills two Italian technicians",
        font(SERIF, 36), INK, lw - 52, line_h=43)
    draw_wrapped(
        d, (tx, y + 6),
        "Iranian-origin drones hit an air-defence station; Kuwait and Italy "
        "blame Iran. Tehran denies any role — and calls it a “false flag”.",
        font(SANS, 20), GRAY, lw - 52, line_h=26)

    # ---- Two half-width rows: 332-492, 504-664 --------------------
    gap = 16
    hw = (W - 48 - gap) // 2
    half_card(d, 24, 332, hw, 160, "GULF ESCALATES", RED,
              "Saudi coalition says it destroyed 50 Houthi targets",
              "Strikes hit Sanaa, Hodeidah and Saada after the Jazan "
              "refinery attack.")
    half_card(d, 24 + hw + gap, 332, hw, 160, "UKRAINE", RED,
              "Zelenskyy warns of a new massive Russian strike",
              "Kyiv says Moscow is readying an attack on energy and "
              "logistics targets.")
    half_card(d, 24, 504, hw, 160, "EUROPE  —  ECB", NAVY,
              "Spain’s Hernández de Cos picked as next ECB president",
              "The former Bank of Spain chief succeeds Christine Lagarde on "
              "7 February 2027.")
    half_card(d, 24 + hw + gap, 504, hw, 160, "EUROPE  —  SUMMIT", NAVY,
              "EU summit ends with no 2028–34 budget deal",
              "The €45bn Ukraine loan is backed by 24 states; the final "
              "decision comes in December.")

    # ---- Six small cards (3 x 2): 676-816, 828-968 ----------------
    cw = (W - 48 - 2 * gap) // 3
    rows = [
        ("MARKETS", NAVY, "China stocks: best day in 2 years",
         "CSI 300 +4.2% as Beijing pledges stronger state support."),
        ("UNITED STATES", RED, "Thanksgiving storm: 800,000+ lose power",
         "Bomb cyclone batters the East Coast; parade postponed."),
        ("NEW ZEALAND", NAVY, "Coalition 65 of 130 — one seat short",
         "Luxon’s bloc needs the Opportunity Party’s 7 seats."),
        ("BUSINESS", NAVY, "SAP weighs 10,000 job cuts in AI shift",
         "About 9% of staff; final number not set, Bloomberg reports."),
        ("JUSTICE", RED, "Duterte’s ICC trial opens Monday",
         "Ex-Philippine leader, 81, faces ICC charges over drug war."),
        ("NIGERIA", RED, "At least 30 killed in Niger State attack",
         "Suspected militants hit Borgu villages in a reprisal cycle."),
    ]
    y0 = 676
    ch = 140
    for i, (tg, col, head, body) in enumerate(rows):
        r, c = divmod(i, 3)
        small_card(d, 24 + c * (cw + gap), y0 + r * (ch + 12), cw, ch,
                   tg, col, head, body)

    # ---- Also strip: 976-1008 --------------------------------------
    ay = 976
    d.rectangle([0, ay, W, ay + 32], fill=NAVY)
    also = ("ALSO:  X launches its first parental controls for teens  •  "
            "Russia fired 113 drones at Ukraine overnight")
    aw = d.textlength(also, font=font(SANS_BOLD, 16))
    d.text(((W - aw) / 2, ay + 8), also, font=font(SANS_BOLD, 16),
           fill=WHITE)

    # ---- Footer -----------------------------------------------------
    foot = ("Sources: Reuters  •  CNN  •  WSJ  •  AP  •  ICC  •  Bloomberg   —   "
            "All stories reported 26–27 November 2026")
    fw = d.textlength(foot, font=font(SANS, 13))
    d.text(((W - fw) / 2, 1010), foot, font=font(SANS, 13), fill=GRAY)

    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "out",
                                                             "entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img = build()
    assert img.size == (1024, 1024), img.size
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
