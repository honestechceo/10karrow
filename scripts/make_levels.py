#!/usr/bin/env python3
"""Reads scripts/words.txt and writes web/levels.js. Needs Pillow and playwright.
The phone rebuilds each puzzle from its word, letter height and seed, so a level is only a few bytes.
Levels already in web/levels.js keep their exact layout (people have saved games on them); only new words get new layouts.
Every level is played through by a separate solver before it is written."""
import base64, json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, FONT = ROOT / "web/levels.js", str(ROOT / "web/ArchivoBlack-Regular.ttf")
COLORS = ["#35b6ff", "#ff8a3c", "#ff6fa5", "#ffc414", "#b392ff", "#3ddc84", "#2fd9d0", "#ff9e8a"]
PACK, GAP, SS, WIDE = 20, 2, 16, 88

def glyph(ch, H):
    f = ImageFont.truetype(FONT, 100); b = f.getbbox("H")
    f = ImageFont.truetype(FONT, round(100 * H * SS / (b[3] - b[1]))); cap = f.getbbox("H"); l, t, r, _ = f.getbbox(ch)
    w = max(1, round((r - l) / SS)); im = Image.new("L", (r - l, cap[3] - cap[1]))
    ImageDraw.Draw(im).text((-l, -cap[1]), ch, font=f, fill=255); im = im.resize((w, H), Image.BOX)
    o = bytearray((w * H + 7) // 8)
    for i in range(w * H):
        if im.getpixel((i % w, i // w)) > 118: o[i >> 3] |= 1 << (i & 7)
    return w, base64.b64encode(bytes(o)).decode().rstrip("=")
_g = {}
def G(ch, H):
    if (ch, H) not in _g: _g[ch, H] = glyph(ch, H)
    return _g[ch, H]
width = lambda word, H: max(sum(G(c, H)[0] for c in r) + GAP * (len(r) - 1) for r in word.split("/"))

old = {}
if OUT.exists():
    for w, H, seed, cut, n in json.loads(re.sub(r"^[^{]*", "", OUT.read_text()).rstrip(" ;\n"))["levels"]: old[w.replace("/", "")] = (w, H, seed, cut, n)
chapters, levels = [], []
packs = [[x.strip() for x in l.split("|")] for l in (ROOT / "scripts/words.txt").read_text().split("\n") if "|" in l and l[0] != "#"]
for c, (name, color, words) in enumerate(packs):
    words = words.split(); rows = []
    if words[0].replace("/", "") in old:   # released pack: same words, same order
        rows = [list(r) for k, r in old.items() if k in {w.replace("/", "") for w in words}]
    else:
        for w in words[:]:
            if max(map(len, w.split("/"))) > 7: words.remove(w)
        # short words first; each pack grows from bite-size to big
        words = sorted(words, key=lambda w: (len(w.replace("/", "")), w.count("/")))
        while len(words) > PACK: words.pop(len(words) // 2)
        for i, w in enumerate(words):
            H = 13 + round(4 * i / len(words)) + (c % 3 == 2) + (c > 30)
            while H > 12 and width(w, H) > WIDE: H -= 1
            rows.append([w, H, 0, 0, 0])
    chapters.append([name, color or COLORS[c % len(COLORS)], len(rows)]); levels += rows
heights = {}
for w, H, *_ in levels:
    for ch in w.replace("/", ""): heights.setdefault(H, {})[ch] = list(G(ch, H))
def write():
    d = {"chapters": chapters, "glyphs": heights, "levels": levels}
    OUT.write_text("// made by scripts/make_levels.py. levels: [word, letter height, seed, arrows trimmed, arrows]\nwindow.LEVELS=" + json.dumps(d, separators=(",", ":")).replace('],["', '],\n["') + ";\n")
write()
JS = '''([from,to,tries])=>{const G=arrowGame,DX=[1,-1,0,0],DY=[0,0,1,-1];
 const solve=T=>{const f=T.F[0],al=new Set(T.A.map(a=>a.id));let rounds=0,free=0;for(;;){const go=[...al].filter(i=>{const a=T.A[i];let [x,y]=a.p[a.p.length-1];for(;;){x+=DX[a.d];y+=DY[a.d];if(x<0||y<0||x>=f.gw||y>=f.gh)return true;if(f.g[y*f.gw+x]>=0)return false}});
  if(!rounds)free=go.length;if(!go.length)break;rounds++;for(const i of go){al.delete(i);for(const [x,y] of T.A[i].p)f.g[y*f.gw+x]=-1}}return{stuck:al.size,rounds,free}};
 const out=[];for(let i=from;i<to;i++){const l=G.LV.levels[i];let best=null;for(let s=1;s<=(l.seed?1:tries);s++){const T=G.buildWord(i,l.seed||i*100+s),q=solve(T);
  const score=q.stuck*1e6+T.holes*3+q.free/T.N*60-q.rounds*.6;if(!best||score<best.score)best={score,seed:T.seed,n:T.N,holes:T.holes,letters:T.L.length,w:T.w,...q}}out.push(best)}return out}'''
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"])
    url = (ROOT / "web/index.html").as_uri()
    def run(tries):
        g = b.new_page(); g.goto(url); g.wait_for_timeout(800); r = []
        for i in range(0, len(levels), 60): r += g.evaluate(JS, [i, min(i + 60, len(levels)), tries])
        g.close(); return r
    for l, x in zip(levels, run(12)):
        assert not x["stuck"], (l, x)
        if l[2]: assert l[4] == x["n"], ("a released level changed", l, x)
        l[2], l[4] = x["seed"], x["n"]
    write(); r = run(1)
    for l, x in zip(levels, r):
        assert not x["stuck"] and x["n"] == l[4] and x["letters"] == len(l[0].replace("/", "")), (l, x)
    n = [l[4] for l in levels]
    print(len(levels), "levels,", len(chapters), "packs, all beatable.", sum(n), "arrows; per level", min(n), "to", max(n), "| widest", max(x["w"] for x in r), "| open at start", round(100 * sum(x["free"] for x in r) / sum(n)), "% | holes", sum(x["holes"] for x in r), "| file", OUT.stat().st_size // 1024, "KB")
    b.close()
