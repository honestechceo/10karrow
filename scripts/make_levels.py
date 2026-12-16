#!/usr/bin/env python3
"""Picks the best layout for every word and writes web/levels.js, trimmed so all levels add up to exactly 10,000 arrows.
Needs playwright. Every level is checked with a separate solver."""
import base64, json, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(ROOT / "scripts/masks.json"))
def pack(b):
    o = bytearray((len(b) + 7) // 8)
    for i, c in enumerate(b): o[i >> 3] |= (c == "1") << (i & 7)
    return base64.b64encode(bytes(o)).decode()
L = [[l["c"], l["word"], l["w"], l["h"], pack(l["bits"]), 1, 0, 0] for l in d["levels"]]
def write(): (ROOT / "web/levels.js").write_text("// made by scripts/make_levels.py: [chapter, word, width, height, letter grid, seed, arrows trimmed, arrows]\nwindow.LEVELS=" + json.dumps({"chapters": d["chapters"], "levels": L}, separators=(",", ":")).replace('],[', '],\n[') + ";\n")
write()
JS = '''([tries,cuts])=>{const G=arrowGame,DX=[1,-1,0,0],DY=[0,0,1,-1];
 const solve=T=>{const f=T.F[0];let al=new Set(T.A.map(a=>a.id)),rounds=0,free=0;for(;;){const go=[...al].filter(i=>{const a=T.A[i];let [x,y]=a.p[a.p.length-1];for(;;){x+=DX[a.d];y+=DY[a.d];if(x<0||y<0||x>=f.gw||y>=f.gh)return true;if(f.g[y*f.gw+x]>=0)return false}});
  if(!rounds)free=go.length;if(!go.length)break;rounds++;for(const i of go){al.delete(i);for(const [x,y] of T.A[i].p)f.g[y*f.gw+x]=-1}}return{stuck:al.size,rounds,free}};
 return G.LV.levels.map((l,i)=>{let best=null;for(let s=1;s<=tries;s++){const seed=tries>1?i*1000+s:l[5],T=G.buildWord(i,seed,cuts?l[6]:0),q=solve(T);if(q.stuck)return{stuck:q.stuck,i,seed};
  const score=T.holes*3+q.free/T.N*40-q.rounds*.6;if(!best||score<best.score)best={score,seed,n:T.N,holes:T.holes,letters:T.L.length,...q}}return best})}'''
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"])
    g = b.new_page(); url = (ROOT / "web/index.html").as_uri(); g.goto(url); g.wait_for_timeout(500)
    r = g.evaluate(JS, [60, False]); assert not any(x["stuck"] for x in r), r
    total = sum(x["n"] for x in r); extra = total - 10000; print("before trimming:", total)
    assert extra >= 0, "not enough arrows: raise the letter heights in make_masks.py"
    n = [x["n"] for x in r]; cut = [int(extra * v / total) for v in n]
    for i in sorted(range(len(n)), key=lambda i: -n[i])[: extra - sum(cut)]: cut[i] += 1
    for l, x, c in zip(L, r, cut): l[5], l[6], l[7] = x["seed"], c, x["n"] - c
    write(); g.goto(url); g.wait_for_timeout(500); r = g.evaluate(JS, [1, True])
    for l, x in zip(L, r):
        assert x["stuck"] == 0 and x["n"] == l[7] and x["letters"] == len(l[1].replace("/", "")), (l[1], x)
        print(f'{l[1]:15} {x["n"]:4} arrows  open at start {x["free"]:3}  rounds {x["rounds"]:2}  holes {x["holes"]}  trimmed {l[6]}')
    print("total", sum(l[7] for l in L)); b.close()
