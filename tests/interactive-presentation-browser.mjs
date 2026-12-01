import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/home/mathis/openclaw-workspace/option-pricing-workbench/web/node_modules/playwright-core');
const base=process.env.BASE_URL||'http://127.0.0.1:18929';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--renderer-process-limit=2']});
let checks=0;const ok=(v,m)=>{assert.ok(v,m);checks++;};
const sourceOrder=[1,2,3,4,5,6,7,9,10,11,12,14,15,8,16,17];
try{
 const page=await browser.newPage({viewport:{width:1440,height:1000}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const pendingAssets=new Map(),networkIssues=[],consoleErrors=[];
 page.on('request',request=>{if(['document','script'].includes(request.resourceType())||request.url().includes('presentation-data.json'))pendingAssets.set(request,{url:request.url(),type:request.resourceType(),started:Date.now()});});
 page.on('response',response=>{const record=pendingAssets.get(response.request());if(record)Object.assign(record,{status:response.status(),contentType:response.headers()['content-type'],cache:response.headers()['cf-cache-status']});if(response.status()>=400)networkIssues.push({url:response.url(),status:response.status()});});
 page.on('requestfinished',request=>pendingAssets.delete(request));
 page.on('requestfailed',request=>{networkIssues.push({url:request.url(),error:request.failure()?.errorText});pendingAssets.delete(request);});
 page.on('console',message=>{if(message.type()==='error')consoleErrors.push(message.text());});
 const assetResponse=await page.request.get(base+'/presentation-data.json');ok(assetResponse.ok(),'slide manifest available');const data=await assetResponse.json();
 ok(data.slides.length===17,'16 retained source slides and one numbered finance slide');
 assert.deepEqual(data.includedSourceSlides,sourceOrder);checks++;
 assert.deepEqual(data.slides.filter(s=>s.sourceNumber).map(s=>s.sourceNumber),sourceOrder);checks++;
 assert.deepEqual(data.slides.map(s=>s.number),Array.from({length:17},(_,i)=>i+1));checks++;
 assert.deepEqual(data.slides.map(s=>s.pdfPage),[1,2,3,4,5,6,7,8,9,10,11,12,13,16,17,18,19]);checks++;
 ok(data.slides.every(s=>!s.hidden),'no excluded or hidden slides enter playback');
 ok(data.slides[12].kind==='finance'&&data.slides[12].sourceNumber===null,'slide13 is the interactive Cham finance page');
 ok(data.slides[15].title==='Q&A'&&data.slides[16].title==='Anhang: Quellen und Annahmen','Q&A precedes the source appendix');
 ok(data.slides[14].title==='Roadmap','existing Roadmap is retained before Q&A');
 const sourceText=n=>data.slides.find(s=>s.sourceNumber===n).text.join(' ').replace(/[’'\s]/g,'');
 ok(sourceText(5).includes('134977')&&sourceText(5).includes('62454')&&sourceText(5).includes('KantonZug'),'updated Zug market figures');
 ok(sourceText(6).includes('9800'),'updated Zug EV estimate');
 ok(sourceText(12).includes('Papieri')&&sourceText(12).includes('270'),'updated Papieri building case');
 ok(sourceText(3).includes('24-625-303'),'previously supplied student number retained');
 ok(!JSON.stringify(data).includes('FlexRide'),'no template brand in manifest or reading text');
 ok(!data.slides.some(s=>s.title.includes('So wird geladen')),'charging-case slide removed by title');
 for(const ext of ['svg','png'])ok((await page.request.get(base+`/assets/slides/slide-18.${ext}`)).status()===404,'obsolete numbered artwork is not published: '+ext);
 ok(data.slides.every(s=>/\.png\?v=/.test(s.image)),'player uses stable native-PDF raster images');
 const waitArtwork=()=>page.locator('.deck-artwork').evaluate(async img=>{await img.decode();return img.naturalWidth>0&&img.naturalHeight>0;});
 const jump=async i=>{await page.locator('[data-action="overview"]').click();await page.locator(`[data-slide-jump="${i}"]`).click();if(data.slides[i].kind!=='finance')await waitArtwork();};
 const fee=()=>page.locator('[data-finance-key="feePerBox"]');
 await page.goto(base+'/finanzen/');await fee().waitFor();
 ok(await page.locator('[data-finance-preset]').inputValue()==='cham','finance page defaults to Cham');
 ok((await page.locator('.finance-kpis').innerText()).includes('17’400'),'Cham baseline investment');
 ok((await page.locator('.finance-kpis').innerText()).includes('4’808'),'Cham baseline annual cash');
 ok(!/Akquise für die Liegenschaft|Öffentliches AC-Laden/.test(await page.locator('.finance').textContent()),'requested finance labels and public AC comparison removed');
 ok(await page.locator('[data-finance-key="publicPrice"]').count()===0,'public AC price control removed');
 const chart=await page.locator('.finance-chart').innerHTML();await fee().fill('75');
 ok((await page.locator('.finance-kpis').innerText()).includes('6’248'),'fee updates financial result');
 ok(chart!==await page.locator('.finance-chart').innerHTML(),'financial chart changes live');
 await fee().fill('-1');ok(await fee().getAttribute('aria-invalid')==='true','negative fee rejected');
 await fee().fill('75');await page.reload();await fee().waitFor();ok(await fee().inputValue()==='75','standalone Cham scenario persists');
 await page.goto(base+'/praesentation/');await page.waitForFunction(()=>window.voltoPresentationReady);
 ok(await page.locator('.deck-overview [data-slide-jump]').count()===17,'all 17 revised slides selectable');
 ok(!(await page.locator('.deck-overview').textContent()).includes('ausgeblendet'),'no excluded slide appears as a hidden overview entry');
 for(let i=0;i<data.slides.length;i++){
  await jump(i);const s=data.slides[i];
  if(s.kind==='finance'){
   ok(await page.locator('.deck-lab').isVisible(),'numbered finance slide opens live calculator');
   ok(await page.locator('[data-finance-preset]').inputValue()==='cham','presentation finance defaults to Cham');
   ok(await fee().inputValue()==='55','ordinary presentation starts with base Cham assumptions');
   ok((await page.locator('.deck-count').innerText()).includes('13'),'live finance has its own slide number');
   continue;
  }
  ok(await page.locator('.deck-slide').getAttribute('data-slide')===String(i),'select slide '+s.number);
  ok(await page.locator('.deck-artwork').getAttribute('src')===s.image,'correct rendered artwork '+s.number);
  ok(await waitArtwork(),'artwork decodes '+s.number);
  const bounds=await page.locator('.deck-stage').evaluate(e=>{const a=e.querySelector('img').getBoundingClientRect(),b=e.getBoundingClientRect();return {inside:a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1,ratio:a.width/a.height};});
  ok(bounds.inside&&Math.abs(bounds.ratio-16/9)<.01,'uncropped 16:9 artwork '+s.number);
  assert.deepEqual(await page.locator('.deck-reading>p').allTextContents(),s.text,'accessible native text '+s.number);checks++;
  ok(await page.locator('.deck-reading table').count()===(s.charts||[]).length,'chart tables available '+s.number);
  for(let c=0;c<(s.charts||[]).length;c++)ok(await page.locator('.deck-reading table').nth(c).locator('tbody tr').count()===s.charts[c].series.length,'every retained chart series available '+s.number);
  if(process.env.SCREENSHOTS)await page.locator('.deck-stage').screenshot({path:`/tmp/volto-revision-slide-${String(s.number).padStart(2,'0')}.png`});
 }
 await jump(11);await page.locator('.deck-stage').focus();await page.keyboard.press('ArrowRight');
 ok(await page.locator('.deck-lab').isVisible(),'keyboard enters finance 13');
 await page.keyboard.press('ArrowRight');ok(await page.locator('.deck-slide').getAttribute('data-slide')==='13','keyboard continues through finance to slide 14');
 await page.keyboard.press('ArrowLeft');ok(await page.locator('.deck-lab').isVisible(),'keyboard reenters finance 13');
 await page.keyboard.press('ArrowLeft');ok(await page.locator('.deck-slide').getAttribute('data-slide')==='11','keyboard continues back to static 12');
 await page.locator('[data-action="read"]').click();
 ok(await page.locator('.deck-reading').isVisible(),'read mode opens');
 ok(await page.locator('.deck-reading table tbody tr').count()===data.slides[11].charts[0].series.length,'retained finance source chart remains accessible');
 await page.locator('[data-action="read"]').click();ok(!(await page.locator('.deck-reading').isVisible()),'read mode closes');
 await page.locator('[data-action="next"]').click();ok(await page.locator('.deck-lab').isVisible(),'next from static finance12 enters live 13');
 await fee().focus();await page.keyboard.press('ArrowRight');ok(await page.locator('.deck-lab').isVisible(),'input arrows do not navigate slides');
 const labChart=await page.locator('.deck-lab .finance-chart').innerHTML();await fee().fill('35');
 ok((await page.locator('.deck-lab .finance-kpis').innerText()).includes('3’368'),'lab recalculates Cham annual cash');
 ok(labChart!==await page.locator('.deck-lab .finance-chart').innerHTML(),'lab chart updates live');
 await page.locator('[data-finance-reset]').click();ok(await fee().inputValue()==='55','reset restores Cham assumptions');
 await page.locator('[data-action="next"]').click();ok(await page.locator('.deck-slide').getAttribute('data-slide')==='13','next from finance resumes web14');
 await page.locator('[data-action="prev"]').click();ok(await page.locator('.deck-lab').isVisible(),'previous from web14 returns live 13');
 await page.keyboard.press('Escape');ok(!(await page.locator('.deck-lab').isVisible()),'Escape closes live finance');
 ok(await page.locator('.deck-stage').evaluate(e=>e===document.activeElement),'close returns focus to slide');
 await page.locator('[data-action="fullscreen"]').click();ok(await page.locator('.deck').evaluate(e=>e.classList.contains('deck-expanded')),'fullscreen enters');
 await page.locator('.deck-stage').focus();await page.keyboard.press('Home');ok(await page.locator('.deck-slide').getAttribute('data-slide')==='0','Home selects first slide');
 await page.keyboard.press('End');ok(await page.locator('.deck-slide').getAttribute('data-slide')==='16','End reaches appendix17');
 await page.locator('[data-action="finance"]').click();ok(await page.locator('.deck-lab').isVisible(),'finance also works fullscreen');
 await page.keyboard.press('Escape');await page.waitForFunction(()=>!document.querySelector('.deck').classList.contains('deck-expanded'));
 ok(await page.locator('.deck-lab').isVisible(),'Escape exits fullscreen without changing the current finance slide');
 for(const width of [360,768,1440]){
  await page.setViewportSize({width,height:1000});
  for(const route of ['/finanzen/','/praesentation/','/']){
   try{
    await page.goto(base+route);await page.waitForSelector(route==='/finanzen/'?'.finance-chart':'.deck-artwork');
   }catch(error){
    console.error('Responsive page loading diagnostics',JSON.stringify({width,route,pendingAssets:[...pendingAssets.values()],networkIssues,consoleErrors,pageState:await page.evaluate(()=>({url:location.href,ready:document.readyState,presentationReady:window.voltoPresentationReady,placeholder:document.querySelector('[data-presentation]')?.textContent}))},null,2));
    throw error;
   }
   ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),route+' fits width '+width);
   if(route!=='/finanzen/'){
    ok(await waitArtwork(),'embedded artwork loads '+route+' '+width);
    await page.locator('[data-action="read"]').click();ok(await page.locator('.deck-reading').isVisible(),'read mode available '+route+' '+width);
    ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'read mode no horizontal overflow '+route+' '+width);
    await page.locator('[data-action="read"]').click();await page.locator('[data-action="finance"]').click();
    ok(await fee().isVisible(),'Cham controls visible '+route+' '+width);
    ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'finance no horizontal overflow '+route+' '+width);
    await page.locator('[data-action="prev"]').click();
   }
  }
 }
 await page.goto(base+'/finanzen/');await fee().waitFor();await page.locator('[data-finance-key="evShare"]').fill('0');
 ok((await page.locator('.finance-kpis').innerText()).includes('Nicht erreicht'),'zero EV handled');ok(!/NaN|Infinity/.test(await page.locator('.finance').innerText()),'no invalid numbers');await page.locator('[data-finance-reset]').click();
 await page.setViewportSize({width:1280,height:900});await page.goto(base+'/praesentation/?print=1');await page.waitForFunction(()=>window.voltoPresentationReady);
 ok(await page.locator('.deck-stage').count()===19,'print route includes 17 numbered pages and 2 supplements');
 // Decode each visible page rather than retaining19 full-size decoded bitmaps
 // simultaneously; Chromium may evict offscreen images from its decode cache.
 for(const artwork of await page.locator('.deck-artwork').all()){
  await artwork.scrollIntoViewIfNeeded();
  ok(await artwork.evaluate(async img=>{await img.decode();return img.naturalWidth>0;}),'print page artwork decodes when viewed');
 }
 await page.goto(base+'/praesentation/');await page.waitForFunction(()=>window.voltoPresentationReady);
 for(const ext of ['pdf','pptx']){
  const link=page.locator(`.deck-downloads a[href*=".${ext}"]`);const [download]=await Promise.all([page.waitForEvent('download'),link.click()]);const body=await fs.readFile(await download.path());
  ok(body.length>20000,ext+' real download nonempty');ok(body.subarray(0,ext==='pdf'?4:2).toString()===(ext==='pdf'?'%PDF':'PK'),ext+' actual format');
  ok(download.suggestedFilename()===`VoltoShare-Praesentation.${ext}`,ext+' download filename');
  ok(body.equals(await fs.readFile(new URL(`../website-src/downloads/VoltoShare-Praesentation.${ext}`,import.meta.url))),ext+' downloaded bytes match the reviewed native export');
 }
 ok(errors.length===0,'no JavaScript errors: '+errors.join(';'));
 console.log(`PASS ${checks} revised presentation/finance browser checks on ${base}`);
}finally{await browser.close();}
