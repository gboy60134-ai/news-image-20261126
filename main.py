#!/usr/bin/env python3
"""Storm Ledger — sum up Thursday 26 November 2026 in one 1024x1024 image.

Hand-drawn with Pillow: no network, no photos, no copied artwork. Every
pixel is produced by the shapes and text below, from seven stories that
were reported on 26 November 2026. Run: MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette ------------------------------------------------------------
INK = (13, 24, 38)          # page background
PANEL = (18, 35, 58)         # header band
CARD = (22, 40, 63)          # story card
EDGE = (42, 66, 88)          # card border
PAPER = (242, 245, 248)      # headline text
MIST = (185, 199, 214)       # body text
FAINT = (133, 152, 171)      # small print
GOLD = (242, 169, 59)        # header accent


def font(size):
    """A scalable built-in font; falls back gracefully on old Pillow."""
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        for path in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        ):
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()


def bold(draw, xy, text, fnt, fill):
    """Fake-bold: draw the same string twice, one pixel apart."""
    x, y = xy
    draw.text((x, y), text, font=fnt, fill=fill)
    draw.text((x + 1, y), text, font=fnt, fill=fill)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, fill, max_w, spacing=7):
    """Draw a wrapped paragraph; return the y just below it."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def para_bold(draw, xy, text, fnt, fill, max_w, spacing=2):
    """Draw a wrapped paragraph with each line fake-bolded; return y below."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        bold(draw, (x, y), line, fnt, fill)
        y += fnt.size + spacing
    return y


# ---- story data: seven stories of 26 November 2026 ----------------------
LEAD = {
    "tag": "LEAD  |  TRADE WAR",
    "accent": (242, 169, 59),
    "head": "US proposes new tariffs on 14 trading partners",
    "body": ("Washington's trade office proposes fresh duties on goods from China, the EU, "
             "Japan, India and ten more economies over excess factory capacity - a new "
             "escalation of the tariff war, days after a 17% threat aimed at India."),
}

CARDS = [
    {
        "tag": "MARKETS",
        "accent": (228, 87, 75),
        "head": "Nasdaq 100 slides into a bear market",
        "body": ("Hot US core inflation (3.3%) slammed Wall Street. The Nasdaq 100 fell 20% "
                 "below its October peak and about $2 trillion was wiped off US stocks at "
                 "the open before a late recovery."),
        "icon": "bars",
    },
    {
        "tag": "CRYPTO",
        "accent": (247, 147, 26),
        "head": "Bitcoin dives below $58,000, then reclaims $60,000",
        "body": ("A whipsaw day for crypto: BTC crashed to $57,300 on the hot inflation "
                 "print, then bounced. US spot ETF outflows near $5bn for November; "
                 "the Fear & Greed Index reads 11: extreme fear."),
        "icon": "coin",
    },
    {
        "tag": "UKRAINE",
        "accent": (79, 163, 224),
        "head": "Ukraine hits Russian airbase; five jets damaged",
        "body": ("Ukrainian forces struck the Savasleyka airbase, damaging three MiG-31s "
                 "and two Su-34s. Russia hit Kyiv with ballistic missiles; Zelenskyy "
                 "warns a new strike on the power grid is imminent."),
        "icon": "jet",
    },
    {
        "tag": "NORTH KOREA",
        "accent": (199, 125, 255),
        "head": "Kim vows to expand the nuclear arsenal",
        "body": ("Kim Jong Un pledges to grow North Korea's nuclear weapons programme, "
                 "days after outreach from President Trump, a fresh chill over "
                 "Asia-Pacific security."),
        "icon": "atom",
    },
    {
        "tag": "BANGLADESH",
        "accent": (63, 185, 127),
        "head": "Dhaka arrests Hasina aide; garment protests flare",
        "body": ("Police arrest a former aide to Sheikh Hasina days before her planned "
                 "return, as garment workers demanding higher pay are met with tear gas "
                 "and factory shutdowns."),
        "icon": "crowd",
    },
    {
        "tag": "BANGKOK",
        "accent": (255, 122, 69),
        "head": "Blast and fire at Bangkok oil depot",
        "body": ("An explosion at a major oil facility injures nine people, three of them "
                 "critically, sending a cloud of smoke over the city and forcing "
                 "residents to evacuate."),
        "icon": "flame",
    },
]

FOOTER = ("Sources: Reuters | AP | Al Jazeera | NDTV | KuCoin market report | "
          "CoinDesk / CoinTelegraph | Ukrinform  |  All events reported 26 Nov 2026")


# ---- small drawn icons ---------------------------------------------------
def icon(draw, kind, box, accent):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "bars":  # falling market bars
        heights = (34, 26, 18, 10)
        for i, h in enumerate(heights):
            bx = x0 + 4 + i * 13
            draw.rectangle([bx, y1 - 4 - h, bx + 9, y1 - 4], fill=accent)
        draw.line([(x0 + 2, y0 + 8), (x1 - 2, y1 - 26)], fill=PAPER, width=3)
    elif kind == "coin":  # bitcoin-style coin with a B
        draw.ellipse([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=accent)
        draw.ellipse([x0 + 9, y0 + 9, x1 - 9, y1 - 9], outline=(13, 24, 38), width=2)
        bold(draw, (cx - 9, cy - 17), "B", font(30), (13, 24, 38))
    elif kind == "jet":  # delta jet + burst
        draw.polygon([(x0 + 6, y1 - 8), (x1 - 6, cy), (x0 + 6, y0 + 8),
                      (x0 + 16, cy)], fill=accent)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            draw.line([(x1 - 2 + dx * 8, cy + dy * 8), (x1 - 2 + dx * 3, cy + dy * 3)],
                      fill=GOLD, width=2)
    elif kind == "atom":  # radiation trefoil
        draw.ellipse([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=accent, width=3)
        for a in (90, 210, 330):
            draw.pieslice([cx - 16, cy - 16, cx + 16, cy + 16], a - 28, a + 28,
                          fill=accent)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=accent)
    elif kind == "crowd":  # placard above a crowd
        draw.line([(cx, y0 + 26), (cx, y1 - 6)], fill=(242, 245, 248), width=3)
        draw.rectangle([x0 + 6, y0 + 4, x1 - 6, y0 + 26], fill=accent)
        draw.line([(x0 + 10, y0 + 15), (x1 - 10, y0 + 15)], fill=(13, 24, 38), width=3)
        for i, dx in enumerate((-14, 0, 14)):
            draw.ellipse([cx + dx - 6, y1 - 16, cx + dx + 6, y1 - 4], fill=PAPER)
    elif kind == "flame":  # flame teardrop
        draw.polygon([(cx, y0 + 2), (cx + 15, cy - 2), (cx + 12, y1 - 10),
                      (cx - 12, y1 - 10), (cx - 15, cy - 2)], fill=accent)
        draw.ellipse([cx - 7, cy - 2, cx + 7, y1 - 12], fill=(255, 214, 64))
    elif kind == "tariff":  # rising wall of tariff bars
        heights = (12, 20, 28, 38, 48)
        for i, h in enumerate(heights):
            bx = x0 + 6 + i * 15
            draw.rectangle([bx, y1 - 6 - h, bx + 11, y1 - 6], fill=accent)
        bold(draw, (x1 - 34, y0 + 2), "%", font(34), PAPER)


# ---- layout --------------------------------------------------------------
def draw_image():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)

    # faint background grid
    for gx in range(0, W, 64):
        d.line([(gx, 0), (gx, H)], fill=(17, 32, 50), width=1)
    for gy in range(0, H, 64):
        d.line([(0, gy), (W, gy)], fill=(17, 32, 50), width=1)

    # header band
    d.rectangle([0, 0, W, 148], fill=PANEL)
    d.rectangle([0, 148, W, 152], fill=GOLD)
    d.text((24, 20), "T H E   W O R L D   I N   O N E   I M A G E", font=font(22),
           fill=GOLD)
    bold(d, (24, 52), "THURSDAY 26 NOVEMBER 2026", font(52), PAPER)
    d.text((24, 116), "Seven stories that defined the day  |  tariffs, a market rout, "
           "Bitcoin's whipsaw, war and nuclear vows", font=font(20), fill=MIST)

    # lead story card
    lx, ly, lw, lh = 24, 168, 976, 168
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=12, fill=CARD,
                        outline=EDGE, width=2)
    d.rectangle([lx, ly + 12, lx + 7, ly + lh - 12], fill=LEAD["accent"])
    d.text((lx + 24, ly + 14), LEAD["tag"], font=font(19),
           fill=LEAD["accent"])
    bold(d, (lx + 24, ly + 40), LEAD["head"], font(30), PAPER)
    para(d, (lx + 24, ly + 84), LEAD["body"], font(20), MIST, lw - 190, spacing=6)
    icon(d, "tariff", (lx + lw - 118, ly + 44, lx + lw - 24, ly + 138),
         LEAD["accent"])

    # six story cards, 2 columns x 3 rows
    cw, ch, gap = 476, 181, 24
    for i, card in enumerate(CARDS):
        cx = 24 + (i % 2) * (cw + gap)
        cy = 352 + (i // 2) * (ch + 14)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=12, fill=CARD,
                            outline=EDGE, width=2)
        d.rectangle([cx, cy + 12, cx + 7, cy + ch - 12], fill=card["accent"])
        d.text((cx + 22, cy + 12), f"{i + 2}.  {card['tag']}", font=font(18),
               fill=card["accent"])
        icon(d, card["icon"], (cx + cw - 66, cy + 12, cx + cw - 14, cy + 64),
             card["accent"])
        para_bold(d, (cx + 22, cy + 38), card["head"], font(24), PAPER, cw - 100)
        para(d, (cx + 22, cy + 92), card["body"], font(18), MIST, cw - 44,
             spacing=5)

    # footer
    d.line([(24, 936), (1000, 936)], fill=EDGE, width=2)
    d.text((24, 952), FOOTER, font=font(15), fill=FAINT)
    bold(d, (24, 980), "ONE DAY  |  SEVEN STORIES  |  26 NOVEMBER 2026",
         font(18), FAINT)
    return img


def main():
    img = draw_image()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG")
    # keep a copy beside the program for humans and the README preview
    img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "entry.png"), format="PNG")
    print(f"wrote {path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
