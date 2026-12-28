# Makes web/shapes.js: the outlines for the Shapes route. Each one is drawn here in a 100x100 box
# (black fills, white cuts), turned into a grid of cells the way the letters are, and stored as bits.
# Never change a released shape, its size or its seed: saves rebuild from them. New ones go at the end.
import json,sys,base64,subprocess,time
from playwright.sync_api import sync_playwright
C='fill="#fff"'
def rot(a,body,cx=50,cy=50):return f'<g transform="rotate({a} {cx} {cy})">{body}</g>'
S={
'Heart':'<path d="M50 92 L11 52 A21 21 0 0 1 50 24 A21 21 0 0 1 89 52 Z"/>',
'Socket':'<rect x="24" y="8" width="52" height="58" rx="7"/><rect x="31" y="60" width="38" height="32" rx="5"/><rect x="40" y="18" width="20" height="16" rx="2" '+C+'/>',
'Fish':'<ellipse cx="44" cy="50" rx="34" ry="23"/><polygon points="70,50 97,26 97,74"/><circle cx="26" cy="44" r="5" '+C+'/>',
'Gift':'<rect x="12" y="42" width="76" height="50" rx="3"/><rect x="7" y="30" width="86" height="15" rx="3"/><ellipse cx="36" cy="22" rx="15" ry="10" transform="rotate(-20 36 22)"/><ellipse cx="64" cy="22" rx="15" ry="10" transform="rotate(20 64 22)"/>',
'Star':'<polygon points="50,4 61.8,38 97.6,38.5 69,60 79.4,94.5 50,74 20.6,94.5 31,60 2.4,38.5 38.2,38"/>',
'Battery':'<rect x="6" y="28" width="88" height="62" rx="6"/><rect x="16" y="16" width="18" height="14" rx="2"/><rect x="66" y="16" width="18" height="14" rx="2"/><rect x="22" y="52" width="22" height="9" '+C+'/><rect x="28.5" y="45.5" width="9" height="22" '+C+'/><rect x="58" y="52" width="22" height="9" '+C+'/>',
'Egg':'<path d="M50 4 C76 4 90 44 90 62 C90 84 72 96 50 96 C28 96 10 84 10 62 C10 44 24 4 50 4Z"/>',
'Lightning':'<polygon points="60,2 16,56 44,56 32,98 84,38 56,38 70,2"/>',
'Cat':'<ellipse cx="46" cy="70" rx="28" ry="26"/><circle cx="46" cy="34" r="19"/><polygon points="28,26 30,4 44,18"/><polygon points="48,18 62,4 64,26"/><path d="M70 88 C92 86 96 66 86 50" stroke="#000" stroke-width="10" fill="none" stroke-linecap="round"/>',
'Tire':'<circle cx="50" cy="50" r="46"/><circle cx="50" cy="50" r="19" '+C+'/>'+''.join(rot(i*30,f'<rect x="46" y="2" width="8" height="7" {C}/>') for i in range(12)),
'Pumpkin':'<ellipse cx="32" cy="60" rx="24" ry="30"/><ellipse cx="68" cy="60" rx="24" ry="30"/><ellipse cx="50" cy="60" rx="24" ry="32"/><rect x="44" y="12" width="12" height="20" rx="3"/><polygon points="30,52 40,44 42,58" '+C+'/><polygon points="70,52 60,44 58,58" '+C+'/><path d="M30 70 L40 76 L50 70 L60 76 L70 70 L66 82 L34 82Z" '+C+'/>',
'Diamond':'<polygon points="22,32 36,12 64,12 78,32 50,90"/><polygon points="6,32 22,32 50,90"/><polygon points="94,32 78,32 50,90"/>',
'Car':'<rect x="3" y="44" width="94" height="28" rx="11"/><polygon points="22,48 34,22 66,22 82,48"/><circle cx="26" cy="74" r="14"/><circle cx="74" cy="74" r="14"/><polygon points="31,44 39,28 48,28 48,44" '+C+'/><polygon points="53,44 53,28 63,28 73,44" '+C+'/>',
'Bird':'<ellipse cx="46" cy="60" rx="31" ry="21"/><circle cx="72" cy="38" r="15"/><polygon points="84,32 99,40 84,46"/><polygon points="22,56 2,42 6,70"/>',
'Tree':'<polygon points="50,2 76,34 62,34 84,60 68,60 94,86 6,86 32,60 16,60 38,34 24,34"/><rect x="41" y="84" width="18" height="14"/>',
'Piston':'<rect x="16" y="4" width="68" height="40" rx="8"/><rect x="41" y="40" width="18" height="40"/><circle cx="50" cy="80" r="17"/><circle cx="50" cy="80" r="7" '+C+'/>',
'Moon':'<circle cx="48" cy="50" r="44"/><circle cx="68" cy="38" r="36" '+C+'/>',
'Turtle':'<path d="M14 64 A36 34 0 0 1 86 64 Z"/><circle cx="90" cy="60" r="9"/><rect x="20" y="58" width="16" height="22" rx="6"/><rect x="64" y="58" width="16" height="22" rx="6"/><polygon points="16,58 2,66 16,66"/>',
'Bell':'<path d="M18 80 C22 40 28 18 50 18 C72 18 78 40 82 80 Z"/><rect x="8" y="74" width="84" height="12" rx="6"/><circle cx="50" cy="91" r="8"/><circle cx="50" cy="12" r="9"/><circle cx="50" cy="12" r="4" '+C+'/>',
'Toolbox':'<rect x="6" y="40" width="88" height="52" rx="6"/><rect x="3" y="30" width="94" height="16" rx="4"/><rect x="28" y="10" width="44" height="10" rx="4"/><rect x="28" y="10" width="10" height="24"/><rect x="62" y="10" width="10" height="24"/><rect x="42" y="54" width="16" height="12" rx="2" '+C+'/>',
'Crown':'<polygon points="6,84 6,26 30,50 50,16 70,50 94,26 94,84"/><circle cx="6" cy="24" r="7"/><circle cx="94" cy="24" r="7"/><circle cx="50" cy="14" r="7"/><circle cx="50" cy="66" r="7" '+C+'/>',
'Rabbit':'<ellipse cx="50" cy="72" rx="26" ry="24"/><circle cx="50" cy="40" r="16"/><ellipse cx="41" cy="16" rx="7" ry="18" transform="rotate(-10 41 16)"/><ellipse cx="59" cy="16" rx="7" ry="18" transform="rotate(10 59 16)"/><circle cx="78" cy="78" r="9"/>',
'Snowman':'<circle cx="50" cy="76" r="22"/><circle cx="50" cy="44" r="16"/><circle cx="50" cy="20" r="11"/><rect x="38" y="0" width="24" height="12"/><rect x="31" y="10" width="38" height="5"/>',
'Spark plug':'<rect x="43" y="2" width="14" height="12" rx="3"/><rect x="36" y="12" width="28" height="30" rx="7"/><polygon points="28,42 72,42 76,48 76,56 72,62 28,62 24,56 24,48"/><rect x="36" y="62" width="28" height="24"/>'+'<rect x="41" y="86" width="18" height="12"/>',
'Arrow':'<polygon points="2,38 56,38 56,14 98,50 56,86 56,62 2,62"/>',
'Whale':'<path d="M6 54 C6 30 34 22 56 26 C78 30 84 46 82 60 C78 76 60 84 38 84 C18 84 6 72 6 54Z"/><polygon points="76,52 99,26 92,58 99,84"/><circle cx="24" cy="50" r="5" '+C+'/>',
'Ornament':'<circle cx="50" cy="58" r="38"/><rect x="38" y="12" width="24" height="12" rx="2"/><circle cx="50" cy="8" r="7"/><circle cx="50" cy="8" r="3" '+C+'/><circle cx="38" cy="52" r="7" '+C+'/>',
'Gear':'<circle cx="50" cy="50" r="34"/>'+''.join(rot(i*45,'<rect x="41" y="3" width="18" height="20" rx="3"/>') for i in range(8))+'<circle cx="50" cy="50" r="13" '+C+'/>',
'Cloud':'<circle cx="28" cy="60" r="20"/><circle cx="50" cy="44" r="27"/><circle cx="74" cy="56" r="21"/><rect x="18" y="58" width="66" height="24" rx="12"/>',
'Dog':'<ellipse cx="44" cy="58" rx="30" ry="18"/><circle cx="76" cy="34" r="16"/><rect x="78" y="34" width="20" height="14" rx="6"/><polygon points="64,26 60,54 72,46"/><rect x="18" y="62" width="12" height="32" rx="5"/><rect x="56" y="62" width="12" height="32" rx="5"/><path d="M16 52 C6 46 4 34 8 26" stroke="#000" stroke-width="9" fill="none" stroke-linecap="round"/>',
'Candy cane':'<path d="M64 94 L64 32 A19 19 0 0 0 26 32 L26 42" stroke="#000" stroke-width="18" fill="none" stroke-linecap="round"/>',
'Hammer':rot(-30,'<rect x="16" y="12" width="56" height="24" rx="4"/><polygon points="72,14 92,8 92,40 72,34"/><rect x="38" y="34" width="16" height="64" rx="6"/>'),
'Snail':'<circle cx="58" cy="46" r="32"/><circle cx="58" cy="46" r="20" '+C+'/><circle cx="58" cy="46" r="11"/><rect x="4" y="70" width="92" height="18" rx="9"/><path d="M14 72 L8 48 M26 72 L24 46" stroke="#000" stroke-width="8" stroke-linecap="round"/>',
'Oil can':'<rect x="12" y="48" width="52" height="44" rx="4"/><polygon points="20,48 56,48 46,32 30,32"/><rect x="34" y="22" width="8" height="12"/><polygon points="54,56 92,26 99,34 62,68"/><path d="M14 56 C-2 56 -2 82 14 82" stroke="#000" stroke-width="9" fill="none"/>',
'Screwdriver':rot(40,'<rect x="38" y="2" width="24" height="42" rx="10"/><rect x="38" y="10" width="4" height="26" '+C+'/><rect x="58" y="10" width="4" height="26" '+C+'/><rect x="44" y="42" width="12" height="46"/><polygon points="44,88 56,88 54,98 46,98"/>'),
'Wrench':rot(-45,'<rect x="40" y="22" width="20" height="56" rx="4"/><circle cx="50" cy="16" r="16"/><rect x="43" y="-4" width="14" height="18" '+C+'/><circle cx="50" cy="84" r="15"/><circle cx="50" cy="84" r="6" '+C+'/>'),
}
GROUP={'Mechanic stuff':['Socket','Battery','Tire','Car','Piston','Toolbox','Spark plug','Gear','Hammer','Oil can','Screwdriver','Wrench'],'Classic shapes':['Heart','Star','Lightning','Diamond','Moon','Crown','Arrow','Cloud','Cube','Block pyramid','Ball','Donut'],'Animals':['Fish','Cat','Bird','Turtle','Rabbit','Whale','Dog','Snail'],'Holiday':['Gift','Egg','Pumpkin','Tree','Bell','Snowman','Ornament','Candy cane']}
# the ladder: [name, cells tall]. The 3D ones are built from stacked blocks instead (size in blocks)
LADDER=[('Heart',16),('Socket',18),('Fish',17),('Gift',18),('Star',22),('Battery',17),('Egg',20),('Cube',8),('Lightning',20),('Cat',22),('Tire',22),('Pumpkin',20),('Diamond',20),('Car',24),('Bird',22),('Block pyramid',11),('Tree',26),('Piston',26),('Moon',24),('Turtle',22),
 ('Bell',26),('Toolbox',23),('Crown',22),('Rabbit',28),('Ball',9),('Snowman',30),('Spark plug',32),('Arrow',21),('Whale',25),('Ornament',28),('Gear',30),('Cloud',25),('Dog',28),('Candy cane',32),('Donut',10),('Hammer',32),('Snail',28),('Oil can',30),('Screwdriver',34),('Wrench',36)]
