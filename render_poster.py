#!/usr/bin/env python3
"""Render entry.png: a one-picture digest of the world news of Sunday 29 November 2026.

Draws a newspaper-style front page with Pillow: a dated masthead, the day's lead story
(Spain's election), six more stories across regions, and a business strip. Every story is
one reported on 29 November 2026 by the wire services and outlets named in the footer.
Output: entry.png beside this file, 1024x1024.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 40
CW = W - 2 * MARGIN  # content width

PAPER = (246, 241, 230)
INK = (22, 19, 14)
RED = (164, 18, 32)
BODY = (38, 34, 27)
FAINT = (185, 176, 156)
FOOT = (107, 100, 85)

NOTO = "/usr/share/fonts/truetype/noto/"
F_SERIF_BLACK = NOTO + "NotoSerifDisplay-Black.ttf"
F_SERIF_BOLD = NOTO + "NotoSerif-Bold.ttf"
F_SANS_BOLD = NOTO + "NotoSans-Bold.ttf"
F_SANS = NOTO + "NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def tracked(draw, xy, text, fnt, fill, tracking):
    """Draw uppercase text with letter tracking; returns the end x."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x - tracking


def tracked_width(draw, text, fnt, tracking):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * (len(text) - 1)


def tag(draw, x, y, text, bg, fg=PAPER, size=16):
    fnt = font(F_SANS_BOLD, size)
    tw = tracked_width(draw, text, fnt, 1.6)
    draw.rectangle([x, y, x + tw + 18, y + size + 11], fill=bg)
    tracked(draw, (x + 9, y + 4), text, fnt, fg, 1.6)
    return y + size + 11


