#!/usr/bin/env python3
"""Turns the word list below into letter grids: scripts/masks.json. Then run scripts/make_levels.py.
A "/" starts a new row. Letters come from web/ArchivoBlack-Regular.ttf."""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = str(ROOT / "web/ArchivoBlack-Regular.ttf")
CHAPTERS = [
 ("First words", "#35b6ff", "GO HI UP YES WOW FUN SKY ICE ZAP BOOM"),
 ("Animals", "#ff8a3c", "CAT DOG OWL FOX BEAR LION WOLF FROG SHARK TIGER"),
 ("Food", "#ff6fa5", "PIE TACO CAKE PIZZA MANGO SUSHI DONUT PAN/CAKE POP/CORN MILK/SHAKE"),
 ("Garage", "#ffc414", "OIL BOLT GEAR TIRE BRAKE MOTOR TURBO TOOL/BOX WHEEL/NUT SPARK/PLUG"),
 ("Space", "#b392ff", "MOON MARS ORBIT COMET ALIEN SPACE/SHIP STAR/DUST MOON/WALK TELE/SCOPE ASTRO/NAUT"),
 ("Big words", "#3ddc84", "RAIN/BOW SNOW/FLAKE FIRE/WORK BLACK/BIRD LIGHT/HOUSE WATER/FALL DRAGON/FLY EARTH/QUAKE ADVEN/TURE TEN/THOU/SAND"),
]
GAP, ROWGAP, SS = 2, 3, 16
def glyph(ch, H):
    size = 100
    f = ImageFont.truetype(FONT, size)
    b = f.getbbox("H"); size = round(size * H * SS / (b[3] - b[1])); f = ImageFont.truetype(FONT, size)
    cap = f.getbbox("H"); l, t, r, bt = f.getbbox(ch)
    w = max(1, round((r - l) / SS))
    im = Image.new("L", (r - l, cap[3] - cap[1])); ImageDraw.Draw(im).text((-l, -cap[1]), ch, font=f, fill=255)
    im = im.resize((w, H), Image.BOX)
    return [[im.getpixel((x, y)) > 118 for x in range(w)] for y in range(H)]
def height(c, i, word):
    rows = word.split("/"); longest = max(map(len, rows))
    H = [12, 14, 16, 17, 18, 18][c] + i // 4 + (1 if len(rows) > 1 else 0)
    return min(H, {2: 18, 3: 20, 4: 18, 5: 16, 6: 14}[longest])
def level(word, H):
    rows = [[glyph(ch, H) for ch in r] for r in word.split("/")]
    ws = [sum(len(g[0]) for g in r) + GAP * (len(r) - 1) for r in rows]; W = max(ws)
    grid = []
    for k, r in enumerate(rows):
        if k: grid += [[0] * W for _ in range(ROWGAP)]
        lines = [[0] * W for _ in range(H)]; x = (W - ws[k]) // 2
        for g in r:
            for y in range(H):
                for i, v in enumerate(g[y]): lines[y][x + i] = int(v)
            x += len(g[0]) + GAP
        grid += lines
    return W, len(grid), "".join(str(v) for l in grid for v in l)
out = []
for c, (name, color, words) in enumerate(CHAPTERS):
    for i, word in enumerate(words.split()):
        H = height(c, i, word); w, h, bits = level(word, H)
        out.append({"c": c, "word": word, "H": H, "w": w, "h": h, "bits": bits})
if __name__ == "__main__":
    json.dump({"chapters": [[n, c] for n, c, _ in CHAPTERS], "levels": out}, open(ROOT / "scripts/masks.json", "w"))
    print(len(out), "levels, cells", sum(l["bits"].count("1") for l in out), "widest", max(l["w"] for l in out))
