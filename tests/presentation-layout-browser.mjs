/** Visual-layout acceptance for the current 16-slide /18-page deck.
 * SCREENSHOTS=1 captures whole viewports (not scrolled element screenshots).
 * Geometry checks complement, rather than replace, inspection of those images.
 */
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import fs from 'node:fs/promises';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/home/mathis/openclaw-workspace/option-pricing-workbench/web/node_modules/playwright-core');
const base=(process.env.BASE_URL||'http://127.0.0.1:18929').replace(/\/$/,'');
const screenshotDir=process.env.SCREENSHOT_DIR||'/tmp/volto-layout-review';
const screenshots=process.env.SCREENSHOTS==='1';
if(screenshots)await fs.mkdir(screenshotDir,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--renderer-process-limit=2']});
let checks=0;
const ok=(value,label)=>{assert.ok(value,label);checks++;};
const near=(a,b,tolerance=2)=>Math.abs(a-b)<=tolerance;
const inside=(a,b,tolerance=2)=>a.x>=b.x-tolerance&&a.y>=b.y-tolerance&&a.x+a.width<=b.x+b.width+tolerance&&a.y+a.height<=b.y+b.height+tolerance;
const intersects=(a,b)=>a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y;
try {
 const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const manifest=await (await page.request.get(`${base}/presentation-data.json`)).json();
 ok(manifest.slides.length===16&&manifest.pdfPageCount===18,'active deck remains16 numbered slides and18 native pages');
 const financeIndex=manifest.slides.findIndex(s=>s.kind==='finance');ok(financeIndex>=0,'financial case exists');
 const ready=()=>page.waitForFunction(()=>window.voltoPresentationReady===true);
 async function waitSlide(index){
  await page.waitForFunction(n=>parseInt(document.querySelector('.deck-count')?.textContent,10)===n,index+1);
  if(index===financeIndex)await page.locator('.deck-lab').waitFor({state:'visible'});
  else await page.locator('.deck-artwork').evaluate(async image=>{await image.decode();});
 }
 async function jump(index){await page.locator('[data-action="overview"]').click();await page.locator(`[data-slide-jump="${index}"]`).click();await waitSlide(index);}
 const frame=()=>page.locator('.deck-lab:visible,.deck-stage:visible').boundingBox();
 async function capture(name){if(screenshots)await page.screenshot({path:`${screenshotDir}/${name}.png`});}
 async function checkLive(expected,label){
  for(const selector of ['.deck-lab-heading h2','.finance-kpis','.finance-chart','.finance-quick','.finance-slide-tools','.deck-lab-footer','.deck-lab-number']){
   const box=await page.locator(selector).boundingBox();ok(box&&inside(box,expected),`${label}: ${selector} remains inside16:9 canvas`);
  }
  ok(await page.locator('.finance-slide-content').evaluate(e=>e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1),`${label}: primary finance canvas needs no scrolling`);
  const left=expected.x+expected.width*.65/(40/3);
  for(const selector of ['.deck-lab-heading h2','.finance-kpis','.finance-quick','.deck-lab-footer']){
   const box=await page.locator(selector).boundingBox();ok(near(box.x,left),`${label}: ${selector} shares0.65in left grid`);
  }
  const footer=await page.locator('.deck-lab-footer').boundingBox();
  const tools=await page.locator('.finance-slide-tools').boundingBox();
  ok(tools.y+tools.height<footer.y,`${label}: finance controls do not collide with footer`);
  const number=await page.locator('.deck-lab-number').boundingBox();
  ok(near(number.x+number.width,expected.x+expected.width*12.68/(40/3)),`${label}: number shares native right edge`);
 }
 for(const size of [{width:1280,height:720},{width:1440,height:900}]){
  await page.setViewportSize(size);await page.goto(`${base}/praesentation/`);await ready();
  await page.locator('[data-action="fullscreen"]').click();await page.waitForFunction(()=>document.querySelector('.deck').classList.contains('deck-expanded'));
  await page.evaluate(()=>document.activeElement?.blur());await page.mouse.move(size.width/2,size.height/2);
  await page.waitForTimeout(1700);
  const width=Math.min(size.width,size.height*16/9),height=width*9/16;
  const expected={x:(size.width-width)/2,y:(size.height-height)/2,width,height};
  for(let i=0;i<manifest.slides.length;i++){
   if(i){await page.evaluate(()=>document.activeElement?.blur());await page.keyboard.press('ArrowRight');}
   await waitSlide(i);const actual=await frame();const label=`${size.width}×${size.height}, slide${i+1}`;
   ok(['x','y','width','height'].every(k=>near(actual[k],expected[k])),`${label}: equal centered static/live frame`);
   ok(await page.locator('.deck').evaluate(e=>e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1),`${label}: no fullscreen overflow`);
   if(i===financeIndex)await checkLive(expected,label);
   else ok((await page.locator('.deck-artwork').getAttribute('src'))===manifest.slides[i].image,`${label}: correct decoded artwork`);
   await capture(`${size.width}-slide-${String(i+1).padStart(2,'0')}`);
  }
  // Rehearse backwards across the live/static boundary as well.
  for(let i=manifest.slides.length-2;i>=0;i--){await page.evaluate(()=>document.activeElement?.blur());await page.keyboard.press('ArrowLeft');await waitSlide(i);ok((await frame()).width>0,`${size.width}: backward slide${i+1}`);}
  await page.keyboard.press('Escape');
 }
 for(const size of [{width:360,height:800},{width:768,height:1024}]){
  await page.setViewportSize(size);await page.goto(`${base}/praesentation/`);await ready();
  await jump(financeIndex-1);await page.locator('[data-action="read"]').click();
  const reading=page.locator('.deck-reading');ok(await reading.isVisible(),`${size.width}: readable static transcript available`);
  ok(parseFloat(await reading.evaluate(e=>getComputedStyle(e).fontSize))>=16,`${size.width}: transcript text is readable`);
  ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`${size.width}: no page overflow in reading mode`);
  await reading.scrollIntoViewIfNeeded();await capture(`${size.width}-reading`);
  await page.locator('[data-action="read"]').click();await jump(financeIndex);await page.locator('.deck').scrollIntoViewIfNeeded();
  ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`${size.width}: no page overflow in live view`);
  const canvas=await page.locator('.deck-canvas').boundingBox();
  const controls=await page.locator('.deck-controls').boundingBox();
  ok(!intersects(controls,canvas),`${size.width}: navigation targets sit outside the slide artwork`);
  const mobileFinance=page.locator('.deck-mobile-finance');
  ok(await mobileFinance.isVisible(),`${size.width}: readable standalone finance route is offered`);
  const financeLink=mobileFinance.locator('a').or(page.locator('a.deck-mobile-finance'));
  ok((await financeLink.first().getAttribute('href')).startsWith('/finanzen/'),`${size.width}: finance link leads to responsive calculator`);
  ok(parseFloat(await financeLink.first().evaluate(e=>getComputedStyle(e).fontSize))>=16,`${size.width}: finance link has readable text`);
  const number=await page.locator('.deck-lab-number').boundingBox();
  for(const arrow of await page.locator('.deck-controls svg').all()){
   const rect=await arrow.boundingBox();ok(!intersects(rect,number),`${size.width}: painted navigation arrow does not obscure slide number`);
  }
  await capture(`${size.width}-live`);
  const liveRead=page.locator('[data-action="read"]');
  ok(await liveRead.isVisible(),`${size.width}: live finance retains reading control`);
  await liveRead.click();
  ok(await reading.isVisible(),`${size.width}: live financial transcript opens`);
  ok((await reading.innerText()).includes('Papieri'),`${size.width}: live transcript matches the case`);
  await reading.scrollIntoViewIfNeeded();await capture(`${size.width}-live-reading`);
 }
 ok(errors.length===0,`no browser errors: ${errors.join('; ')}`);
 console.log(`PASS ${checks} presentation layout checks${screenshots?`; whole-viewport captures: ${screenshotDir}`:''}`);
} finally {await browser.close();}
