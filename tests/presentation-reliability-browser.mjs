import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/home/mathis/openclaw-workspace/option-pricing-workbench/web/node_modules/playwright-core');
const base=process.env.BASE_URL||'http://127.0.0.1:18929';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--renderer-process-limit=2']});
let checks=0;
const ok=(value,message)=>{assert.ok(value,message);checks++;};
const near=(a,b)=>Math.abs(a-b)<2;
// Capture the whole viewport, then crop offline. Locator/clip screenshots may
// scroll or repaint the title and thereby mask a browser compositing regression.
const captureHeading=async page=>{
 const r=await page.locator('.deck-lab-heading h2').boundingBox();
 const image=await page.screenshot();
 return execFileSync(process.env.PYTHON||'python3',['-c',
  'import sys,io,math,hashlib; from PIL import Image; x,y,w,h=map(float,sys.argv[1:]); im=Image.open(io.BytesIO(sys.stdin.buffer.read())).convert("RGB"); print(hashlib.sha256(im.crop((math.floor(x),math.floor(y),math.ceil(x+w),math.ceil(y+h))).tobytes()).hexdigest())',
  String(r.x),String(r.y),String(r.width),String(r.height)],{input:image});
};
// Compare painted live/native footer alignment, not merely equal CSS boxes.
const footerInk=async(page,frame)=>JSON.parse(execFileSync(process.env.PYTHON||'python3',['-c',
 'import sys,io,json; from PIL import Image; x,y,w,h=map(float,sys.argv[1:]); im=Image.open(io.BytesIO(sys.stdin.buffer.read())).convert("RGB"); bg=im.getpixel((round(x+w*12.10/(40/3)),round(y+h*7.02/7.5))); pts=[(px,py) for py in range(round(y+h*7.02/7.5),round(y+h*7.30/7.5)) for px in range(round(x+w*12.10/(40/3)),round(x+w*12.70/(40/3))) if max(abs(a-b) for a,b in zip(im.getpixel((px,py)),bg))>90]; print(json.dumps([max(p[0] for p in pts),min(p[1] for p in pts),max(p[1] for p in pts)]))',
 String(frame.x),String(frame.y),String(frame.width),String(frame.height)],{input:await page.screenshot()}).toString());
