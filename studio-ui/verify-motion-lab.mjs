import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright-core';
const browser = await chromium.launch({args:['--disable-partial-raster','--disable-gpu'],executablePath:process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try {
  const page=await browser.newPage({viewport:{width:1280,height:720},offline:true});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  assert.ok(process.argv.length>2,'Pass a generated lab HTML file');
  for(const file of process.argv.slice(2)){
    await page.goto(pathToFileURL(file).href+'?render=1');
    assert.equal(await page.evaluate(()=>window.__ready),true);
    assert.equal(await page.locator('nav').isVisible(),false);
    assert.ok(await page.evaluate(()=>document.querySelector('header').scrollHeight<=132));
    const seek=t=>page.evaluate(t=>window.__motion.seek(t),t);
    const frames=new Map(), states=new Map();
    for(const t of [0,.6,1.8,2.8,4.4,5.6,6.7,8,2.8,0,6.7,8]){
      await seek(t);
      const image=await page.screenshot();
      const state=await page.locator('main').innerHTML();
      if(frames.has(t)){
        assert.ok(states.get(t)===state,'scene state mismatch '+t);
        assert.ok(frames.get(t).equals(image),'seek pixel mismatch '+t);
      }
      states.set(t,state);
      frames.set(t,image);
    }
    assert.equal(new Set([...frames.values()].map(b=>b.toString('base64'))).size,8);
    assert.equal(await page.locator('#pct').textContent(),'86%');
    assert.ok(await page.evaluate(()=>window.__done()));
    assert.deepEqual(errors,[]);
    console.log('PASS',file);
  }
} finally {await browser.close();}
