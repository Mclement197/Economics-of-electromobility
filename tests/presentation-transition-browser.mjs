import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/home/mathis/openclaw-workspace/option-pricing-workbench/web/node_modules/playwright-core');
const base=process.env.BASE_URL||'http://127.0.0.1:18929';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
let checks=0;
const ok=(condition,label)=>{assert.ok(condition,label);checks++;};
try{
 for(const mode of ['normal','native','fallback'].filter(x=>!process.env.TRANSITION_MODE||x===process.env.TRANSITION_MODE)){
  for(const scenario of ['ready','cancel','supersede'].filter(x=>!process.env.TRANSITION_SCENARIO||x===process.env.TRANSITION_SCENARIO)){
   const context=await browser.newContext({viewport:{width:1280,height:720}});
   if(mode==='fallback')await context.addInitScript(()=>{Element.prototype.requestFullscreen=undefined;});
   const page=await context.newPage();
   // Optional captured pre-fix module proves this regression test fails the
   // former implementation without modifying staging or deployed files.
   if(process.env.PRESENTATION_MODULE)await page.route('**/presentation.mjs',route=>route.fulfill({contentType:'text/javascript',path:process.env.PRESENTATION_MODULE}));
   let release,requested;
   const gate=new Promise(resolve=>release=resolve),requestSeen=new Promise(resolve=>requested=resolve);
   // Delay the preload as well as navigation. A fast local cache must not mask
   // exposing the previous artwork while the destination has not decoded.
   await page.route('**/assets/slides/slide-14.png*',async route=>{requested();await gate;await route.continue().catch(()=>{});});
   const label=`${mode}: ${scenario}`;
   try{
    await page.goto(base+'/praesentation/?live=1',{waitUntil:'domcontentloaded'});
    await page.waitForFunction(()=>window.voltoPresentationReady);
    await requestSeen;
    if(mode!=='normal'){
     await page.locator('[data-action="fullscreen"]').click();
     await page.waitForFunction(()=>document.querySelector('.deck').classList.contains('deck-expanded'));
     ok(await page.evaluate(()=>Boolean(document.fullscreenElement))===(mode==='native'),label+' uses intended fullscreen mode');
    }
    await page.evaluate(()=>{
     window.transitionFrames=[];
     function record(){
      const root=document.querySelector('.deck'),stage=root.querySelector('.deck-stage'),lab=root.querySelector('.deck-lab'),img=stage.querySelector('img');
      const number=Number(root.dataset.currentSlide),staticVisible=!stage.hidden,liveVisible=!lab.hidden;
      window.transitionFrames.push({number,staticVisible,liveVisible,complete:img?.complete&&img.naturalWidth>0,source:img?.currentSrc,declared:img?.src});
      window.transitionFrameRequest=requestAnimationFrame(record);
     }
     record();
    });
    await page.locator('[data-action="next"]').click();
    await page.waitForTimeout(120);
    ok(await page.locator('.deck-lab').isVisible(),label+' keeps finance visible while destination image is pending');
    ok(await page.locator('.deck').getAttribute('data-current-slide')==='13',label+' keeps visible numbering on finance until destination is ready');
    if(scenario==='cancel'){
     // Reverse a pending step: the pending destination must never appear later.
     await page.locator('.deck-lab').focus();await page.keyboard.press('ArrowLeft');
    }else if(scenario==='supersede'){
     await page.locator('.deck-lab').focus();await page.keyboard.press('ArrowRight');
     await page.waitForFunction(()=>document.querySelector('.deck').dataset.currentSlide==='15');
    }
    release();
    const destination=scenario==='ready'?14:scenario==='cancel'?13:15;
    await page.waitForFunction(number=>document.querySelector('.deck').dataset.currentSlide===String(number),destination);
    await page.waitForTimeout(200);
    const frames=await page.evaluate(()=>{cancelAnimationFrame(window.transitionFrameRequest);return window.transitionFrames;});
    ok(frames.length>=4,label+' samples actual animation frames during the pending transition');
    const allowed=scenario==='ready'?[13,14]:scenario==='cancel'?[13]:[13,15];
    ok(frames.every(f=>allowed.includes(f.number)),label+' never commits an intermediate or superseded slide');
    ok(frames.every(f=>f.liveVisible!==f.staticVisible),label+' shows exactly one slide surface at every sampled frame');
    ok(frames.every(f=>f.number===13?f.liveVisible:f.staticVisible),label+' displayed surface and slide number always agree');
    ok(frames.filter(f=>f.staticVisible).every(f=>f.complete&&f.source===f.declared&&new URL(f.source).pathname.endsWith(`/slide-${String(f.number).padStart(2,'0')}.png`)),label+' never exposes stale or incomplete native artwork');
    ok(await page.locator('.deck').getAttribute('data-current-slide')===String(destination),label+' delayed completion cannot override the latest navigation');
    // Cached paths must also enter/leave live finance without a double step.
    await page.locator('.deck-stage:visible,.deck-lab:visible').focus();
    if(destination!==13)await page.keyboard.press('f');
    await page.waitForFunction(()=>document.querySelector('.deck').dataset.currentSlide==='13');
    await page.keyboard.press('Space');
    await page.waitForFunction(()=>document.querySelector('.deck').dataset.currentSlide==='14');
    await page.keyboard.press('Shift+Space');
    await page.waitForFunction(()=>document.querySelector('.deck').dataset.currentSlide==='13');
    await page.locator('[data-action="prev"]').click();
    await page.waitForFunction(()=>document.querySelector('.deck').dataset.currentSlide==='12');
    await page.locator('[data-action="next"]').click();
    await page.waitForFunction(()=>document.querySelector('.deck').dataset.currentSlide==='13');
    ok(await page.locator('.deck-lab').isVisible(),label+' repeated cached keyboard/click transitions return to finance once');
    console.log(`Checked transition ${label}`);
   }finally{release();await context.close();}
  }
 }
 console.log(`PASS ${checks} atomic presentation transition checks on ${base}`);
}finally{await browser.close();}
