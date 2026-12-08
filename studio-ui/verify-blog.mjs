// node studio-ui/verify-blog.mjs GENERATED_SITE SCREENSHOT_DIR [SOURCE_JSON]
import assert from 'node:assert/strict';
import { mkdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';

const [site, shots, source] = process.argv.slice(2);
if (!site || !shots) throw Error('Usage: verify-blog.mjs GENERATED_SITE SCREENSHOT_DIR [SOURCE_JSON]');
const spec = JSON.parse(await readFile(source || new URL('../examples/blog/site.json', import.meta.url), 'utf8'));
const url = (...segments) => pathToFileURL(path.resolve(site, ...segments, 'index.html')).href;
const postURL = p => url('posts', p.slug);
const archiveURL = slug => url('categories', slug);
await mkdir(shots, {recursive:true});
const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || (process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : '/usr/bin/chromium')});
try {
  for (const [name, width, height, theme] of [['desktop',1440,900,'light'], ['phone',390,844,'light'], ['small-phone',320,740,'dark']]) {
    const mobile = width < 600;
    const ctx = await browser.newContext({viewport:{width,height}, isMobile:mobile, hasTouch:mobile, colorScheme:theme, offline:true, reducedMotion:'reduce'});
    const page = await ctx.newPage();
    const errors = [];
    page.on('request', r => { if (!r.url().startsWith('file:')) errors.push(r.url()); });
    page.on('pageerror', e => errors.push(e.message));
    page.on('requestfailed', r => errors.push(r.url()));
    const fit = async () => {
      const layout = await page.evaluate(() => [innerWidth, document.documentElement.clientWidth, document.documentElement.scrollWidth]);
      assert.deepEqual(layout,[width,width,width],`${name}: ${page.url()} has incorrect viewport or horizontal overflow (${layout})`);
      assert.equal(await page.locator('h1').count(),1);
    };
    const listing = async expected => {
      const boxes=await page.locator('.story-card').evaluateAll(cards=>cards.map(card=>{
        const title=card.querySelector('.story-title');
        if(title.clientWidth < card.clientWidth*.65) throw Error('Collapsed card text column');
        const y=s=>Math.round(card.querySelector(s).getBoundingClientRect().top);
        return [Math.round(card.getBoundingClientRect().top),y('.story-title'),y('.story-dek'),y('.story-foot')];
      }));
      assert.equal(boxes.length,expected.length);
      for (let i=1;i<boxes.length;i++) if(boxes[i][0]===boxes[i-1][0])
        assert.deepEqual(boxes[i],boxes[i-1],`Unaligned story rows: ${page.url()}`);
      const hrefs = await page.locator('a').evaluateAll(as=>as.map(a=>a.href));
      assert.deepEqual(hrefs.filter(h=>h.includes('/posts/')).sort(), expected.map(postURL).sort(), `Wrong listing at ${page.url()}`);
    };
    const follow = async target => {
      const links = page.getByRole('link');
      const index = await links.evaluateAll((as,t)=>as.findIndex(a=>a.href===t),target);
      assert.notEqual(index,-1,`Missing link to ${target} on ${page.url()}`);
      if (mobile) await links.nth(index).tap();
      else if (target.includes('/posts/')) { await links.nth(index).focus(); await page.keyboard.press('Enter'); }
      else await links.nth(index).click();
      await page.waitForURL(target);
      await fit();
    };
    const snap = label => page.screenshot({path:path.join(shots,`${name}-${label}.png`), fullPage:true});
    await page.goto(url());
    await fit(); await listing(spec.posts); await snap('home');
    const map = page.locator('.signal-map');
    if (await map.count()) {
      const hubs = map.locator('.signal-hubs button');
      const visible = () => page.locator('.story-card:visible .story-title a').evaluateAll(as => as.map(a => a.href));
      const all = map.locator('[data-hub=""]');
      const pairs = new Map();
      for (const [a] of Object.entries(spec.categories)) for (const b of Object.keys(spec.categories)) {
        if (a >= b) continue;
        const shared = spec.posts.filter(p => p.categories.includes(a) && p.categories.includes(b)).length;
        if (shared) pairs.set(`${a} ${b}`, shared);
      }
      assert.deepEqual(new Map(await map.locator('path').evaluateAll(paths => paths.map(p => {
        if (!(p.getTotalLength() > 0)) throw Error('Missing edge geometry');
        return [p.dataset.pair, Number(p.dataset.shared)];
      }))), pairs);
      assert.equal(await hubs.count(), Object.keys(spec.categories).length);
      for (const hub of await hubs.all()) {
        const slug = await hub.getAttribute('data-hub');
        const matching = spec.posts.filter(p => p.categories.includes(slug));
        assert.equal(await hub.locator('b').innerText(), String(matching.length));
        await page.emulateMedia({reducedMotion:mobile ? 'reduce' : 'no-preference'});
        if (mobile) await hub.focus(); else await hub.hover();
        const traced = map.locator('path.traced');
        assert.deepEqual((await traced.evaluateAll(ps => ps.map(p => p.dataset.pair))).sort(),
          [...pairs.keys()].filter(pair => pair.split(' ').includes(slug)).sort());
        assert.ok(await traced.evaluateAll((ps, motion) => ps.every(p => getComputedStyle(p).animationName === motion),
          mobile ? 'none' : 'signal-trace'));
        assert.deepEqual(await visible(), spec.posts.map(postURL)); // preview is not a filter
        if (mobile) await hub.tap(); else { await hub.focus(); await page.keyboard.press('Enter'); }
        assert.deepEqual(await visible(), matching.map(postURL));
        const key = page.locator(`.desk-key[data-topic="${slug}"]`);
        if (await key.count()) assert.equal(await key.getAttribute('aria-current'), 'true');
        if (mobile) await all.tap(); else await all.click();
        assert.deepEqual(await visible(), spec.posts.map(postURL));
      }
      await page.emulateMedia({reducedMotion:'reduce'});
      await hubs.last().focus(); await map.screenshot({path:path.join(shots,`${name}-signal-map.png`)});
    }
    const spin = page.getByRole('button', {name:/Reveal a Surprising Finding/});
    if (await spin.count()) {
      await spin.focus(); const seen=new Set(); let previous;
      for(let i=0;i<spec.posts.length+1;i++) {
        await page.keyboard.press('Enter');
        const card=page.locator('.finding-result'), link=card.getByRole('link');
        const href=await link.evaluate(el=>el.href);
        const post=spec.posts.find(p=>postURL(p)===href);
        assert.ok(post); assert.equal(await card.locator('p').innerText(),post.interaction.reveal);
        if(i<spec.posts.length) {assert.ok(!seen.has(href)); seen.add(href);}
        if(previous && spec.posts.length>1) assert.notEqual(href,previous);
        previous=href;
      }
      assert.equal(await spin.evaluate(el=>el.getAnimations({subtree:true}).length),0);
      await fit(); await snap('finding'); await page.reload();
    }
    if (await page.locator('.glass-desk').count()) {
      for(const expanded of [false,true]) {
        if(expanded) await page.locator('.stack-background').first().dblclick({position:{x:6,y:6}});
        for(const stage of await page.locator('.stack-stage').all()) {
          await stage.scrollIntoViewIfNeeded();
          // Sample both sides of each visible edge, not the obscured center of a lower plate.
          const runs=await stage.evaluate(el=>{
            const r=el.getBoundingClientRect(), x=Math.round(r.x+r.width/2), rows=[];
            for(let y=Math.ceil(r.top);y<r.bottom;y++) {
              const slug=document.elementFromPoint(x,y)?.closest('.glass')?.dataset.topic;
              if(slug && slug!==rows.at(-1)?.slug) rows.push({slug,x,y});
            } return rows;
          });
          assert.equal(runs.length,await stage.locator('a.glass').count());
          for(const {slug,x,y} of runs) {
            const key=page.locator(`.desk-key[data-topic="${slug}"]`);
            const before=await stage.locator('a.glass').evaluateAll(as=>as.map(a=>[a.offsetTop,a.offsetLeft,a.getBoundingClientRect().bottom]));
            const activate=()=>mobile ? key.tap() : page.mouse.click(x,y);
            if(!mobile) await page.mouse.move(x,y);
            const count=await page.locator('.story-card:visible').count();
            await activate(); assert.equal(await page.locator('.glass.armed').getAttribute('data-topic'),slug);
            assert.equal(await page.locator('.story-card:visible').count(),count);
            const after=await stage.locator('a.glass').evaluateAll(as=>as.map(a=>[a.offsetTop,a.offsetLeft,a.getBoundingClientRect().bottom]));
            // Mobile scrolling may move the viewport, but never a plate inside the stage.
            assert.deepEqual(after.map(v=>v.slice(0,2)),before.map(v=>v.slice(0,2)));
            const firstChip=await stage.locator('xpath=following-sibling::nav[1]').boundingBox();
            assert.ok(after.every(row=>row[2]+10<=firstChip.y));
            await activate();
            assert.equal(await page.locator('.story-card:visible').count(),spec.posts.filter(p=>p.categories.includes(slug)).length);
            assert.equal(await page.locator('.desk-key[aria-current=true]').getAttribute('data-topic'),slug);
            if (await map.count()) assert.equal(await map.locator('[aria-pressed=true]').getAttribute('data-hub'), slug);
          }
        }
      }
      await page.locator('.all-desks').click(); await page.locator('.stack-background').first().dblclick({position:{x:6,y:6}}); await fit();
    }
    const control = page.getByRole('checkbox', {name:'Separate layers'});
    if (await control.count()) {
      const nav=page.getByRole('navigation',{name:'Optical topic plates'});
      const spacing=()=>nav.evaluate(el=>parseFloat(getComputedStyle(el).rowGap));
      const compact=await spacing(); await control.focus(); await page.keyboard.press('Space');
      assert.ok(await spacing()>compact); await snap('expanded'); await fit();
      await control.uncheck(); assert.equal(await spacing(),compact);
      for(const [slug,label] of Object.entries(spec.categories)) {
        const link=nav.getByRole('link').filter({has:page.getByText(label,{exact:true})});
        const posts=spec.posts.filter(p=>p.categories.includes(slug));
        assert.equal(await link.locator('.topic-count').innerText(),`${posts.length} ${posts.length===1?'post':'posts'}`);
        if(mobile) await link.locator('i').tap(); else { await link.focus(); await page.keyboard.press('Enter'); }
        await page.waitForURL(archiveURL(slug)); await listing(posts); await page.goBack();
      }
    }
    const plate = page.locator('.plate');
    if (await plate.count()) {
      const toggle = plate.getByRole('checkbox');
      const mark = plate.locator('.moving').last();
      const transform = () => mark.evaluate(el => getComputedStyle(el).transform);
      const before = await transform();
      await toggle.focus(); await page.keyboard.press('Space');
      assert.notEqual(await transform(),before);
      await fit(); await snap('active'); await toggle.uncheck(); assert.equal(await transform(),before);
    }
    for (const [category,label] of Object.entries(spec.categories)) {
      await follow(archiveURL(category));
      assert.ok((await page.locator('h1').innerText()).includes(label));
      const expected = spec.posts.filter(p=>p.categories.includes(category));
      await listing(expected); await snap(`archive-${category}`);
      for (const p of expected) {
        await follow(postURL(p));
        assert.equal(await page.locator('h1').innerText(), p.title);
        assert.ok(await page.locator(`body.article.${p.format}`).count());
        const summary = page.locator('details.activity summary');
        const answer = page.getByText(p.interaction.reveal, {exact:true});
        assert.ok(await answer.isHidden());
        await summary.focus(); await page.keyboard.press('Enter');
        assert.ok(await answer.isVisible()); await fit(); await snap(p.slug);
        await page.keyboard.press('Space'); assert.ok(await answer.isHidden());
        await page.goBack(); assert.equal(page.url(),archiveURL(category));
      }
      await follow(url());
    }
    assert.deepEqual(errors,[]);
    console.log(`PASS ${name} ${width}×${height} (${theme}, offline): home, ${Object.keys(spec.categories).length} archives, ${spec.posts.length} articles; listings, navigation, keyboard reveals and widths`);
    await ctx.close();
  }
} finally { await browser.close(); }
