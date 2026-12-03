/** Focused acceptance for the December Zug/Papieri case revision.
 * Run after building/serving the website; CHECK_DOWNLOADS=1 also verifies the
 * delivered PDF/PPTX bytes against the reviewed local native exports.
 */
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {calculateFinance} from '../website-src/finance-model.mjs';

const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/home/mathis/openclaw-workspace/option-pricing-workbench/web/node_modules/playwright-core');
const base=(process.env.BASE_URL||'http://127.0.0.1:18929').replace(/\/$/,'');
const browser=await chromium.launch({
  executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,
  args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--renderer-process-limit=2'],
});
let checks=0;
const ok=(value,message)=>{assert.ok(value,message);checks++;};
const equal=(actual,expected,message)=>{assert.deepEqual(actual,expected,message);checks++;};
const money=new Intl.NumberFormat('de-CH',{maximumFractionDigits:0});
const chf=value=>`CHF ${money.format(value).replace(/'/g,'’')}`;
const sourceOrder=[1,2,3,4,5,6,7,9,10,11,12,15,8,16,17];
const expectedPages=[1,2,3,4,5,6,7,8,9,10,11,12,15,16,17,18];
const baseline=calculateFinance({preset:'cham'});

try {
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  const response=await page.request.get(`${base}/presentation-data.json`);
  ok(response.ok(),'presentation manifest is available');
  const data=await response.json();
  equal(data.slides.length,16,'16 numbered slides after deleting the old Zurich case');
  equal(data.pdfPageCount,18,'18 export pages including two finance supplements');
  equal(data.includedSourceSlides,sourceOrder,'only the authorized source sequence remains');
  equal(data.slides.map(slide=>slide.number),Array.from({length:16},(_,i)=>i+1),'numbering is continuous');
  equal(data.slides.map(slide=>slide.pdfPage),expectedPages,'numbered slide to PDF page mapping');
  equal(data.supplementPages.map(slide=>slide.pdfPage),[13,14],'finance supplements follow case page12');
  ok(data.slides.every(slide=>slide.hidden===false),'no hidden slide enters playback');
  equal(data.slides[11].kind,'finance','slide12 is the retained interactive financial case');
  equal(data.slides[11].title,'Wirtschaftlichkeit im Case Papieri','finance title follows request');
  equal(data.slides[13].title,'Roadmap','Roadmap remains immediately before Q&A');
  equal(data.slides[14].title,'Q&A','Q&A is numbered15');
  equal(data.slides[15].title,'Anhang: Quellen und Annahmen','appendix is numbered16');
  ok(!data.slides.some(slide=>slide.sourceNumber===14),'old Zurich financial slide is removed');
  ok(data.slides.every(slide=>/\.png\?v=/.test(slide.image)),'all artwork is versioned native-rendered PNG');

  const waitReady=()=>page.waitForFunction(()=>window.voltoPresentationReady===true);
  const artwork=()=>page.locator('.deck-artwork');
  const decode=()=>artwork().evaluate(async img=>{await img.decode();return img.naturalWidth>0&&img.naturalHeight>0;});
  const subscription=()=>page.locator('[data-finance-key="subscription"]');
  async function waitSlide(index) {
    if(data.slides[index].kind==='finance') {
      await page.locator('.deck-lab').waitFor({state:'visible'});
      await subscription().waitFor({state:'visible'});
    } else {
      await page.waitForFunction(index=>document.querySelector('.deck-slide')?.dataset.slide===String(index),index);
      await decode();
    }
  }
  async function jump(index) {
    await page.locator('[data-action="overview"]').click();
    await page.locator(`[data-slide-jump="${index}"]`).click();
    await waitSlide(index);
  }
  async function assertKpis(result,context) {
    const values=await page.locator('.finance-kpis .finance-kpi strong').allTextContents();
    equal(values[0],chf(result.investment),`${context}: investment matches shared engine`);
    equal(values[1],chf(result.annualCash),`${context}: annual cash matches shared engine`);
    ok(!/NaN|Infinity/.test(values.join(' ')),`${context}: KPIs are finite`);
  }

  await page.goto(`${base}/praesentation/`);
  await waitReady();
  equal(await page.locator('.deck-overview [data-slide-jump]').count(),16,'all16 slides are selectable');
  for(let index=0;index<data.slides.length;index++) {
    const slide=data.slides[index];
    await jump(index);
    if(slide.kind==='finance') {
      equal(await page.locator('.deck-lab-heading h2').innerText(),'Wirtschaftlichkeit im Case Papieri','live finance title matches export');
      equal((await page.locator('.deck-lab-number').innerText()).trim(),'12','live finance footer is numbered12');
      equal(await subscription().inputValue(),'55','ordinary entry starts at CHF55 per participating apartment');
      await assertKpis(baseline,'initial presentation');
      if(process.env.SCREENSHOTS==='1')await page.locator('.deck-lab').screenshot({path:'/tmp/volto-papieri-live.png'});
      continue;
    }
    equal(await artwork().getAttribute('src'),slide.image,`slide${slide.number}: correct artwork`);
    ok(await decode(),`slide${slide.number}: image decodes`);
    equal(await page.locator('.deck-reading>p').allTextContents(),slide.text,`slide${slide.number}: accessible transcript matches native slide`);
    equal(await page.locator('.deck-reading table').count(),(slide.charts||[]).length,`slide${slide.number}: chart tables remain accessible`);
    const dimensions=await artwork().evaluate(img=>{const a=img.getBoundingClientRect(),b=img.closest('.deck-stage').getBoundingClientRect();return {ratio:a.width/a.height,inside:a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1};});
    ok(dimensions.inside&&Math.abs(dimensions.ratio-16/9)<0.01,`slide${slide.number}: artwork fits uncropped at16:9`);
  }

  // The deleted old slide must not leave a navigation gap around live finance.
  await jump(10);
  await page.locator('.deck-stage').focus();
  await page.keyboard.press('ArrowRight');await waitSlide(11);
  ok(await page.locator('.deck-lab').isVisible(),'keyboard11 → live12');
  await page.keyboard.press('ArrowRight');await waitSlide(12);
  equal(await page.locator('.deck-slide').getAttribute('data-slide'),'12','keyboard12 → static13');
  await page.keyboard.press('ArrowLeft');await waitSlide(11);
  ok(await page.locator('.deck-lab').isVisible(),'keyboard13 → live12');
  await page.keyboard.press('ArrowLeft');await waitSlide(10);
  equal(await page.locator('.deck-slide').getAttribute('data-slide'),'10','keyboard12 → static11');

  await jump(11);
  const originalChart=await page.locator('.deck-lab .finance-chart').innerHTML();
  await subscription().fill('65');
  await assertKpis(calculateFinance({preset:'cham',values:{subscription:65}}),'edited subscription');
  ok(originalChart!==await page.locator('.deck-lab .finance-chart').innerHTML(),'subscription edit redraws cashflow');
  await subscription().focus();await page.keyboard.press('ArrowRight');
  ok(await page.locator('.deck-lab').isVisible(),'editing input does not navigate slides');
  await page.locator('[data-finance-reset]').click();
  equal(await subscription().inputValue(),'55','reset restores CHF55 subscription');
  await assertKpis(baseline,'reset presentation');
  await page.locator('[data-finance-panel="advanced"]').click();
  ok(await page.locator('[data-finance-key="publicPrice"]').isVisible(),'external charging price is an explicit comparison assumption');
  await page.locator('[data-finance-panel="scenario"]').click();

  await page.setViewportSize({width:360,height:800});
  await jump(10);
  await page.locator('[data-action="read"]').click();
  ok(await page.locator('.deck-reading').isVisible(),'mobile reading mode is available');
  ok((await page.locator('.deck-reading').innerText()).includes('Papieri'),'mobile reading shows Papieri case');
  ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile reading has no horizontal page overflow');
  await page.locator('[data-action="read"]').click();
  await jump(11);
  ok(await subscription().isVisible(),'mobile live finance controls remain available');
  ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'mobile finance has no horizontal page overflow');

  await page.setViewportSize({width:1440,height:1000});
  await page.goto(`${base}/finanzen/`);await subscription().waitFor();
  equal(await page.locator('[data-finance-preset]').inputValue(),'cham','standalone finance defaults to the Papieri case');
  await page.locator('[data-finance-reset]').click();
  await assertKpis(baseline,'standalone finance');

  await page.goto(`${base}/praesentation/?print=1`);await waitReady();
  equal(await page.locator('.deck-stage').count(),18,'print includes all16 slides and both supplements');
  for(const img of await artwork().all()) {
    await img.scrollIntoViewIfNeeded();
    ok(await img.evaluate(async element=>{await element.decode();return element.naturalWidth>0;}),'print artwork decodes');
  }

  if(process.env.CHECK_DOWNLOADS==='1') {
    await page.goto(`${base}/praesentation/`);await waitReady();
    for(const ext of ['pdf','pptx']) {
      const link=page.locator(`.deck-downloads a[href*=".${ext}"]`);
      const [download]=await Promise.all([page.waitForEvent('download'),link.click()]);
      const body=await fs.readFile(await download.path());
      equal(download.suggestedFilename(),`VoltoShare-Praesentation.${ext}`,`${ext}: download filename`);
      ok(body.length>20000,`${ext}: real nonempty download`);
      equal(body.subarray(0,ext==='pdf'?4:2).toString(),ext==='pdf'?'%PDF':'PK',`${ext}: file format`);
      ok(body.equals(await fs.readFile(new URL(`../website-src/downloads/VoltoShare-Praesentation.${ext}`,import.meta.url))),`${ext}: delivered bytes match reviewed native export`);
    }
  }
  equal(errors,[],'no browser JavaScript errors');
  console.log(`PASS ${checks} Papieri presentation browser checks on ${base}`);
} finally {
  await browser.close();
}
