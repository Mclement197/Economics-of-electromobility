import {mountFinance} from './finance-ui.mjs';
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const params=new URLSearchParams(location.search);
const printMode=params.has('print');
function transcript(s){return s.text.map(t=>`<p>${esc(t)}</p>`).join('')+(s.charts||[]).map(c=>`<div class="deck-chart-table"><table><caption>${esc(c.title||'Diagrammdaten der Originalfolie')}</caption><thead><tr><th></th>${c.categories.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${c.series.map(x=>`<tr><th>${esc(x.name)}</th>${x.values.map(v=>`<td>${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`).join('');}
function slideHTML(s,i){return `<article class="deck-slide" data-slide="${i}" aria-label="${s.number?`Folie ${s.number}`:`Finanzbeilage`}: ${esc(s.title)}"><img class="deck-artwork" src="${esc(s.image)}" width="1600" height="900" alt="${esc(s.title)} – vollständiger Folieninhalt im Lesemodus" ${i?'loading="lazy"':''}></article>`;}
function mountDeck(root,data){
 const slides=data.slides,financeIndex=slides.findIndex(s=>s.kind==='finance');
 let index=0,expanded=false,previousFocus=null,finance=null,live=false,chromeTimer=null,fullscreenPending=false,renderVersion=0;
 root.classList.add('deck');root.setAttribute('aria-label','VoltoShare-Präsentation');
 if(printMode){root.innerHTML=[...slides,...(data.supplementPages||[])].sort((a,b)=>a.pdfPage-b.pdfPage).map((s,i)=>`<div class="deck-stage">${slideHTML(s,i)}</div>`).join('');root.querySelectorAll('img').forEach(x=>x.loading='eager');document.body.classList.add('deck-print');return;}
 function overviewButton(s){return `<button type="button" data-slide-jump="${s.number-1}"><span>${String(s.number).padStart(2,'0')}</span>${esc(s.title)}${s.kind==='finance'?'<small>Interaktives Papieri-Szenario</small>':''}</button>`;}
 root.innerHTML=`<div class="deck-toolbar"><div class="deck-label">TEAM VOLTOSHARE <span class="deck-count" aria-live="polite"></span></div><div class="deck-tools"><button type="button" data-action="finance" aria-expanded="false"><span class="deck-live-dot" aria-hidden="true"></span>Live-Szenario</button><button type="button" data-action="overview" aria-expanded="false">Folienübersicht</button><button type="button" data-action="fullscreen">Vollbild ↗</button></div></div>
 <div class="deck-overview" hidden><p>${slides.length} Folien · Papieri-Finanzszenario auf Folie ${financeIndex+1}</p><button type="button" class="deck-live-jump" data-action="finance-jump">LIVE · Annahmen verändern & Wirkung zeigen →</button><h3>VoltoShare · 01–${slides.length}</h3><div class="deck-overview-group">${slides.map(overviewButton).join('')}</div></div>
 <div class="deck-canvas"><div class="deck-stage" tabindex="0" aria-label="Präsentation. Pfeiltasten oder Leertaste zum Blättern."></div>
 <section class="deck-lab" tabindex="0" aria-label="Folie ${financeIndex+1}: Interaktives Finanzszenario" hidden><div class="deck-lab-canvas"><div class="deck-lab-heading"><div><p>FINANZEN · LIVE-SZENARIO</p><h2>Wirtschaftlichkeit im Case Papieri</h2></div></div><div class="deck-live-finance"></div><div class="deck-lab-footer" aria-hidden="true"><span>VoltoShare</span><img src="/assets/logo-navigation.svg" alt=""></div><span class="deck-lab-number" aria-hidden="true">${financeIndex+1}</span></div></section>
 <div class="deck-controls" role="group" aria-label="Foliennavigation"><button type="button" data-action="prev" aria-label="Vorherige Folie"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14 6-6 6 6 6"/></svg></button><button type="button" data-action="next" aria-label="Nächste Folie"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m10 6 6 6-6 6"/></svg></button></div></div>
 <div class="deck-finance-cue" hidden><div><strong>Jetzt die Annahmen hinterfragen.</strong><span>Zum Beispiel: Wie wirkt ein anderes Abo auf den Cashflow?</span></div><button type="button" data-action="finance-open">Live ausprobieren →</button></div>
 <div class="deck-mobile-finance"><a href="/finanzen/?preset=cham">Finanzmodell in lesbarer Ansicht öffnen ↗</a></div>
 <div class="deck-utility"><button type="button" data-action="read" aria-expanded="false">Lesemodus</button><span>Pfeiltasten / Leertaste: weiter · ⇧ Leertaste: zurück · Esc: Vollbild beenden</span></div><div class="deck-reading" hidden></div><details class="deck-notes"><summary>Originalnotizen</summary><div></div></details><div class="deck-downloads"><a href="/downloads/VoltoShare-Praesentation.pdf?v=${esc(data.revision)}" download>PDF herunterladen ↓</a><a href="/downloads/VoltoShare-Praesentation.pptx?v=${esc(data.revision)}" download>Editierbares PowerPoint ↓</a><p>${slides.length} Folien inklusive Papieri-Finanzszenario. PDF und PowerPoint enthalten zusätzlich zwei unnummerierte Finanzbeilagen mit weiteren Annahmen und Berechnungsdetails. Die Downloads zeigen die Papieri-Basiswerte; Änderungen im Browser bleiben interaktiv.</p></div>`;
 const canvas=root.querySelector('.deck-canvas'),stage=root.querySelector('.deck-stage'),overview=root.querySelector('.deck-overview'),lab=root.querySelector('.deck-lab'),reading=root.querySelector('.deck-reading');
 stage.innerHTML=slideHTML(slides[0],0);
 let artwork=stage.querySelector('.deck-artwork');
 const article=stage.querySelector('.deck-slide');
 artwork.loading='eager';artwork.decoding='sync';
 const resizeCanvas=()=>canvas.style.setProperty('--deck-scale',String(canvas.clientWidth/1600));
 new ResizeObserver(resizeCanvas).observe(canvas);resizeCanvas();
 // Never change the src of an image that may be painted. A reused img can keep
 // its old bitmap while the new source decodes, briefly flashing another slide
 // when the live finance layer is hidden. Prepare immutable artwork off-DOM,
 // then replace it and reveal the stage together in one synchronous commit.
 const cachedArtwork=slides.map(s=>{
  const img=new Image(1600,900);img.className='deck-artwork';img.loading='eager';
  img.alt=`${s.title} – vollständiger Folieninhalt im Lesemodus`;img.src=s.image;return img;
 });
 async function readyArtwork(target){
  const img=cachedArtwork[target];
  try{await img.decode();}catch{
   // A transient failed preload must not leave navigation permanently broken.
   img.src=slides[target].image;await img.decode();
  }
  return img;
 }
 function focusCanvas(){(live?lab:stage).focus({preventScroll:true});}
 function hideOverview(){overview.hidden=true;root.querySelector('[data-action="overview"]').setAttribute('aria-expanded','false');}
 function updateChrome(){
  root.classList.toggle('deck-live-active',live);stage.hidden=live;lab.hidden=!live;
  root.querySelector('.deck-count').textContent=`${String(index+1).padStart(2,'0')} / ${slides.length}${live?' · LIVE':''}`;
  root.querySelector('[data-action="prev"]').disabled=index===0;
  root.querySelector('[data-action="next"]').disabled=index===slides.length-1;
  root.querySelector('[data-action="next"]').setAttribute('aria-label',!live&&index===financeIndex-1?'Weiter zum Live-Szenario':'Nächste Folie');
  root.querySelectorAll('[data-action="finance"]').forEach(b=>b.setAttribute('aria-expanded',String(live)));
  root.querySelector('.deck-finance-cue').hidden=live||index!==financeIndex-1;
 }
 async function render(focus=false){
  const version=++renderVersion,target=index,s=slides[target];
  let prepared=null;
  if(s.kind!=='finance'){
   try{prepared=await readyArtwork(target);}catch(error){
    if(version!==renderVersion)return;
    // Keep the current slide intact. The next navigation attempt can retry.
    index=Number(root.dataset.currentSlide||1)-1;
    console.error('Folienbild konnte nicht geladen werden',error);return;
   }
  }
  // Rapid navigation may supersede an outstanding decode; only the latest
  // requested slide may change the visible frame, counter or focus.
  if(version!==renderVersion)return;
  live=s.kind==='finance';
  if(prepared&&prepared!==artwork){artwork.replaceWith(prepared);artwork=prepared;}
  article.dataset.slide=target;article.setAttribute('aria-label',`Folie ${s.number}: ${s.title}`);
  root.dataset.currentSlide=String(index+1);updateChrome();
  if(live&&!finance)finance=mountFinance(root.querySelector('.deck-live-finance'),{compact:true,preset:params.get('live')==='1'&&params.get('preset')==='zurich'?'zurich':'cham',sync:params.get('live')==='1'});
  root.querySelectorAll('[data-slide-jump]').forEach(b=>b.setAttribute('aria-current',String(+b.dataset.slideJump===index)));
  reading.innerHTML=`<h3>${esc(s.title)}</h3>${live?'<p>Papieri-Basiswerte der Download-Fassung. Das Live-Szenario oben zeigt Ihre aktuellen Änderungen.</p>':''}${transcript(s)}`;
  root.querySelector('.deck-notes>div').innerHTML=s.notes?`<p>${esc(s.notes)}</p>`:'<p>Keine Originalnotizen zu dieser Folie.</p>';
  if(focus)focusCanvas();
 }
 function openLive(){
  hideOverview();reading.hidden=true;root.querySelector('[data-action="read"]').setAttribute('aria-expanded','false');
  index=financeIndex;render();
  focusCanvas();
  if(!expanded)root.scrollIntoView({block:'start',behavior:'instant'});
 }
 function closeLive(focus=true){if(live)go(financeIndex-1);if(focus)stage.focus({preventScroll:true});}
 function go(n){const nextIndex=Math.max(0,Math.min(slides.length-1,n));if(nextIndex!==index){index=nextIndex;render(true);}focusCanvas();}
 function next(){go(index+1);}
 function prev(){go(index-1);}
 // Only the optional toolbar fades. Corner navigation is always available.
 function revealChrome(){
  if(!expanded)return;
  root.classList.add('deck-chrome-visible');clearTimeout(chromeTimer);
  chromeTimer=setTimeout(hideChrome,2200);
 }
 function hideChrome(){
  if(root.querySelector('.deck-toolbar:focus-within,.deck-toolbar:hover'))return;
  root.classList.remove('deck-chrome-visible');
 }
 root.addEventListener('pointermove',e=>{
  if(!expanded)return;
  const rect=root.getBoundingClientRect();
  if(e.clientY-rect.top<72)revealChrome();
  else if(root.classList.contains('deck-chrome-visible')){clearTimeout(chromeTimer);chromeTimer=setTimeout(hideChrome,2200);}
 });
 root.addEventListener('pointerdown',e=>{if(expanded&&e.pointerType==='touch'&&e.target.closest('.deck-stage'))revealChrome();});
 root.addEventListener('focusin',e=>{if(e.target.closest('.deck-toolbar'))revealChrome();});
 root.addEventListener('focusout',()=>{if(expanded){clearTimeout(chromeTimer);chromeTimer=setTimeout(hideChrome,2200);}});
 function exit(){
  if(!expanded)return;
  clearTimeout(chromeTimer);expanded=false;
  root.classList.remove('deck-expanded','deck-chrome-visible');document.body.classList.remove('deck-is-presenting');
  root.querySelector('[data-action="fullscreen"]').textContent='Vollbild ↗';
  if(previousFocus?.isConnected)previousFocus.focus({preventScroll:true});
 }
 function leaveFullscreen(){
  if(document.fullscreenElement===root)document.exitFullscreen().catch(()=>{});
  exit();
 }
 async function fullscreen(){
  if(fullscreenPending)return;
  if(expanded){leaveFullscreen();return;}
  previousFocus=document.activeElement;expanded=true;fullscreenPending=true;
  root.classList.add('deck-expanded');document.body.classList.add('deck-is-presenting');
  root.querySelector('[data-action="fullscreen"]').textContent='Vollbild beenden';hideOverview();
  try{await root.requestFullscreen?.();}catch{/* The viewport fallback uses the identical canvas and controls. */}
  finally{fullscreenPending=false;}
  if(expanded){focusCanvas();revealChrome();}
 }
 root.addEventListener('click',e=>{
  const jump=e.target.closest('[data-slide-jump]');if(jump){go(+jump.dataset.slideJump);hideOverview();focusCanvas();return;}
  const action=e.target.closest('[data-action]')?.dataset.action;
  if(action==='next'||action==='prev'){action==='next'?next():prev();focusCanvas();}
  if(action==='fullscreen')fullscreen();
  if(action==='overview'){overview.hidden=!overview.hidden;root.querySelector('[data-action="overview"]').setAttribute('aria-expanded',String(!overview.hidden));}
  if(action==='read'){reading.hidden=!reading.hidden;root.querySelector('[data-action="read"]').setAttribute('aria-expanded',String(!reading.hidden));}
  if(action==='finance')live?closeLive():openLive();
  if(action==='finance-open')openLive();
  if(action==='finance-jump')openLive();
  if(action==='finance-close')closeLive();
 });
 // Fullscreen can move focus to <body> after a pointer click, browser action or
 // a removed finance control. Listen at the document boundary, not only the slide.
 document.addEventListener('keydown',e=>{
  if(e.defaultPrevented||(!expanded&&!root.contains(e.target)))return;
  if(e.key==='Escape'){
   if(expanded){e.preventDefault();leaveFullscreen();return;}
   if(!overview.hidden){e.preventDefault();hideOverview();root.querySelector('[data-action="overview"]').focus();return;}
   if(live){e.preventDefault();closeLive();}return;
  }
  if(e.key==='Tab'&&expanded){
   revealChrome();
   const all=[...root.querySelectorAll('a,button:not(:disabled),input,select,summary,[tabindex="0"]')].filter(x=>!x.matches(':disabled')&&x.getClientRects().length&&![...root.querySelectorAll('details:not([open])')].some(d=>d.contains(x)&&x!==d.querySelector(':scope > summary')));
   if(e.shiftKey&&(document.activeElement===all[0]||!root.contains(document.activeElement))){e.preventDefault();all.at(-1)?.focus();}
   else if(!e.shiftKey&&(document.activeElement===all.at(-1)||!root.contains(document.activeElement))){e.preventDefault();all[0]?.focus();}
   return;
  }
  if(e.ctrlKey||e.metaKey||e.altKey)return;
  const target=e.target instanceof Element?e.target:null;
  const editing=target?.closest('input,select,textarea,summary,[contenteditable]:not([contenteditable="false"]),[role="textbox"],[role="slider"]');
  if(editing||!overview.hidden)return;
  // Space activates a focused button once; elsewhere it is the presenter key.
  if((e.key===' '||e.key==='Spacebar')&&target?.closest('button,a'))return;
  let destination=null;
  if(['ArrowRight','ArrowDown','PageDown'].includes(e.key))destination=index+1;
  if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key))destination=index-1;
  if(e.key===' '||e.key==='Spacebar')destination=index+(e.shiftKey?-1:1);
  if(e.key==='Home')destination=0;
  if(e.key==='End')destination=slides.length-1;
  if(destination!==null){e.preventDefault();if(!e.repeat)go(destination);return;}
  if(e.key.toLowerCase()==='f'){e.preventDefault();if(!e.repeat)(live?closeLive():openLive());}
 },true);
 document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&expanded)exit();});render();
 if(params.get('live')==='1')openLive();
}
try{const res=await fetch('/presentation-data.json');if(!res.ok)throw Error('Präsentation nicht verfügbar');const data=await res.json();document.querySelectorAll('[data-presentation]').forEach(root=>mountDeck(root,data));await document.fonts.ready;window.voltoPresentationReady=true;}catch(e){document.querySelectorAll('[data-presentation]').forEach(root=>root.innerHTML='<p>Bitte laden Sie die Seite erneut oder nutzen Sie die PDF- und PowerPoint-Downloads.</p>');console.error(e);}