const sizes=[{width:1280,height:720},{width:1366,height:768},{width:1920,height:1080}].filter(size=>!process.env.VIEWPORT_WIDTHS||process.env.VIEWPORT_WIDTHS.split(',').includes(String(size.width)));
try{
 for(const fallback of [false,true].filter(mode=>!process.env.FULLSCREEN_MODE||process.env.FULLSCREEN_MODE===(mode?'fallback':'native'))){
  const context=await browser.newContext();
  if(fallback)await context.addInitScript(()=>{Element.prototype.requestFullscreen=undefined;});
  const page=await context.newPage(),errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  const slide=()=>page.locator('.deck-count').evaluate(el=>parseInt(el.textContent,10));
  const expectSlide=async(number,label)=>{
   await page.waitForFunction(number=>parseInt(document.querySelector('.deck-count')?.textContent,10)===number,number,{timeout:5000});
   ok(await slide()===number,label);
  };
  const blur=()=>page.evaluate(()=>document.activeElement?.blur());
  const press=async(key,number,label)=>{await page.keyboard.press(key);await expectSlide(number,label);};
  const frame=()=>page.locator('.deck-lab:visible,.deck-stage:visible').boundingBox();
  async function checkCanvas(expected,label){
   const actual=await frame();
   ok(['x','y','width','height'].every(key=>near(actual[key],expected[key])),label+' shares the same centered slide frame');
   ok(Math.abs(actual.width/actual.height-16/9)<.01,label+' keeps 16:9 format');
   ok(await page.locator('.deck').evaluate(el=>el.scrollWidth<=el.clientWidth+1&&el.scrollHeight<=el.clientHeight+1),label+' does not create a fullscreen scrollbar');
   if(await page.locator('.deck-lab').isVisible()){
    ok(await page.locator('.deck-lab').evaluate(lab=>lab.scrollTop===0&&lab.scrollLeft===0&&lab.parentElement.scrollTop===0&&lab.parentElement.scrollLeft===0),label+' does not scroll the scaled slide frame');
    const heading=await page.locator('.deck-lab-heading h2').boundingBox();
    ok(heading.y>=actual.y-1&&heading.x>=actual.x-1&&heading.y+heading.height<=actual.y+actual.height+1&&heading.x+heading.width<=actual.x+actual.width+1,label+' keeps the slide heading inside the frame');
   }
  }
  async function checkCornerControls(size,label){
   const next=page.locator('[data-action="next"]'),prev=page.locator('[data-action="prev"]');
   ok(await next.isVisible()&&await prev.isVisible(),label+' keeps both navigation arrows visible');
   const box=await page.locator('.deck-controls').boundingBox();
   ok(box.width<=120&&box.height<=56,label+' navigation is discreet, not a footer bar');
   ok(box.x+box.width>=size.width-40&&box.y+box.height>=size.height-40,label+' navigation stays in the bottom-right corner');
   ok(!/[\p{L}\p{N}]/u.test(await page.locator('.deck-controls').innerText()),label+' navigation has no visible words or numbering');
   for(const button of [prev,next]){
    ok(Boolean(await button.getAttribute('aria-label')),label+' arrow retains an accessible name');
    const target=await button.boundingBox();
    ok(target.width>=40&&target.height>=40,label+' small arrow retains a usable pointer target');
   }
  }
  for(const size of sizes){
   const label=`${fallback?'fallback':'native'} ${size.width}×${size.height}`;
   await page.setViewportSize(size);
   await page.goto(base+'/praesentation/',{waitUntil:'domcontentloaded',timeout:60000});
   await page.waitForFunction(()=>window.voltoPresentationReady);
   await page.locator('[data-action="fullscreen"]').click();
   await page.waitForFunction(()=>document.querySelector('.deck').classList.contains('deck-expanded'));
   ok(fallback?await page.evaluate(()=>document.fullscreenElement===null):await page.evaluate(()=>document.fullscreenElement===document.querySelector('.deck')),label+' uses requested fullscreen mode');
   const width=Math.min(size.width,size.height*16/9),height=width*9/16;
   const expected={x:(size.width-width)/2,y:(size.height-height)/2,width,height};
   await page.mouse.move(size.width/2,size.height/2);
   await blur();
   await page.waitForTimeout(2500);
   await checkCanvas(expected,label+' cover');
   await checkCornerControls(size,label+' after idle');
   await press('ArrowRight',2,label+' Right works after body loses deck focus');
   await blur();await press('ArrowDown',3,label+' Down advances');
   await blur();await press('Space',4,label+' Space advances once without scrolling');
   await blur();await press('Shift+Space',3,label+' Shift+Space goes back');
   await blur();await press('ArrowUp',2,label+' Up goes back');
   await blur();await press('ArrowLeft',1,label+' Left goes back');
   await blur();await press('PageDown',2,label+' PageDown advances');
   await blur();await press('PageUp',1,label+' PageUp goes back');
   await page.locator('[data-action="next"]').focus();await press('Space',2,label+' Space activates focused next arrow exactly once');
   await page.locator('[data-action="prev"]').focus();await press('Space',1,label+' Space activates focused previous arrow exactly once');
   await page.locator('[data-action="next"]').click();await expectSlide(2,label+' next arrow click advances exactly once');
   await page.locator('[data-action="prev"]').click();await expectSlide(1,label+' previous arrow click goes back exactly once');
   await blur();await press('Home',1,label+' Home reaches cover');
   await blur();await press('Control+ArrowRight',1,label+' modified shortcut does not move slides');
   await blur();await page.keyboard.down('ArrowRight');await expectSlide(2,label+' held-key initial event advances');
   await page.keyboard.down('ArrowRight');await expectSlide(2,label+' held-key repeat does not skip slides');await page.keyboard.up('ArrowRight');
   await blur();await press('Home',1,label+' rehearsal starts at cover');
   let nativeFooterInk;
   for(let number=1;number<=17;number++){
    if(number>1){await blur();await press(number%2?'Space':'ArrowRight',number,label+' forward rehearsal slide '+number);}
    await checkCanvas(expected,label+' slide '+number);
    if(process.env.SCREENSHOTS&&!fallback&&size.width===1280){
     if(number===13)await page.waitForTimeout(150);
     else await page.locator('.deck-artwork').evaluate(img=>img.decode());
     await page.screenshot({path:`/tmp/volto-rehearsal-${String(number).padStart(2,'0')}.png`});
    }
    if(number===12)nativeFooterInk=await footerInk(page,expected);
    if(number===13){
     const liveFooterInk=await footerInk(page,expected);
     ok(liveFooterInk.every((value,i)=>Math.abs(value-nativeFooterInk[i])<=2),label+' live finance and native slide numbers share painted right edge and baseline');
     ok(await page.locator('.deck-lab').isVisible(),label+' finance is a normal numbered slide');
     ok(await page.locator('.deck-lab iframe').count()===0,label+' finance is not an embedded page');
     ok(await page.locator('.finance-slide-content').evaluate(el=>el.scrollHeight<=el.clientHeight+1&&el.scrollWidth<=el.clientWidth+1),label+' default finance view fits without internal scrolling');
     await checkCornerControls(size,label+' finance');
     const headingPixels=await captureHeading(page);
     await page.locator('[data-finance-panel="advanced"]').click();
     ok(headingPixels.equals(await captureHeading(page)),label+' further assumptions preserve actual heading pixels');
     await checkCanvas(expected,label+' further assumptions');
     await page.locator('[data-finance-panel="details"]').click();
     ok(headingPixels.equals(await captureHeading(page)),label+' calculation details preserve actual heading pixels');
     await checkCanvas(expected,label+' calculation details');
     await page.locator('[data-finance-panel="scenario"]').click();
     ok(headingPixels.equals(await captureHeading(page)),label+' returning to scenario preserves actual heading pixels');
     const fee=page.locator('[data-finance-key="feePerBox"]');
     await fee.focus();const before=await fee.inputValue();await page.keyboard.press('ArrowUp');
     ok(await fee.inputValue()!==before,label+' input arrow retains native numeric editing');
     await expectSlide(13,label+' input arrow does not accidentally advance');
     await page.locator('[data-finance-slider="feePerBox"]').focus();await page.keyboard.press('ArrowRight');
     await expectSlide(13,label+' slider arrow does not accidentally advance');
     await page.locator('[data-finance-preset]').focus();await page.keyboard.press('ArrowLeft');
     await expectSlide(13,label+' select arrow does not accidentally advance');
     await fee.fill('75');
     ok((await page.locator('.finance-kpis').textContent()).includes('6’248'),label+' finance remains interactive');
     await page.locator('[data-finance-reset]').focus();await page.keyboard.press('Space');
     await expectSlide(13,label+' Space on reset activates the button, not slide navigation');
     ok(await fee.inputValue()==='55',label+' focused reset works with Space');
    }
   }
   await blur();await press('ArrowRight',17,label+' does not wrap past final slide');
   ok(await page.locator('[data-action="next"]').isDisabled(),label+' next disabled on final slide');
   for(let number=16;number>=1;number--){await blur();await press(number%2?'Shift+Space':'ArrowLeft',number,label+' reverse rehearsal slide '+number);}
   ok(await page.locator('[data-action="prev"]').isDisabled(),label+' previous disabled on cover');
   await blur();await press('ArrowLeft',1,label+' does not wrap before cover');
   await blur();await press('End',17,label+' End reaches final slide');
   await blur();await press('Home',1,label+' Home returns from final slide');
   // Escape exits presentation even after interacting with the finance model.
   await blur();await press('f',13,label+' direct finance entry');
   await page.locator('[data-finance-key="feePerBox"]').focus();
   await page.keyboard.press('Escape');
   await page.waitForFunction(()=>!document.querySelector('.deck').classList.contains('deck-expanded'));
   ok(await page.evaluate(()=>!document.body.classList.contains('deck-is-presenting')&&!document.fullscreenElement),label+' Escape leaves fullscreen and restores page scrolling');
   await expectSlide(13,label+' exit keeps current slide');
   console.log(`Checked reliable presentation: ${label}`);
  }
  ok(errors.length===0,`${fallback?'fallback':'native'} has no JavaScript errors: ${errors.join('; ')}`);
  await context.close();
 }
 console.log(`PASS ${checks} presentation reliability checks on ${base}`);
}finally{await browser.close();}
