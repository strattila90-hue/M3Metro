// Füstteszt: betölt-e a játék, felépül-e minden útvonal, elindul-e egy metrómenet.
// Futtatás: node tests/smoke.js   (Playwright + Chromium kell hozzá)
// Kilépési kód 0 = minden rendben, 1 = hiba. Képek: tests/out/
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.join(__dirname, '..');
const OUT = path.join(__dirname, 'out');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
  '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.svg': 'image/svg+xml' };

const fails = [];
const ok = (cond, msg) => { console.log((cond ? '  OK   ' : '  HIBA ') + msg); if (!cond) fails.push(msg); };

function serve() {
  const srv = http.createServer((req, res) => {
    const p = decodeURIComponent(req.url.split('?')[0]);
    const f = path.join(ROOT, p === '/' ? 'index.html' : p);
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r(srv)));
}

async function open(browser, url, opts) {
  const ctx = await browser.newContext(opts);
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await page.goto(url);
  await page.waitForSelector('#mNew', { timeout: 15000 });
  return { ctx, page, errs };
}

// Új menet a megadott útvonalon, a menüből kattintva.
async function startRoute(page, i) {
  await page.click('#mNew');
  await page.click(`.routes button[data-i="${i}"]`);
  await page.click('#go');
  await page.waitForFunction(() => S && S.started && document.getElementById('ov').hidden, null, { timeout: 5000 });
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const srv = await serve();
  const url = `http://127.0.0.1:${srv.address().port}/`;
  const browser = await chromium.launch();

  console.log('1. Asztali nézet, főmenü');
  const d = await open(browser, url, { viewport: { width: 1280, height: 720 } });
  const p = d.page;
  ok(await p.isVisible('#mNew'), 'a főmenü „Új menet” gombja látszik');
  ok(/M3/.test(await p.textContent('#ov h1')), 'a főmenü címe megjelenik');
  await p.screenshot({ path: path.join(OUT, 'smoke_menu.png') });

  console.log('2. Minden útvonal felépül (valós és rövidített hossz)');
  const bad = await p.evaluate(() => {
    const keep = [cfg.route, cfg.short], out = [];
    for (const short of [false, true]) for (let i = 0; i < ROUTES.length; i++) {
      try {
        cfg.route = i; cfg.short = short; reset();
        if (!(R.n >= 2) || !Number.isFinite(R.len) || R.len <= 0) out.push(`${ROUTES[i].n} (${short ? 'rövid' : 'valós'}): n=${R.n}, len=${R.len}`);
      } catch (e) { out.push(`${ROUTES[i].n} (${short ? 'rövid' : 'valós'}): ${e.message}`); }
    }
    [cfg.route, cfg.short] = keep; reset();
    return { n: ROUTES.length, out };
  });
  ok(bad.out.length === 0, `${bad.n} útvonal hibátlan` + (bad.out.length ? ': ' + bad.out.join('; ') : ''));

  console.log('3. Járművek és idővonal menü');
  await p.click('#mVeh');
  await p.waitForSelector('#gName');
  ok((await p.textContent('#gName')).trim().length > 0, 'a járműnézegető megnyílik, van járműnév');
  await p.click('#gBack');
  await p.click('#mHist');
  await p.waitForSelector('#hC');
  ok((await p.textContent('#hC')).trim().length > 0, 'az idővonal megnyílik');
  await p.click('#hBack');
  console.log('4. Metrómenet: ajtózárás, kar fel, a szerelvény elindul');
  await startRoute(p, 0);
  ok(await p.evaluate(() => S.doorState === 'open'), 'induláskor nyitva az ajtó');
  await p.keyboard.press(' ');
  await p.waitForFunction(() => S.doorState === 'closed', null, { timeout: 8000 }).catch(() => {});
  ok(await p.evaluate(() => S.doorState === 'closed'), 'a Szóköz bezárja az ajtót');
  await p.keyboard.press('4');
  await p.waitForTimeout(4000);
  const run = await p.evaluate(() => ({ v: S.v, x: S.x, score: S.score, spd: document.getElementById('spd').textContent }));
  ok(run.v > 0 && run.x > 0, `a szerelvény halad (v=${run.v.toFixed(2)} m/s, x=${run.x.toFixed(1)} m)`);
  ok([run.v, run.x, run.score].every(Number.isFinite), 'nincs NaN/Infinity a sebességben, helyzetben, pontban');
  ok(parseInt(run.spd, 10) > 0, `a sebességmérő mutat (${run.spd})`);
  await p.screenshot({ path: path.join(OUT, 'smoke_drive.png') });

  console.log('5. Szünet és folytatás');
  await p.keyboard.press('Escape');
  ok(await p.evaluate(() => paused && !document.getElementById('ov').hidden), 'az Esc szünetelteti a játékot');
  const x0 = await p.evaluate(() => S.x);
  await p.waitForTimeout(500);
  ok(await p.evaluate(x => S.x === x, x0), 'szünetben áll a szerelvény');
  await p.keyboard.press('Escape');
  ok(await p.evaluate(() => !paused && document.getElementById('ov').hidden), 'az Esc folytatja a játékot');

  ok(d.errs.length === 0, 'nincs JS-hiba asztali nézetben' + (d.errs.length ? ': ' + d.errs.join(' | ') : ''));
  await d.ctx.close();

  console.log('6. Telefon fekvő nézet (844×390, érintés)');
  const m = await open(browser, url, { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true });
  await startRoute(m.page, 0);
  await m.page.waitForTimeout(1000);
  const sw = await m.page.evaluate(() => document.documentElement.scrollWidth);
  ok(sw <= 844, `nincs vízszintes túllógás (${sw}px)`);
  ok(await m.page.isVisible('#bDoor'), 'az ajtógomb látszik telefonon');
  await m.page.screenshot({ path: path.join(OUT, 'smoke_phone.png') });
  ok(m.errs.length === 0, 'nincs JS-hiba telefonos nézetben' + (m.errs.length ? ': ' + m.errs.join(' | ') : ''));
  await m.ctx.close();

  await browser.close();
  srv.close();
  console.log(fails.length ? `\nHIBÁK ${fails.length}` : '\nHIBÁK 0');
  process.exit(fails.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
