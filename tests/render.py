# Rajzolás- és fizikateszt: minden útvonal elindul, menet közben (gyorsítás, fékezés, megállás) fut a rajzolás
# mind a négy kameranézetben, a rugózás nem száll el, és a táj a képtár csempéiből jön (kevés rajzolási művelet).
# Futtatás (a mappa gyökeréből):  python3 -m http.server 8765  &  python3 tests/render.py
# Elvárt: HIBÁK 0, ERR []   (képek: tests/out/render_*.png)
import os, sys, json
from playwright.sync_api import sync_playwright

URL = os.environ.get('URL', 'http://localhost:8765/index.html')
OUT = os.path.join(os.path.dirname(__file__), 'out')
os.makedirs(OUT, exist_ok=True)
EXE = '/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None

JS = r"""
(ri)=>{
  cfg.route=ri;cfg.short=true;reset();startGame();S.doors=0;S.doorState='closed';S.base=12*3600;
  const C=CanvasRenderingContext2D.prototype,names=['fill','stroke','fillRect','drawImage','lineTo','arc','ellipse','rect','fillText'],orig={};let n=0;
  for(const k of names){orig[k]=C[k];C[k]=function(){if(this.canvas===cv)n++;return orig[k].apply(this,arguments)}}
  const res={name:ROUTES[ri].n,errs:[],ops:{}};
  try{
    for(const cm of ['menet','fulke','szer','hatra']){setCam(cm);cam.sw=false;cam.d=0;
      for(const[l,sec]of[[N0+4,3],[N0,1],[N0-2,2]]){setLever(l);for(let i=0;i<sec*60;i++){step(1/60);render(1/60)}}
      // a nagyítás beállta után a csempékből rajzol: ennyi művelet egy képkockán
      setLever(N0+2);for(let i=0;i<30;i++){step(1/60);render(1/60)}n=0;for(let i=0;i<30;i++){step(1/60);render(1/60)}res.ops[cm]=Math.round(n/30)}
    for(const c of S.car){if(![c.y,c.a,c.dx,c.zb[0],c.zb[1]].every(Number.isFinite))res.errs.push('NaN a rugózásban');
      if(Math.abs(c.y)>.3||Math.abs(c.a)>.05)res.errs.push('túl nagy kilengés '+c.y.toFixed(3)+' '+c.a.toFixed(4));
      if(Math.abs(c.dx)>1.2)res.errs.push('túl nagy hosszirányú eltolás '+c.dx.toFixed(3))}
    for(const[cm,v]of Object.entries(res.ops))if(v>2600)res.errs.push(cm+': '+v+' rajzolási művelet képkockánként');
  }finally{for(const k of names)C[k]=orig[k]}
  setCam('fulke');cam.z.fulke=4;for(let i=0;i<90;i++){step(1/60);render(1/60)}
  return res}"""

errors = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE) if EXE else p.chromium.launch()
    pg = b.new_page(viewport={'width': 915, 'height': 412})
    perr = []
    pg.on('pageerror', lambda e: perr.append(str(e)))
    pg.goto(URL)
    pg.wait_for_timeout(1500)
    n = pg.evaluate('ROUTES.length')
    for ri in range(n):
        r = pg.evaluate(JS, ri)
        pg.evaluate("()=>{const t=document.getElementById('toasts');if(t)t.innerHTML=''}")
        pg.screenshot(path=os.path.join(OUT, f'render_{ri:02d}.png'))
        errors += len(r['errs'])
        print(f"{ri:2d} {r['name']:<36} műveletek/kép {json.dumps(r['ops'])}" + ('  HIBA: ' + '; '.join(r['errs']) if r['errs'] else ''))
    # főmenü és járművek oldal (álló képek: futómű + szekrény + áramszedő)
    pg.evaluate('()=>{showMain()}'); pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(OUT, 'render_menu.png'))
    pg.evaluate('()=>{showGarage()}'); pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(OUT, 'render_garage.png'))
    b.close()
errors += len(perr)
print('HIBÁK', errors)
print('ERR', perr)
sys.exit(1 if errors else 0)
