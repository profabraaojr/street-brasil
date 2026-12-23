// Abre o jogo num Chromium, dirige uma volta com piloto automatico e salva capturas.
// Uso: node tests/game.test.mjs [pasta-das-capturas]   (requer o pacote playwright)
import assert from 'node:assert';
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');

const root = new URL('../docs/', import.meta.url).pathname;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer(async (req, res) => {
  const file = path.join(root, decodeURIComponent(req.url.split('?')[0]).replace(/\/$/, '/index.html'));
  try {
    res.setHeader('content-type', types[path.extname(file)] || 'application/octet-stream');
    res.end(await readFile(file));
  } catch { res.statusCode = 404; res.end(); }
}).listen(0);
const out = process.argv[2] || '.';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 1100, height: 650 } });
const errors = [];
page.on('pageerror', e => errors.push(e.message));
page.on('console', m => m.type() === 'error' && errors.push(m.text()));
page.on('response', r => r.status() >= 400 && !r.url().endsWith('favicon.ico') && errors.push(r.status() + ' ' + r.url()));
await page.goto(`http://localhost:${server.address().port}/`);
await page.waitForFunction(() => !document.getElementById('garage').classList.contains('hide'), null, { timeout: 90000 });
await page.waitForTimeout(1500);
await page.screenshot({ path: `${out}/jogo_garagem.png` });

await page.keyboard.press('Enter');
await page.keyboard.down('ArrowUp');
await page.waitForTimeout(3000);
await page.keyboard.up('ArrowUp');
assert(await page.evaluate(() => window.__game.car.speedKmh) > 3, 'o teclado move o carro');

// piloto automatico: mira um ponto a frente e freia antes das curvas
const lap = await page.evaluate(() => {
  const g = window.__game, { car, track } = g, N = track.length;
  g.setMode('race');
  for (let step = 0; step < 60 * 180 && g.save.laps < 1; step++) {
    const i = g.nearest(car.x, car.y).i, v = Math.hypot(car.vx, car.vy);
    const aim = track[(i + Math.round(6 + v * 0.6)) % N];
    let err = Math.atan2(aim.y - car.y, aim.x - car.x) - car.yaw;
    err = Math.atan2(Math.sin(err), Math.cos(err));
    let limit = 30;
    for (let k = 5; k < 90; k += 5) {
      const a = track[(i + k) % N], b = track[(i + k + 6) % N];
      const bend = Math.acos(Math.min(1, a.tx * b.tx + a.ty * b.ty));
      const ds = Math.hypot(b.x - a.x, b.y - a.y);
      if (bend > 0.02) limit = Math.min(limit, Math.sqrt(6 * ds / bend + 2 * 5 * k));
    }
    g.override.input = { steer: Math.max(-1, Math.min(1, err * 3)), throttle: v < limit ? 0.8 : 0,
      brake: v > limit + 2 ? 0.7 : 0 };
    g.simulate(1 / 60);
  }
  delete g.override.input;
  return { laps: g.save.laps, time: g.race.last };
});
console.log('volta:', lap);
assert(lap.laps === 1, 'piloto automatico completa uma volta');

await page.evaluate(() => window.__game.setMode('race'));
await page.keyboard.down('ArrowUp');
await page.waitForTimeout(2500);
await page.screenshot({ path: `${out}/jogo_corrida.png` });
await page.keyboard.up('ArrowUp');
await page.keyboard.press('g');
assert(await page.locator('#stages button:not([disabled])').count() === 2, 'uma volta libera o estagio 1');
for (const n of [1, 3]) {
  await page.evaluate(s => window.__game.setStage(s), n);
  await page.waitForTimeout(800);
  await page.screenshot({ path: `${out}/jogo_estagio${n}.png` });
}
const phone = await browser.newPage({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true });
await phone.goto(`http://localhost:${server.address().port}/`);
await phone.waitForFunction(() => !document.getElementById('garage').classList.contains('hide'), null, { timeout: 90000 });
await phone.locator('#race').tap();
await phone.waitForTimeout(1500);
await phone.screenshot({ path: `${out}/jogo_celular.png` });
assert(errors.length === 0, 'erros no navegador: ' + errors.join(' | '));
console.log('jogo ok');
await browser.close();
server.close();
