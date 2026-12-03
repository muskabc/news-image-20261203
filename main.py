# Front page for Thursday 3 December 2026, drawn with stdlib only.
# Renders a 1024x1024 RGB framebuffer and writes a deterministic PNG.
import os
import struct
import zlib

SIZE = 1024
buf = bytearray(SIZE * SIZE * 3)

def put(x, y, rgb):
    if 0 <= x < SIZE and 0 <= y < SIZE:
        o = (y * SIZE + x) * 3
        buf[o] = rgb[0]
        buf[o + 1] = rgb[1]
        buf[o + 2] = rgb[2]

def fill(x0, y0, x1, y1, rgb):
    xa = max(0, x0)
    xb = min(SIZE, x1)
    for yy in range(max(0, y0), min(SIZE, y1)):
        base = yy * SIZE * 3
        for xx in range(xa, xb):
            o = base + xx * 3
            buf[o] = rgb[0]
            buf[o + 1] = rgb[1]
            buf[o + 2] = rgb[2]

def border(x0, y0, x1, y1, rgb, thick=2):
    fill(x0, y0, x1, y0 + thick, rgb)
    fill(x0, y1 - thick, x1, y1, rgb)
    fill(x0, y0, x0 + thick, y1, rgb)
    fill(x1 - thick, y0, x1, y1, rgb)

def circle(cx, cy, rad, rgb):
    for yy in range(cy - rad, cy + rad + 1):
        for xx in range(cx - rad, cx + rad + 1):
            dx = xx - cx
            dy = yy - cy
            if dx * dx + dy * dy <= rad * rad:
                put(xx, yy, rgb)

def stroke(x0, y0, x1, y1, rgb, thick=2):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(steps + 1):
        xx = x0 + (x1 - x0) * k // steps
        yy = y0 + (y1 - y0) * k // steps
        fill(xx - thick // 2, yy - thick // 2, xx - thick // 2 + thick, yy - thick // 2 + thick, rgb)

# 5 wide, 7 tall glyphs as text rows; '#' is ink.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
}

def draw_text(x, y, s, rgb, scale=2, gap=1):
    cur = x
    for ch in s.upper():
        glyph = GLYPHS.get(ch, GLYPHS[" "])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "#":
                    fill(cur + c * scale, y + r * scale, cur + (c + 1) * scale, y + (r + 1) * scale, rgb)
        cur += (5 + gap) * scale
    return cur

def measure(s, scale=2, gap=1):
    if not s:
        return 0
    return len(s) * (5 + gap) * scale - gap * scale

def wrap_words(s, limit):
    out = []
    line = ""
    for w in s.split():
        trial = w if not line else line + " " + w
        if len(trial) > limit and line:
            out.append(line)
            line = w
        else:
            line = trial
    if line:
        out.append(line)
    return out

BG = (251, 247, 238)
INK2 = (30, 28, 26)
CRIMSON = (176, 32, 32)
NAVY = (28, 66, 138)
FOREST = (26, 118, 68)
AMBER = (192, 132, 18)
SLATE = (108, 102, 94)
AQUA = (14, 118, 118)
WHITE = (255, 255, 255)
CREAM = (222, 216, 202)

def card(x, y, w, h, tag, tag_rgb, headline, body, stat, icon_fn):
    border(x, y, x + w, y + h, INK2, 2)
    fill(x + 2, y + 2, x + w - 2, y + 30, tag_rgb)
    draw_text(x + 10, y + 8, tag, WHITE, 2)
    yy = y + 42
    for ln in wrap_words(headline, 24):
        draw_text(x + 10, yy, ln, INK2, 3)
        yy += 26
    yy += 2
    for ln in wrap_words(body, 31):
        draw_text(x + 10, yy, ln, INK2, 2)
        yy += 18
    fill(x + 10, y + h - 34, x + w - 10, y + h - 31, tag_rgb)
    draw_text(x + 10, y + h - 24, stat, tag_rgb, 2)
    icon_fn(x + w - 70, y + h - 98)

def icon_train(cx, cy):
    border(cx, cy + 2, cx + 84, cy + 52, CRIMSON, 4)
    fill(cx + 8, cy + 10, cx + 30, cy + 28, NAVY)
    fill(cx + 36, cy + 10, cx + 58, cy + 28, NAVY)
    fill(cx + 64, cy + 10, cx + 76, cy + 28, NAVY)
    circle(cx + 20, cy + 62, 8, INK2)
    circle(cx + 64, cy + 62, 8, INK2)
    stroke(cx - 6, cy + 72, cx + 90, cy + 72, SLATE, 4)

def icon_chart(cx, cy):
    border(cx, cy, cx + 56, cy + 52, NAVY, 3)
    stroke(cx + 8, cy + 42, cx + 20, cy + 30, FOREST, 3)
    stroke(cx + 20, cy + 30, cx + 30, cy + 34, FOREST, 3)
    stroke(cx + 30, cy + 34, cx + 48, cy + 12, FOREST, 3)
    circle(cx + 48, cy + 12, 4, AMBER)

def icon_vote(cx, cy):
    border(cx, cy + 8, cx + 56, cy + 48, FOREST, 3)
    fill(cx + 18, cy - 18, cx + 38, cy + 12, AMBER)
    stroke(cx + 22, cy - 10, cx + 28, cy - 2, INK2, 3)
    stroke(cx + 28, cy - 2, cx + 36, cy - 12, INK2, 3)

