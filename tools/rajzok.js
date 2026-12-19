// A járművek és épületek rajzainak kimentése a játék saját rajzolókódjával.
// Futtatás: node tools/rajzok.js   (Playwright + Chromium kell hozzá)
// Kimenet: jarmuvek/ és epuletek/: képenként egy PNG, parameterek.json, osszes.png összesítő lap
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const SRC = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');

// a forrásból kivágott blokk: a jelölő utáni '{' és a hozzá tartozó '}' közti rész
function block(marker, from = 0) {
  const at = SRC.indexOf(marker, from);
  if (at < 0 || SRC.indexOf(marker, at + 1) >= 0 && from === 0) throw new Error('nem egyértelmű jelölő: ' + marker);
  let i = SRC.indexOf('{', at + marker.length - 1), d = 0, s = i;
  for (; i < SRC.length; i++) { if (SRC[i] === '{') d++; else if (SRC[i] === '}' && --d === 0) break; }
  return SRC.slice(s + 1, i);
}
function between(a, b) { const s = SRC.indexOf(a); const e = SRC.indexOf(b, s); if (s < 0 || e < 0) throw new Error('nincs meg: ' + a); return SRC.slice(s + a.length, e); }
const war = SRC.indexOf('function drawWarMid(');
const SNIP = {
  haz: block("else if(h<.56){"),
  templom: block("else if(h<.6&&sc!=='city'){"),
  varos: block("else if(sc==='city'&&h<.8){"),
  kemenyek: block("else if(h<.6){", war),
  fahaz: block("else if(h<.68){", war),
  budapest: block("if(sc==='bud'){", war),
  remiz: between('// fűtőház (remíz) a háttérben\n', '\n  g.fillStyle=rgb(mix([120,150,175]'),
};

// összesítő lapok: [mappa, cím, megjegyzés, nagyítás, [[csoport, [[kulcs, név, egyedi nagyítás?]]]]]
const SHEETS = [
  ['jarmuvek', 'M3Metro – az összes jármű', 'Mind azonos méretarányban: a belső 56 px/m felbontás fele (1 m = 28 px)', .5, [
    ['Metró', [['metro', '81-717 metrókocsi']]],
    ['V43 „Szili” szerelvény', [['v43', 'V43 „Szili” villamos mozdony'], ['bhv', 'Bhv személykocsi']]],
    ['M41 „Csörgő”', [['m41', 'M41 „Csörgő” dízelmozdony']]],
    ['Bzmot „piroska”', [['bzmot', 'Bzmot motorkocsi'], ['btx', 'Btx pótkocsi']]],
    ['M44 „Bobó” tehervonat', [['m44', 'M44 „Bobó” tolatómozdony'], ['eas1', 'Eas kocsi (1)'], ['eas2', 'Eas kocsi (2)'], ['zaes1', 'Zaes tartálykocsi (1)'], ['zaes2', 'Zaes tartálykocsi (2)'], ['gbs1', 'Gbs fedett kocsi']]],
    ['Эу (Eu) gőzmozdony – Leningrád', [['eu', 'Эу (Eu) 708-64 gőzmozdony'], ['eu_t', 'Eu szerkocsi'], ['tep', '„Tyepluska” (Ленинграду!)'], ['tep2', '„Tyepluska”'], ['sovo', 'Szovjet nyitott kocsi (zsákok)']]],
    ['MÁV 424 „Bivaly”', [['m424', 'MÁV 424 „Bivaly” gőzmozdony'], ['m424_t', '424 szerkocsi'], ['mavg', 'MÁV G fedett kocsi'], ['mavo', 'MÁV O nyitott kocsi (szén)']]],
    ['DR 52 „Kriegslok”', [['br52', 'DR 52 „Kriegslok” gőzmozdony'], ['br52_t', '52 kádas szerkocsi'], ['g10', 'DR G 10 fedett kocsi'], ['om', 'DR Om nyitott kocsi (szén)']]]]],
  ['epuletek', 'M3Metro – az összes épület', 'Nem azonos méretarányban: a felbontás képenként a README-ben', .5, [
    ['Vasútállomás', [['allomas_szemely', 'Felvételi épület – személyállomás'], ['allomas_teher', 'Felvételi épület – teherállomás']]],
    ['Metróállomás', [['metro_allomas', 'Metróállomás teljes hossza (159 m, 20 px/m)', .42], ['metro_allomas_reszlet', 'Részlet: óra és névtábla (56 px/m)']]],
    ['Táj (felszíni útvonalak)', [['falusi_haz', 'Falusi ház kéménnyel'], ['falusi_templom', 'Falusi templom'], ['varosi_haz', 'Városi ház'], ['varosi_haz_csarnokkal', 'Városi ház csarnokkal']]],
    ['Háborús táj (1939–1945)', [['leegett_falu', 'Leégett falu kéményei (Leningrád)'], ['belarusz_fahaz', 'Faház (Belarusz)'], ['pesti_latkep', 'Pesti látkép gyárkéményekkel és rendezővel']]],
    ['Egyéb', [['futohaz_remiz', 'Fűtőház (remíz) – garázs menü'], ['deli_osszekoto_hid', 'Déli összekötő vasúti híd (200 m)']]]]],
];