def story(draw, x, y, colw, tag_text, headline, summary, h_size, s_size, tag_bg=INK):
    y = tag(draw, x, y, tag_text, tag_bg, size=15)
    y += 7
    hf = font(F_SERIF_BOLD, h_size)
    for line in wrap(draw, headline, hf, colw):
        draw.text((x, y), line, font=hf, fill=INK)
        y += int(h_size * 1.13)
    y += 2
    sf = font(F_SANS, s_size)
    for line in wrap(draw, summary, sf, colw):
        draw.text((x, y), line, font=sf, fill=BODY)
        y += int(s_size * 1.26)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 24

    # masthead rule + kicker
    d.rectangle([MARGIN, y, W - MARGIN, y + 5], fill=INK)
    y += 14
    kf = font(F_SANS_BOLD, 19)
    tracked(d, (MARGIN, y), "THE WORLD IN ONE PICTURE", kf, RED, 3.2)
    right = "WORLD NEWS DIGEST"
    rw = tracked_width(d, right, kf, 3.2)
    tracked(d, (W - MARGIN - rw, y), right, kf, INK, 3.2)
    y += 30

    # dateline, auto-fitted to the content width
    date_text = "SUNDAY 29 NOVEMBER 2026"
    size = 76
    while size > 40:
        df = font(F_SERIF_BLACK, size)
        if d.textlength(date_text, font=df) <= CW:
            break
        size -= 2
    # draw "SUNDAY" in red, the rest in ink, as one centred line
    sun_w = d.textlength("SUNDAY ", font=df)
    total = d.textlength(date_text, font=df)
    x0 = (W - total) / 2
    d.text((x0, y), "SUNDAY ", font=df, fill=RED)
    d.text((x0 + sun_w, y), "29 NOVEMBER 2026", font=df, fill=INK)
    y += int(size * 1.12)

    sub = "The day's biggest stories, as reported on the day — Europe, the Middle East, Asia and the Americas"
    sf = font(F_SANS, 19)
    sw = d.textlength(sub, font=sf)
    d.text(((W - sw) / 2, y), sub, font=sf, fill=(76, 70, 60))
    y += 26
    d.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=INK)
    d.rectangle([MARGIN, y + 5, W - MARGIN, y + 10], fill=INK)
    y += 16

    # lead story
    y = tag(d, MARGIN, y, "LEAD STORY · SPAIN", RED, size=17)
    y += 8
    hf = font(F_SERIF_BOLD, 40)
    for line in wrap(d, "Spain votes right: Sánchez concedes defeat, Feijóo's PP and Vox win a majority", hf, CW):
        d.text((MARGIN, y), line, font=hf, fill=INK)
        y += int(40 * 1.14)
    y += 6
    lf = font(F_SANS, 21)
    lead = ("After eight years in power, Pedro Sánchez admitted defeat in Sunday's snap election. "
            "The People's Party took 132 seats and far-right Vox 52 — 184 together, past the 176 "
            "needed to govern — making Alberto Núñez Feijóo prime minister in waiting.")
    for line in wrap(d, lead, lf, CW):
        d.text((MARGIN, y), line, font=lf, fill=BODY)
        y += int(21 * 1.32)
    y += 11
    d.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=INK)
    y += 13

    # grid of six stories, two columns x three rows
    items = [
        ("MIDDLE EAST · ISRAEL",
         "Netanyahu offers rival first turn as PM — talks end in deadlock",
         "Netanyahu proposed a rotating premiership, Eisenkot first. After two hours of talks in "
         "Tel Aviv, Eisenkot broke off to form his own government by 6 December."),
        ("MIDDLE EAST · YEMEN",
         "Saudi Arabia and Houthis trade strikes aimed at capitals",
         "Riyadh and the Houthis struck at each other's capitals as the Yemen war flared again; "
         "Pakistan said it would send troops to help defend Saudi Arabia."),
        ("EUROPE · UKRAINE WAR",
         "Russia says it shot down 1,200 Ukrainian drones in a day",
         "Moscow claimed its air defences destroyed more than 1,200 drones in one of the largest "
         "reported aerial barrages of the war."),
        ("ASIA · TAIWAN",
         "Taiwan votes to bring back nuclear power",
         "Voters backed ending the 'nuclear-free homeland' policy, reopening the door to nuclear "
         "power; the opposition kept Taipei in elections watched in Beijing."),
        ("AMERICAS · UNITED STATES",
         "Magnitude 5.0 earthquake rattles Los Angeles",
         "An offshore quake shook the Los Angeles coast; more than 90 aftershocks followed, "
         "and one arriving flight was waved off its landing."),
        ("AMERICAS · PERU",
         "El Niño floods swamp Peru and Ecuador",
         "Rivers burst their banks as a powerful El Niño drenched the region, leaving streets "
         "under waist-high water in Peru."),
    ]
    colw = (CW - 30) // 2
    colx = [MARGIN, MARGIN + colw + 30]
    rows = [items[0:2], items[2:4], items[4:6]]
    for ri, row in enumerate(rows):
        ends = []
        for ci, (tg, head, summ) in enumerate(row):
            ends.append(story(d, colx[ci], y, colw, tg, head, summ, 24, 18))
        y = max(ends) + 7
        if ri < 2:
            d.line([MARGIN, y, W - MARGIN, y], fill=FAINT, width=2)
            y += 8

    # business strip
    d.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=INK)
    y += 13
    tag(d, MARGIN, y, "BUSINESS", RED, size=16)
    bf = font(F_SANS, 19)
    biz = ("Biggest US bank failure since 2024: regulators seized United Fidelity Bank, and "
           "First Citizens Bank took over its 22 branches across four states and the US Virgin Islands.")
    bx = MARGIN + 132
    for line in wrap(d, biz, bf, W - MARGIN - bx):
        d.text((bx, y - 2), line, font=bf, fill=BODY)
        y += int(20 * 1.32)
    y += 12

    foot = "All stories reported on Sunday 29 November 2026 · Sources: AFP, AP, Reuters, Al Jazeera, the BBC and UN News"
    ff = font(F_SANS, 16)
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, y), foot, font=ff, fill=FOOT)

    img.save("entry.png", optimize=True)
    print("wrote entry.png, content ends at y =", y + 22)


if __name__ == "__main__":
    main()