def icon_tent(cx, cy):
    stroke(cx + 4, cy + 48, cx + 28, cy + 8, AQUA, 3)
    stroke(cx + 28, cy + 8, cx + 52, cy + 48, AQUA, 3)
    stroke(cx + 4, cy + 48, cx + 52, cy + 48, AQUA, 3)
    stroke(cx + 28, cy + 8, cx + 28, cy + 48, AQUA, 2)
    fill(cx, cy + 50, cx + 56, cy + 54, NAVY)

def icon_star(cx, cy):
    circle(cx + 28, cy + 26, 5, AMBER)
    stroke(cx + 28, cy + 4, cx + 28, cy + 48, AMBER, 2)
    stroke(cx + 6, cy + 26, cx + 50, cy + 26, AMBER, 2)
    stroke(cx + 13, cy + 11, cx + 43, cy + 41, AMBER, 2)
    stroke(cx + 43, cy + 11, cx + 13, cy + 41, AMBER, 2)
    circle(cx + 28, cy + 26, 10, NAVY)

def render():
    fill(0, 0, SIZE, SIZE, BG)
    border(14, 14, SIZE - 14, SIZE - 14, INK2, 3)
    mast = "THE WORLD TODAY"
    draw_text((SIZE - measure(mast, 7)) // 2, 36, mast, INK2, 7)
    fill(40, 108, SIZE - 40, 111, INK2)
    dateline = "THURSDAY 3 DECEMBER 2026"
    draw_text((SIZE - measure(dateline, 4)) // 2, 122, dateline, CRIMSON, 4)
    fill(40, 160, SIZE - 40, 163, INK2)
    hx, hy, hw, hh = 40, 182, SIZE - 80, 254
    border(hx, hy, hx + hw, hy + hh, CRIMSON, 3)
    fill(hx + 3, hy + 3, hx + hw - 3, hy + 36, CRIMSON)
    draw_text(hx + 14, hy + 10, "TOP STORY - ASIA DIPLOMACY", WHITE, 3)
    yy = hy + 54
    for ln in wrap_words("KIM JONG UN FIRST STATE VISIT TO CHINA", 34):
        draw_text(hx + 14, yy, ln, INK2, 4)
        yy += 38
    yy += 4
    lead = ("Arrived Beijing Dec 1 by train with 21-gun salute. "
            "Talks with Xi Jinping, tea on Dec 2. First state "
            "visit in 44 years, his 7th trip to China.")
    for ln in wrap_words(lead, 62):
        draw_text(hx + 14, yy, ln, INK2, 2)
        yy += 19
    icon_train(hx + hw - 150, hy + hh - 118)
    bx, by, bw = hx + 14, hy + hh - 52, 620
    fill(bx, by, bx + bw, by + 16, CREAM)
    fill(bx, by, bx + bw * 44 // 50, by + 16, CRIMSON)
    draw_text(bx, by + 24, "44 YEARS - 7TH TRIP - 21-GUN SALUTE", CRIMSON, 2)
    gx, gy, gw, gh, gap = 40, 452, (SIZE - 80 - 16) // 2, 246, 16
    card(gx, gy, gw, gh, "OBITUARY - FINANCE", NAVY,
         "BUFFETT DIES AT 96",
         "Berkshire announced Dec 1 he died "
         "peacefully in Omaha. Chairman "
         "emeritus, about $160B fortune.",
         "AGE 96 - BERKSHIRE $1.2T", icon_chart)
    card(gx + gw + gap, gy, gw, gh, "INDIA - PARLIAMENT", FOREST,
         "LOK SABHA PASSES WOMEN QUOTA BILLS",
         "Passed Dec 1 by 363 to 166. Seats "
         "550 to 850, 33% for women, "
         "+50% seats, aimed at 2029.",
         "363-166 - 550 TO 850 SEATS", icon_vote)
    card(gx, gy + gh + gap, gw, gh, "GAZA - WINTER STORM", AQUA,
         "STORM FLOODS TENT CAMPS",
         "Storm flooded 20,000+ tents. "
         "2,000 buildings at risk. Doctors "
         "warn of meningitis spread.",
         "20,000 TENTS - 2,000 AT RISK", icon_tent)
    card(gx + gw + gap, gy + gh + gap, gw, gh, "SCIENCE - SPACE", AMBER,
         "GAIA DATA RELEASE 4",
         "Released Dec 2 with 400+ TB of new data, about "
         "1.5 trillion observations of billions of stars "
         "mapping the Milky Way.",
         "400+ TB - 1.5 TRILLION OBS", icon_star)
    fill(40, SIZE - 56, SIZE - 40, SIZE - 53, INK2)
    foot = "FIVE STORIES - ONE DAY - THURSDAY 3 DECEMBER 2026"
    draw_text((SIZE - measure(foot, 2)) // 2, SIZE - 44, foot, SLATE, 2)
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    emit_png(out)

def emit_png(path):
    rows = bytearray()
    for yy in range(SIZE):
        rows.append(0)
        rows += buf[yy * SIZE * 3:(yy + 1) * SIZE * 3]
    def chunk(kind, payload):
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)

if __name__ == "__main__":
    render()