const srv = http.createServer((q, r) => {
  const p = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, p === '/' ? 'index.html' : p);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200); fs.createReadStream(f).pipe(r);
});
srv.listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch(), pg = await b.newPage();
  pg.on('pageerror', e => console.log('HIBA', e.message));
  await pg.goto('http://127.0.0.1:' + srv.address().port + '/');
  await pg.waitForSelector('#mNew'); await pg.waitForTimeout(800);
  const res = await pg.evaluate((SNIP) => {
    const out = { veh: [], bld: [] }, png = c => c.toDataURL('image/png');
    // ---- járművek: a belső vászon felbontásán (VK px/m), kerekekkel ----
    for (const k of ['metro', ...Object.keys(VEHB)]) {
      const v = veh(k), pad = 8, ppm = VK, src = String(VEHB[k] || metroCar);
      const w = v.metro ? img.naturalWidth : v.cv.width, h = v.metro ? img.naturalHeight : v.cv.height;
      const c = document.createElement('canvas'); c.width = w + 2 * pad; c.height = h + 2 * pad; const g = c.getContext('2d');
      if (v.metro) g.drawImage(img, pad, pad);
      else { drawVehWheels(g, v, pad, pad, ppm, 'back', 0, 0, false, 0); g.drawImage(v.cv, pad, pad); drawVehWheels(g, v, pad, pad, ppm, 'front', 0, 0, false, 0); }
      const m = src.match(/draw(?:Steam|Tender|Wagon)\((\{[\s\S]*\})\)/), am = !m && src.match(/^\(\)=>(draw\w+)\((.*)\)$/);
      const fsrc = am ? String(window[am[1]]) : src, head = m ? m[1] : (fsrc.match(/\{(const L=[^;]*);/) || [, ''])[1];
      const sd = (src.match(/seed:(\d+)/) || fsrc.match(/srand\((\d+)\)/) || [])[1];
      const seed = sd ? +sd : /srand\(seed\)/.test(fsrc) ? +am[2] : /srand\(motor\?(\d+):(\d+)\)/.test(fsrc) ? +fsrc.match(/srand\(motor\?(\d+):(\d+)\)/)[am[2] === 'true' ? 1 : 2] : null;
      out.veh.push({ key: k, L: v.L, H: +v.H.toFixed(3), px: [w, h], ppm: +(w / v.L).toFixed(2), seed,
        wheels: v.metro ? v.wheels.map(x => +x.toFixed(2)) : (v.wl || []).map(r => ({ s: r.s, r: +r.r.toFixed(3), x: +r.x.toFixed(2), y: +r.y.toFixed(2) })),
        src: v.metro ? 'CAR_IMG sprite (' + img.naturalWidth + '×' + img.naturalHeight + ' px, WebP)' : (m ? src.match(/draw(Steam|Tender|Wagon)/)[0] + '(' + head + ')' : (am ? am[1] + '(' + am[2] + '): ' : '') + head), url: png(c) });
    }
    // ---- épületek ----
    const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
    const rebind = (fn, g, extra) => { const names = ['ctx', 'rr', ...Object.keys(extra)]; const rr2 = (x, y, w, h, r) => { g.beginPath(); g.roundRect ? g.roundRect(x, y, w, h, r) : g.rect(x, y, w, h) };
      return new Function(...names, 'return ' + fn.toString())(g, rr2, ...Object.values(extra)); };
    const day = { dl: 1 }, S2 = { t: 1, base: 10 * 3600 + 10 * 60 }, add = (key, c, info) => out.bld.push({ key, px: [c.width, c.height], ...info, url: png(c) });
    // vasúti felvételi épület (személy- és teherállomás)
    for (const fr of [false, true]) {
      const s = 56, w = 24 * s, h = 13 * s, P = 1000, bld = 950, [c, g] = mk(w, h), X = x => (x - (bld - 12)) * s;
      const R2 = { P: [P], st: [{ n: fr ? 'Ferencváros' : 'Kelenföld' }], decor: [{ bld, lamps: [] }], freight: fr };
      rebind(drawRailStation, g, { W: w, H: h, R: R2, S: S2, RD: day })(0, s, h - .2 * s, X);
      add(fr ? 'allomas_teher' : 'allomas_szemely', c, { ppm: s });
    }
    // metróállomás (teljes hossz + részlet)
    const L3 = LINES.M3.st.find(x => x[0] === 'Deák Ferenc tér') || LINES.M3.st[0], e = { n: L3[0], c: L3[2], l: 'M3' };
    for (const [key, s, a, z] of [['metro_allomas', 20, -ST_A - 2, 16], ['metro_allomas_reszlet', 56, -70, -24]]) {
      const P = 1000, w = Math.round((z - a) * s), h = Math.round(7.2 * s), [c, g] = mk(w, h), X = x => (x - (P + a)) * s;
      rebind(drawStation, g, { W: w, H: h, R: { P: [P], st: [e] }, S: S2, eco: () => false })(0, s, h, X);
      add(key, c, { ppm: s, allomas: e.n, fal: e.c });
    }
    // táj: a középső sáv épületei (egység: ms = 0,42·ppm; itt ms = 56 px)
    const E = season('ősz'), tc = (c, k = 0) => rgb(mix(mix(c, [0, 0, 0], k), [16, 22, 26], 0));
    const scen = (key, code, w, h, x, ms, extra = {}) => { const [c, g] = mk(w, h), env = { ctx: g, x, y: h - 4, ms, tc, E, S: S2, i: 1, lit: 0, sc: 'city', W: w, H: h, ...extra };
      new Function(...Object.keys(env), code)(...Object.values(env)); add(key, c, { ms }); };
    const ms = 56;
    scen('falusi_haz', SNIP.haz, 6 * ms, 8.6 * ms, .5 * ms, ms);
    scen('falusi_templom', SNIP.templom, 9.2 * ms, 14.6 * ms, 2 * ms, ms);
    scen('varosi_haz', SNIP.varos, 7.4 * ms, 5.4 * ms, .2 * ms, ms, { h: .7 });
    scen('varosi_haz_csarnokkal', SNIP.varos, 12.8 * ms, 5.4 * ms, .2 * ms, ms, { h: .78 });
    // háborús táj
    scen('leegett_falu', SNIP.kemenyek, 9.4 * ms, 3 * ms, .2 * ms, ms);
    scen('belarusz_fahaz', SNIP.fahaz, 5.2 * ms, 4.4 * ms, .4 * ms, ms);
    { const w = 1600, h = 600, [c, g] = mk(w, h), ppm = 10, env = { ctx: g, tc, S: S2, W: w, H: 1000, hz: h * .62, camX: 0, ppm, y: h - 4, lit: 0 };
      new Function(...Object.keys(env), SNIP.budapest)(...Object.values(env)); add('pesti_latkep', c, { ppm, kepernyo: [w, 1000] }); }
    // fűtőház (remíz) a garázs-jelenetből (képernyőarányos)
    { const w = 1000, h = 560, [c, g] = mk(600, 260), env = { g, w, h, hz: 250, lit: 0 };
      new Function(...Object.keys(env), SNIP.remiz)(...Object.values(env)); add('futohaz_remiz', c, { kepernyo: [w, h] }); }
    // Déli összekötő vasúti híd (200 m-es fesztáv-sor)
    { const s = 8, a = 1000, bL = 200, w = (bL + 20) * s, h = 22 * s, [c, g] = mk(w, h), X = x => (x - (a - 10)) * s, railY = 9 * s;
      const f = fr => rebind(drawBridge, g, { W: w, H: h, R: { bridge: { a, b: a + bL } }, RD: day, S: S2 })(s, railY, X, fr);
      f(false); f(true); add('deli_osszekoto_hid', c, { ppm: s, hossz: bL }); }
    return out;
  }, SNIP);
  for (const [dir, list] of [['jarmuvek', res.veh], ['epuletek', res.bld]]) {
    fs.mkdirSync(path.join(ROOT, dir), { recursive: true });
    for (const r of list) { fs.writeFileSync(path.join(ROOT, dir, r.key + '.png'), Buffer.from(r.url.split(',')[1], 'base64')); delete r.url; console.log(dir, r.key, r.px.join('×')); }
    fs.writeFileSync(path.join(ROOT, dir, 'parameterek.json'), JSON.stringify(list, null, 1) + '\n');
  }
  for (const [dir, title, note, zoom, groups] of SHEETS) {
    let h = `<html><head><meta charset="utf-8"></head><body style="margin:0;background:#e9e6df;font-family:sans-serif;padding:24px;width:1400px"><h1 style="margin:0 0 8px">${title}</h1><div style="color:#555;margin-bottom:16px">${note}</div>`;
    for (const [t, items] of groups) {
      h += `<h2 style="margin:22px 0 6px;border-bottom:2px solid #999">${t}</h2><div style="display:flex;flex-wrap:wrap;gap:18px;align-items:flex-end">`;
      for (const [k, n, z] of items) h += `<figure style="margin:0"><img src="data:image/png;base64,${fs.readFileSync(path.join(ROOT, dir, k + '.png')).toString('base64')}" style="zoom:${z || zoom}"><figcaption style="font-size:14px">${n}</figcaption></figure>`;
      h += '</div>';
    }
    h += '</body></html>';
    const p = await b.newPage({ viewport: { width: 1450, height: 800 } }); await p.setContent(h);
    await p.screenshot({ path: path.join(ROOT, dir, 'osszes.png'), fullPage: true }); await p.close();
    console.log(dir, 'osszes.png');
  }
  await b.close(); srv.close();
});
