#!/usr/bin/env python3
"""Deterministic one-image summary of the day's world news.

Renders the stories below to entry.png (1024x1024) in the directory
named by MAKEFUN_OUTPUT_DIR (default: ./output).

Pure standard library: the PNG is encoded by hand (zlib-compressed
scanlines) and the text is drawn with a small 5x7 bitmap font embedded
below, so the script needs nothing installed. No network, no clock,
no randomness: running it twice produces byte-identical output.
"""
import os
import struct
import zlib

DATE_LABEL = "6 DECEMBER 2026"
DAY_LABEL = "SUNDAY"

STORIES = [
    ("Five tankers burn in Strait of Hormuz",
     "Iran says five oil tankers caught fire and exploded east of the "
     "strait while transferring crude between vessels."),
    ("Israel seeks urgent UN meeting on Syria",
     "Israel asks the UN Security Council to meet early next week on "
     "Syria, citing security concerns on the border."),
    ("Zaporizhzhia nuclear plant back on grid",
     "The IAEA confirms Ukraine's Zaporizhzhia plant is reconnected to "
     "the grid after repairs to a power line."),
    ("Australia warns of bushfires in 40C heat",
     "Much of Australia faces a severe heatwave, with inland "
     "temperatures forecast above 40 degrees Celsius."),
    ("Bitcoin falls below $42,000",
     "Bitcoin drops under $42,000 for the first time in three years as "
     "crypto markets keep sliding."),
    ("Tunnel fire kills 26 in China",
     "A blaze in an expressway tunnel in eastern China kills 26 people, "
     "the world's deadliest road tunnel fire."),
    ("US executes Hasan by firing squad",
     "Ex-Army Major Nidal Hasan is executed by firing squad at Fort "
     "Hood, the first US military execution of its kind since WWII."),
    ("China tested space missile interception",
     "Reuters reports China used an orbiting satellite in late October "
     "to try to intercept a ground-launched missile."),
    ("Nvidia delays filing over control lapses",
     "Nvidia delays its quarterly SEC filing, citing significant "
     "internal control weaknesses, and reviews Taiwan shipments."),
    ("UK spy chief: 600,000 Russians killed",
     "Britain's spy chief says more than 600,000 Russian troops have "
     "been killed in the war in Ukraine."),
]

SOURCES = "Sources: Reuters, AP, AFP, IAEA, BBC"
TAGLINE = "One image. Ten stories. The day, at a glance."

W, H = 1024, 1024
BG = (13, 22, 38)        # deep navy
PANEL = (19, 32, 54)     # card navy
GOLD = (212, 175, 55)
WHITE = (245, 247, 250)
MUTED = (176, 190, 208)
LINE = (46, 64, 92)

# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels ('#' = ink).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ";": (".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", "#....", "#...."),
}


def new_canvas():
    return bytearray(bytes(BG) * (W * H))


def rect(px, x, y, w, h, color):
    """Fill a solid rectangle, clipped to the canvas."""
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        off = (yy * W + x0) * 3
        px[off:off + len(row)] = row


def rect_outline(px, x, y, w, h, color):
    """Draw a 1px border around a rectangle."""
    rect(px, x, y, w, 1, color)
    rect(px, x, y + h - 1, w, 1, color)
    rect(px, x, y, 1, h, color)
    rect(px, x + w - 1, y, 1, h, color)


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    rect(px, cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(text, scale, max_w):
    """Word-wrap text to lines whose pixel width fits max_w."""
    max_chars = max(1, (max_w + scale) // (6 * scale))
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render():
    px = new_canvas()
    mx = 56  # margin

    # Header
    draw_text(px, mx, 40, "THE WORLD IN ONE IMAGE", 3, GOLD)
    draw_text(px, mx, 74, DATE_LABEL, 8, WHITE)
    day_w = text_width(DAY_LABEL, 3)
    draw_text(px, W - mx - day_w, 46, DAY_LABEL, 3, MUTED)
    rect(px, mx, 170, W - 2 * mx, 3, GOLD)

    # Story cards
    y = 190
    card_h, gap = 68, 8
    tx = mx + 64
    tw = W - mx - tx - 20
    for i, (headline, summary) in enumerate(STORIES, 1):
        rect(px, mx, y, W - 2 * mx, card_h, PANEL)
        rect_outline(px, mx, y, W - 2 * mx, card_h, LINE)
        num_scale = 4 if i < 10 else 3
        draw_text(px, mx + 18, y + 20, str(i), num_scale, GOLD)
        draw_text(px, tx, y + 8, headline, 3, WHITE)
        ly = y + 36
        for line in wrap(summary, 2, tw)[:2]:
            draw_text(px, tx, ly, line, 2, MUTED)
            ly += 17
        y += card_h + gap

    # Footer
    rect(px, mx, y + 2, W - 2 * mx, 1, LINE)
    draw_text(px, mx, y + 14, SOURCES, 2, MUTED)
    draw_text(px, mx, y + 36, TAGLINE, 2, MUTED)
    return px


def encode_png(px):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += px[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png(render()))
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
