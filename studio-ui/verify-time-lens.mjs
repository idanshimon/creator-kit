// Real-browser check of a rendered Time Lens page: one cursor, honest gaps, links, keyboard, touch and recording.
// Usage: node verify-time-lens.mjs <file.html> [shotsDir]   (expects the bundled product-portfolio example)
import {chromium} from 'playwright-core';
import {mkdir} from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const url = pathToFileURL(path.resolve(process.argv[2])).href, shots = process.argv[3] && path.resolve(process.argv[3]);
if (shots) await mkdir(shots, {recursive: true});
const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true});
const results = [], check = (name, ok, detail = '') => { results.push(!!ok); console.log(ok ? 'PASS' : 'FAIL', name, ok ? '' : detail); };
const errors = [];
async function open(hash = '', size = {width: 1440, height: 1000}, extra = {}, query = '') {
  const page = await (await browser.newContext({viewport: size, offline: true, ...extra})).newPage();
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(url + query + hash); await page.waitForSelector('.node.main');
  return page;
}
const text = (p, s) => p.locator(s).evaluate(e => e.innerText ?? e.textContent), data = p => p.evaluate(() => JSON.parse(document.getElementById('lens-data').textContent));
const settle = p => p.waitForTimeout(800);
const collisions = p => p.evaluate(() => {
  const box = [...document.querySelectorAll('.names text:not(.gone):not([hidden])')].map(e => [e.textContent, e.getBoundingClientRect()]);
  return box.flatMap(([a, r], i) => box.slice(i + 1).filter(([, q]) => r.left < q.right && q.left < r.right && r.top + 2 < q.bottom - 2 && q.top + 2 < r.bottom - 2).map(([b]) => a + '/' + b));
});

const p = await open(), D = await data(p);
await p.locator('#when').focus(); for (let i = 0; i < 6; i++) await p.keyboard.press('ArrowLeft');
const at = D.periods[5];
check('one cursor moves map, lens, history and link', (await text(p, '#map .when')) === at && (await text(p, '.score')).includes(at)
  && (await p.locator('.hits [aria-pressed=true]').innerText()) === at && decodeURIComponent(await p.evaluate(() => location.hash)).replace('+', ' ').includes(at));
check('a missing figure leaves the map and is named', (await p.locator('[data-node=grove]').getAttribute('aria-hidden')) === 'true' && (await text(p, '#missing')).includes('Grove'), await text(p, '#missing'));
await p.selectOption('#pick', 'grove');
check('a missing figure reads as a dash, never zero', (await text(p, '.score strong')) === '—' && (await p.locator('dd').allInnerTexts()).every(t => t === '—'));
await p.keyboard.press('Tab'); await p.locator('#when').focus(); await p.keyboard.press('End');
for (const q of D.questions) {
  await p.locator(`[data-fit=${q.id}]`).click();
  const rows = await p.locator('[data-row]').evaluateAll(e => e.map(x => x.dataset.row).sort());
  check(`question "${q.label}" agrees across chip, table and map`, JSON.stringify(rows) === JSON.stringify([...D.fits[q.id].at(-1)].sort())
    && +(await text(p, `[data-fit=${q.id}] b`)) === rows.length && (await p.locator('.node:not(.dim):not(.gone)').count()) === rows.length, rows.join());
}
await p.locator('[data-fit=all]').click(); await p.selectOption('#pick', 'atlas');
check('an expected range is marked apart from results', (await p.locator('.range').count()) === 1 && (await text(p, '#history')).includes('not a result'));
await p.selectOption('#versus', 'beacon'); await p.selectOption('#versus', 'harbor');
check('comparison starts everyone at 100 and stops at two', (await text(p, '#history')).includes('set to 100') && (await p.locator('#versus').count()) === 0 && (await p.locator('.range').count()) === 0);
await settle(p); if (shots) await p.screenshot({path: shots + '/compare.png'});
const hash = await p.evaluate(() => location.hash), copy = await open(hash);
check('a copied link reopens the exact view', (await copy.locator('#pick').inputValue()) === 'atlas' && (await copy.locator('[data-drop]').count()) === 2, hash);
await p.locator('.node[tabindex="0"]').focus(); await p.keyboard.press('ArrowRight');
const target = await p.evaluate(() => document.activeElement.dataset.node); await p.keyboard.press('Enter');
check('arrow keys and Enter choose an item', (await p.locator('#pick').inputValue()) === target);
await p.locator('#play').click(); await p.waitForTimeout(1500); const a = await text(p, '#now'); await p.waitForTimeout(1200); const b = await text(p, '#now');
await p.locator('#play').click(); await p.waitForTimeout(1400);
check('play moves time and pause holds it', a !== b && (await text(p, '#now')) === b, a + ' ' + b);

for (const [w, h] of [[1440, 1000], [1100, 900], [820, 1100], [390, 844], [320, 700]]) {
  const q = await open('', {width: w, height: h}); let bad = [];
  for (let i = 0; i < D.periods.length; i++) { await q.locator('#when').evaluate((e, v) => { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }, i); await q.waitForTimeout(760); bad = bad.concat((await collisions(q)).map(c => D.periods[i] + ' ' + c)); }
  check(`${w}px: names never collide and the page does not scroll sideways`, !bad.length && await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), bad.slice(0, 5).join(', '));
  if (shots && w === 390) await q.screenshot({path: shots + '/phone.png', fullPage: true});
}
const narrow = await open('#item=beacon', {width: 390, height: 844});
const touching = await narrow.evaluate(() => { const r = [...document.querySelectorAll('.hits > *')].map(e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); }); return r.filter((b, i) => i && b.left < r[i - 1].right + 4).length; });
check('period labels never touch on a phone', touching === 0, touching);
const m = await open('', {width: 390, height: 844}, {hasTouch: true, isMobile: true});
await m.locator('[data-node=harbor]').tap(); check('a tap chooses an item', (await m.locator('#pick').inputValue()) === 'harbor');

const frames = async () => { const r = await open('', {width: 1920, height: 1080}, {}, '?render=1'), out = []; for (let i = 0; i < 700 && !await r.evaluate(() => window.__done()); i++) { await r.evaluate(() => window.__advance(1000 / 30)); if (i % 60 === 30) out.push(await r.evaluate(() => document.querySelector('main').innerHTML)); } return [out, await r.evaluate(() => window.__done()), await r.evaluate(() => document.documentElement.scrollHeight)]; };
const [one, done, tall] = await frames(), [two] = await frames();
check('recording finishes and repeats exactly', done && one.length > 5 && JSON.stringify(one) === JSON.stringify(two), one.length);
check('a recorded frame fits 1080p', tall <= 1080, tall);
check('no page errors', !errors.length, errors.join(' | '));
await browser.close();
console.log(`${results.filter(Boolean).length} of ${results.length}`);
process.exit(results.every(Boolean) ? 0 : 1);