probe=len(sys.argv)>1
srv=subprocess.Popen(['python3','-m','http.server','8301','-d','/tmp'],stdout=-3,stderr=-3);time.sleep(.6)
out=[]
try:
 with sync_playwright() as p:
  g=p.chromium.launch().new_page();g.goto('about:blank')
  for name,H in LADDER:
   if name not in S:out.append({'n':name,'b':H});continue
   r=g.evaluate("""async([svg,H])=>{const Z=10,c=document.createElement('canvas');c.width=c.height=1200;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,1200,1200);
    const i=new Image();i.src='data:image/svg+xml,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 120 120" width="1200" height="1200">${svg}</svg>`);await i.decode();x.drawImage(i,0,0);
    const d=x.getImageData(0,0,1200,1200).data;let y0=1200,y1=0,x0=1200,x1=0;for(let y=0;y<1200;y++)for(let X=0;X<1200;X++)if(d[(y*1200+X)*4]<128){y0=Math.min(y0,y);y1=Math.max(y1,y);x0=Math.min(x0,X);x1=Math.max(x1,X)}
    const s=(y1-y0+1)/H,W=Math.max(1,Math.round((x1-x0+1)/s)),on=[];for(let j=0;j<H;j++)for(let a=0;a<W;a++){let k=0,n=0;for(let yy=Math.floor(y0+j*s);yy<y0+(j+1)*s;yy++)for(let xx=Math.floor(x0+a*s*((x1-x0+1)/s/W));xx<x0+(a+1)*s*((x1-x0+1)/s/W);xx++){n++;if(d[(yy*1200+xx)*4]<128)k++}on.push(k/n>.42?1:0)}return[W,on]}""",[S[name],H])
   W,on=r
   # drop cells that touch fewer than two neighbours: lone corners an arrow can't sit in
   for _ in range(2):
    on2=on[:]
    for j in range(H):
     for a in range(W):
      if on[j*W+a] and sum(on[(j+dy)*W+a+dx] for dx,dy in((1,0),(-1,0),(0,1),(0,-1)) if 0<=a+dx<W and 0<=j+dy<H)<2:on2[j*W+a]=0
    on=on2
   b=bytearray((W*H+7)//8)
   for k,v in enumerate(on):
    if v:b[k>>3]|=1<<(k&7)
   out.append({'n':name,'w':W,'h':H,'m':base64.b64encode(bytes(b)).decode()})
   if probe:
    print(name,W,H);print('\n'.join(''.join('#' if on[j*W+a] else '.' for a in range(W)) for j in range(H)))
finally:srv.kill()
grp={n:k for k,v in GROUP.items() for n in v}
for i,o in enumerate(out):o['g']=grp[o['n']];o['seed']=(i+1)*7919
if not probe:
 open('/home/claude/10karrow/web/shapes.js','w').write('// made by scripts/make_shapes.py. Never change a released shape, its size or its seed; new ones go at the end\nwindow.SHAPES='+json.dumps({'groups':list(GROUP),'shapes':out},separators=(',',':'))+';\n')
 print(len(out),'shapes')
