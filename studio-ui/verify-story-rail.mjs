import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { chromium } from 'playwright-core';

const shotFlag = process.argv.indexOf('--screenshots');
const shotDir = shotFlag !== -1 ? process.argv[shotFlag + 1] : null;
if (shotDir) await fs.mkdir(shotDir, { recursive: true });

const browser = await chromium.launch({
  executablePath:
    process.env.CHROME_PATH ||
    (process.platform === 'darwin'
      ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
      : '/usr/bin/chromium'),
});

const demo = new URL('../templates/overlays/story-rail/demo.html', import.meta.url).href;
const expectedLabels = [
  'Incident signal',
  'Minimal fix draft',
  'Peer & CI gate',
  'Rollout choice',
  'Post-incident record',
];

try {
  for (const mobile of [false, true]) {
    const context = await browser.newContext({
      offline: true,
      isMobile: mobile,
      hasTouch: mobile,
      viewport: mobile ? { width: 360, height: 740 } : { width: 1280, height: 800 },
      colorScheme: mobile ? 'dark' : 'light',
      reducedMotion: mobile ? 'reduce' : 'no-preference',
    });

    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
    page.on('requestfailed', (req) => errors.push(`requestfailed: ${req.url()}`));
    page.on('request', (req) => {
      if (!req.url().startsWith('file:')) errors.push(`external-request: ${req.url()}`);
    });

    const activate = async (locator) => {
      if (mobile) await locator.tap();
      else await locator.click();
    };

    const assertNoOverflow = async (label) => {
      const dims = await page.evaluate(() => ({
        scrollWidth: document.documentElement.scrollWidth,
        innerWidth: window.innerWidth,
      }));
      assert.ok(
        dims.scrollWidth <= dims.innerWidth,
        `${label}: horizontal overflow (${dims.scrollWidth} > ${dims.innerWidth})`,
      );
    };

    await page.goto(demo);

    const rail = page.locator('story-rail');
    const stops = rail.locator('.stop');
    const currentStop = rail.locator('.stop[aria-current="step"]');
    const currentLabel = rail.locator('.stop[aria-current="step"] b');
    const cursor = rail.locator('.cursor');
    const meta = rail.locator('.story .meta');
    const backBtn = rail.locator('.back');
    const foldBtn = rail.locator('.fold');
    const mobileStrip = rail.locator('.mobile');
    const track = rail.locator('.track');

    // Initial state: overview, all stages rendered, zero overflow
    assert.deepEqual(await rail.locator('.stop b').allInnerTexts(), expectedLabels);
    assert.equal(await currentStop.count(), 0);
    assert.equal(await cursor.isHidden(), true);
    assert.equal(await rail.evaluate((el) => el.getAttribute('expanded')), null);
    await assertNoOverflow(mobile ? 'mobile-init' : 'desktop-init');

    if (mobile) {
      assert.equal(await foldBtn.isVisible(), true);
      assert.equal(await foldBtn.getAttribute('aria-expanded'), 'false');
      assert.equal(await track.isVisible(), false);
      assert.equal(await mobileStrip.innerText(), 'Story overview');
    } else {
      assert.equal(await foldBtn.isVisible(), false);
      assert.equal(await track.isVisible(), true);
      const box = await rail.boundingBox();
      assert.ok(box && box.width >= 280 && box.width <= 360 && box.x >= 0);
    }

    // Chapter navigation: Next button -> direct chapter pill -> Previous button
    const nextBtn = page.getByRole('button', { name: 'Next', exact: true });
    const prevBtn = page.getByRole('button', { name: 'Previous', exact: true });
    await activate(nextBtn);
    assert.equal(await currentLabel.innerText(), 'Incident signal');
    assert.equal(await page.locator('#title').innerText(), 'Confirming the blast radius');
    if (mobile) {
      assert.equal(await mobileStrip.innerText(), '1/5 · ON-CALL · Incident signal');
    }

    const gatePill = page.getByRole('button', { name: '3. Gate', exact: true });
    await activate(gatePill);
    assert.equal(await currentLabel.innerText(), 'Peer & CI gate');
    assert.equal(await gatePill.getAttribute('aria-current'), 'step');

    await activate(prevBtn);
    assert.equal(await currentLabel.innerText(), 'Minimal fix draft');

    if (shotDir) {
      await page.screenshot({
        path: path.join(shotDir, mobile ? 'mobile-collapsed.png' : 'desktop-light.png'),
      });
    }

    // Mobile expandable strip: expand, verify visibility & zero overflow
    if (mobile) {
      await activate(foldBtn);
      assert.equal(await foldBtn.getAttribute('aria-expanded'), 'true');
      assert.equal(await foldBtn.innerText(), 'Hide path');
      assert.equal(await rail.evaluate((el) => el.hasAttribute('expanded')), true);
      assert.equal(await track.isVisible(), true);
      await assertNoOverflow('mobile-expanded');

      if (shotDir) {
        await page.screenshot({
          path: path.join(shotDir, 'mobile-expanded.png'),
        });
      }
    }

    // Inspecting a stage must NOT change active narrative stage
    const lastStop = stops.nth(4);
    await activate(lastStop);
    assert.match(await meta.innerText(), /INSPECTING · Post-incident record/);
    assert.equal(await backBtn.isVisible(), true);
    assert.equal(await currentLabel.innerText(), 'Minimal fix draft');

    await activate(backBtn);
    assert.equal(await backBtn.isHidden(), true);
    assert.match(await meta.innerText(), /2 \/ 5 · ENGINEERING/);
    assert.equal(await currentLabel.innerText(), 'Minimal fix draft');

    // Keyboard navigation: button Enter, ArrowRight/ArrowLeft, rail stop Enter + Follow narration Enter
    await nextBtn.focus();
    await page.keyboard.press('Enter');
    assert.equal(await currentLabel.innerText(), 'Peer & CI gate');

    await page.keyboard.press('ArrowLeft');
    assert.equal(await currentLabel.innerText(), 'Minimal fix draft');

    await page.keyboard.press('ArrowRight');
    assert.equal(await currentLabel.innerText(), 'Peer & CI gate');

    const firstStop = stops.nth(0);
    await firstStop.focus();
    await page.keyboard.press('Enter');
    assert.match(await meta.innerText(), /INSPECTING · Incident signal/);
    assert.equal(await currentLabel.innerText(), 'Peer & CI gate');

    await backBtn.focus();
    await page.keyboard.press('Enter');
    assert.equal(await backBtn.isHidden(), true);
    assert.equal(await currentLabel.innerText(), 'Peer & CI gate');

    // Collapse mobile strip back and verify clean state
    if (mobile) {
      await activate(foldBtn);
      assert.equal(await foldBtn.getAttribute('aria-expanded'), 'false');
      assert.equal(await foldBtn.innerText(), 'Show path');
      assert.equal(await track.isVisible(), false);
      assert.equal(await cursor.evaluate((el) => getComputedStyle(el).transitionDuration), '0s');
    }

    // Theme switching changes rendered surface color on both rail and page
    const getSurfaces = async () => ({
      railBg: await rail.locator('section').evaluate((el) => getComputedStyle(el).backgroundColor),
      bodyBg: await page.evaluate(() => getComputedStyle(document.body).backgroundColor),
    });
    const themeBtn = page.locator('#theme-toggle');
    const before = await getSurfaces();
    await activate(themeBtn);
    const toggled = await getSurfaces();
    assert.notEqual(toggled.railBg, before.railBg, 'story-rail surface color did not change');
    assert.notEqual(toggled.bodyBg, before.bodyBg, 'page surface color did not change');

    await activate(themeBtn);
    const restored = await getSurfaces();
    assert.equal(restored.railBg, before.railBg, 'story-rail surface color did not restore');
    assert.equal(restored.bodyBg, before.bodyBg, 'page surface color did not restore');

    await assertNoOverflow(mobile ? 'mobile-final' : 'desktop-final');

    // Component API contract checks
    await rail.evaluate((el) => el.setStage(null));
    assert.equal(await currentStop.count(), 0);
    await rail.evaluate((el) => {
      el.stages = [{ id: 'draft', label: 'Draft', detail: 'Example only.' }];
      el.setStage('draft');
    });
    assert.equal(await currentLabel.innerText(), 'Draft');
    await assert.rejects(rail.evaluate((el) => el.setStage('absent')), /Unknown story stage/);
    await assert.rejects(
      rail.evaluate((el) => {
        el.stages = [
          { id: 'dup', label: 'A' },
          { id: 'dup', label: 'B' },
        ];
      }),
      /unique/,
    );
    assert.equal(await currentLabel.innerText(), 'Draft');

    assert.deepEqual(errors, []);
    console.log(
      `PASS offline ${
        mobile ? 'mobile 360x740 touch/dark/reduced motion' : 'desktop 1280x800 light'
      }: chapters, inspection, keyboard, mobile strip, layout, theme and API`,
    );
    await context.close();
  }
} finally {
  await browser.close();
}
