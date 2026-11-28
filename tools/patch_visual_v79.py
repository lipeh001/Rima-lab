#!/usr/bin/env python3
from pathlib import Path
import re,sys

root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V79_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8')
if 'rimalab-regression-integration-v79' in h: raise SystemExit('V79_FAIL: patch já aplicado')
if 'rimalab-word-render-recovery-and-normal-timer-v78' not in h: raise SystemExit('V79_FAIL: base V78 ausente')

def once(s,a,b,label):
 n=s.count(a)
 if n!=1: raise SystemExit(f'V79_FAIL: {label}: esperado 1, encontrado {n}')
 return s.replace(a,b,1)

# V76 introduced the rhyme helper as rhymeHintsV76(), but two branches of mk()
# call the misspelled rimaHintsV76(). V78 caught the resulting exception and
# substituted generic fallback words, hiding the broken exercise generators.
count=h.count('rimaHintsV76(')
if count!=3: raise SystemExit(f'V79_FAIL: chamadas do helper com typo: {count}, esperado 3')
h=h.replace('rimaHintsV76(','rhymeHintsV76(')

# Remove the old V76 observer: its private on/off flag could overwrite the shared toggle.
old_observer = "new MutationObserver(()=>{show();try{navigator.vibrate&&navigator.vibrate(10)}catch(e){}}).observe($('#cb'),{childList:true,characterData:true,subtree:true});"
h=once(h,old_observer,"/* V79 central renderer replaces the legacy observer */",'observer antigo de dicas')

# Starting training from an already-playing preview reset the audio to zero,
# but returned without re-arming the V72 word clock. Paused previews were also
# excluded from this branch in V77, so they resumed from an arbitrary position.
old_pred="const preview=play&&document.body.classList.contains('pv')&&ZS.k==='lib'&&zPL;"
new_pred="const preview=play&&document.body.classList.contains('pv')&&ZS.k==='lib'&&!!ZS.key;"
h=once(h,old_pred,new_pred,'detecção de prévia selecionada')

old_preview="""if(preview){
  document.body.classList.remove('pv');
  try{if(zA)zA.currentTime=0;else if(ZY.p){ZY.p.seekTo(0);ZY.win=[];if(!ZY.ps)ZY.p.play()}}catch(e){}
  zGridReset();zL=0;zBI=-1;zQ=-1;zPre=-1;ZY.win=[];zMedia();pk();
  window.__RIMA_LV_START_LOCK=false;
  return;
 }"""
new_preview="""if(preview){
  document.body.classList.remove('pv');
  try{
   if(zA){
    zA.currentTime=0;
    const resumed=zA.play();
    if(resumed&&resumed.catch)resumed.catch(()=>{});
   }else if(ZY.p){
    ZY.ps=0;ZY.fz=0;ZY.p.seekTo(0);ZY.win=[];
    try{ZY.p.play()}catch(_){}
   }
  }catch(e){}
  zGridReset();zL=0;zBI=-1;zQ=-1;zPre=-1;ZY.win=[];
  /* Re-arm the same V72 lead-in: seek to two beats before the detected turn. */
  try{wStart()}catch(e){window.__rimaPreviewClockErrorV79=String(e&&e.message||e)}
  try{zMedia(true);zBarUI();pk()}catch(e){}
  window.__RIMA_LV_START_LOCK=false;
  return;
 }"""
h=once(h,old_preview,new_preview,'reinício de prévia e rearmamento do relógio')

# For an already-loaded but paused selection (not a preview), resume from the
# beginning and run wStart instead of continuing from an arbitrary pause point.
old_audio="""if(ZS.k==='lib'&&ZS.key&&!zPL&&!ZS.loadingAudio){
    if(zA&&zA.pl){try{zSetPL(1)}catch(e){}}
    else if(zA&&typeof zA.play==='function'){
     try{const resumed=zA.play();if(resumed&&resumed.catch)resumed.catch(()=>{})}catch(e){}
    }else if(ZY.p&&typeof ZY.p.play==='function'){
     try{ZY.ps=0;ZY.p.play()}catch(e){}
    }else if(mode!=='atq'){
     zLoad(0);
    }
   }"""
new_audio="""if(ZS.k==='lib'&&ZS.key&&!zPL&&!ZS.loadingAudio){
    if(zA&&typeof zA.play==='function'){
     try{zA.currentTime=0;const resumed=zA.play();if(resumed&&resumed.catch)resumed.catch(()=>{})}catch(e){}
     try{zSetPL(1)}catch(e){}
    }else if(ZY.p&&typeof ZY.p.play==='function'){
     try{ZY.ps=0;ZY.fz=0;ZY.p.seekTo(0);ZY.win=[];ZY.p.play()}catch(e){}
    }else if(mode!=='atq'){
     zLoad(0);
    }
   }
   if(ZS.k==='lib'&&ZS.key&&!ZS.loadingAudio&&(zA||ZY.p)){
    zGridReset();zL=0;zBI=-1;zQ=-1;zPre=-1;ZY.win=[];
    try{wStart()}catch(e){window.__rimaLoadedClockErrorV79=String(e&&e.message||e)}
   }"""
h=once(h,old_audio,new_audio,'retomada de áudio carregado com início na virada')

# Centralized, mode-aware hint state. The old V76 onclick/MutationObserver is
# replaced with one renderer fed by every exercise transition, including atq.
runtime=r'''<script id="rimalab-regression-integration-v79">
(function(){
 'use strict';
 const btn=document.getElementById('rmt'),box=document.getElementById('rm');
 let enabled=0;
 try{enabled=Number(localStorage.getItem('rm_on'))?1:0}catch(_){}
 function renderHints(words){
  window.__rimaExerciseHintsV76=Array.isArray(words)?words.slice(0,5):[];
  if(!box)return;
  box.textContent='';
  if(!enabled)return;
  const unique=[...new Set(window.__rimaExerciseHintsV76.map(x=>String(x||'').trim()).filter(Boolean))];
  unique.forEach(word=>{const chip=document.createElement('span');chip.textContent=word;box.appendChild(chip)});
  if(!unique.length){
   const wait=document.createElement('span');
   wait.textContent='As sugestões aparecem com a próxima palavra';
   wait.className='rima-v79-hint-wait';
   box.appendChild(wait);
  }
 }
 function paintButton(){
  if(!btn)return;
  btn.textContent='💡 Dica de rima: '+(enabled?'ligada':'desligada');
  btn.classList.toggle('on',!!enabled);
  btn.setAttribute('aria-pressed',String(!!enabled));
 }
 if(btn){
  btn.onclick=null;
  btn.addEventListener('click',function(ev){
   ev.preventDefault();ev.stopPropagation();
   enabled=enabled?0:1;
   try{localStorage.setItem('rm_on',String(enabled))}catch(_){}
   paintButton();renderHints(window.__rimaExerciseHintsV76);
  });
 }
 window.rimaSetExerciseHintsV79=renderHints;
 paintButton();
 renderHints(window.__rimaExerciseHintsV76);

 const oldWord=window.wWord;
 if(typeof oldWord==='function'&&!oldWord.__rimaV79){
  const wrapped=function(){
   const result=oldWord.apply(this,arguments);
   renderHints(window.__rimaExerciseHintsV76);
   queueMicrotask(()=>renderHints(window.__rimaExerciseHintsV76));
   const cb=document.getElementById('cb');
   if(cb){
    const content=(cb.textContent||'').trim();
    const challenge=typeof mode!=='undefined'&&mode==='des';
    const wrap=challenge||content.length>=17||cb.scrollWidth>cb.clientWidth+8||(content.length>=15&&/\s/.test(content));
    cb.classList.toggle('rima-v79-word-wrap',wrap);
    cb.classList.toggle('rima-v79-very-long',content.length>=34);
    if(wrap){
     let copy=cb.querySelector('.rima-challenge-copy,.rima-v79-stage-copy');
     if(!copy){
      const value=content;cb.textContent='';
      copy=document.createElement('span');copy.className='rima-v79-stage-copy';
      copy.textContent=value;cb.appendChild(copy);
     }else if(!copy.classList.contains('rima-v79-stage-copy'))copy.classList.add('rima-v79-stage-copy');
    }
   }
   return result;
  };
  wrapped.__rimaV79=true;window.wWord=wrapped;
 }

 const oldAtq=window.atqBar;
 if(typeof oldAtq==='function'&&!oldAtq.__rimaV79){
  const wrapped=function(bi){
   const result=oldAtq.apply(this,arguments);
   try{
    const P=typeof LB==='function'?LB():0,k=Number(bi)-1-P;
    if(k<0){renderHints([])}
    else if(typeof cA!=='undefined'&&cA&&Array.isArray(cA[1])){
     const i=k%(4+(typeof nb4==='number'?nb4:4));
     const source=cA[1][i<4?i:3]||cA[1][3]||'';
     const anchor=String(source||'').trim().split(/\s+/).pop();
     renderHints(typeof rhymeHintsV76==='function'?rhymeHintsV76(anchor):[]);
     queueMicrotask(()=>renderHints(window.__rimaExerciseHintsV76));
    }
   }catch(_){renderHints([])}
   return result;
  };
  wrapped.__rimaV79=true;window.atqBar=wrapped;
 }

 const oldStart=window.wStart;
 if(typeof oldStart==='function'&&!oldStart.__rimaV79){
  const wrapped=function(){renderHints([]);return oldStart.apply(this,arguments)};
  wrapped.__rimaV79=true;window.wStart=wrapped;
 }
})();

(function(){
 'use strict';
 const title=document.getElementById('pwn');
 if(!title)return;
 function measure(){
  const track=title.querySelector('.rima-v77-title-track');
  const line=track&&track.firstElementChild;
  if(!track||!line)return;
  const viewport=title.clientWidth;
  if(viewport<8)return;
  const textWidth=Math.max(line.scrollWidth,line.getBoundingClientRect().width);
  if(textWidth<=viewport+8){
   track.classList.add('rima-v79-static');
   return;
  }
  track.classList.remove('rima-v79-static');
  const duration=Math.max(9,Math.min(32,(viewport+textWidth+20)/31));
  track.style.setProperty('--rima-v77-from',(viewport+8)+'px');
  track.style.setProperty('--rima-v77-to',(-textWidth-8)+'px');
  track.style.setProperty('--rima-v79-marquee-duration',duration+'s');
 }
 let pending=false;
 function refresh(){
  if(pending)return;pending=true;
  requestAnimationFrame(()=>requestAnimationFrame(()=>{
   pending=false;
   try{if(typeof window.rimaPlayerTitleRefreshV77==='function')window.rimaPlayerTitleRefreshV77()}catch(_){}
   measure();
  }));
 }
 const observer=new MutationObserver(refresh);
 observer.observe(title,{subtree:true,childList:true,characterData:true});
 if(typeof ResizeObserver==='function'){
  const ro=new ResizeObserver(refresh);ro.observe(title);
  const bar=document.getElementById('pbar');if(bar)ro.observe(bar);
 }
 window.addEventListener('resize',refresh,{passive:true});
 window.addEventListener('orientationchange',refresh,{passive:true});
 if(window.visualViewport)window.visualViewport.addEventListener('resize',refresh,{passive:true});
 ['zLP','zBarUI','zDone','zSetPL','zStep','zLoad'].forEach(name=>{
  const old=window[name];
  if(typeof old!=='function'||old.__rimaV79Title)return;
  const wrapped=function(){const result=old.apply(this,arguments);refresh();return result};
  wrapped.__rimaV79Title=true;window[name]=wrapped;
 });
 window.rimaPlayerTitleRefreshV79=refresh;
 refresh();
})();
</script>'''
h=once(h,'<script id="rimalab-word-render-recovery-and-normal-timer-v78">window.__rimaWordRenderV78=true;</script>',runtime+'\n<script id="rimalab-word-render-recovery-and-normal-timer-v78">window.__rimaWordRenderV78=true;</script>','runtime V79')

css=r'''<style id="rimalab-regression-integration-style-v79">
/* Override the V77 animation shorthand: its !important shorthand forced a 0s duration. */
#pbar #pwn .rima-v77-title-track{
 animation-name:rima-v77-title-scroll!important;
 animation-timing-function:linear!important;
 animation-iteration-count:infinite!important;
 animation-duration:var(--rima-v79-marquee-duration,18s)!important;
 animation-delay:0s!important;
 animation-play-state:running!important
}
#pbar #pwn .rima-v77-title-track.rima-v79-static{
 position:relative!important;left:0!important;animation:none!important;transform:none!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap{
 display:flex!important;align-items:center!important;justify-content:center!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 min-height:clamp(88px,17vh,132px)!important;height:clamp(88px,17vh,132px)!important;
 max-height:clamp(88px,17vh,132px)!important;flex:0 0 clamp(88px,17vh,132px)!important;
 padding:5px 10px!important;overflow:hidden!important;white-space:normal!important;
 text-align:center!important;line-height:1.08!important;font-size:clamp(26px,6.5vw,40px)!important;
 overflow-wrap:anywhere!important;contain:layout paint!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap.rima-v79-very-long{
 font-size:clamp(21px,5.1vw,31px)!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-challenge-copy{
 display:-webkit-box!important;-webkit-box-orient:vertical!important;-webkit-line-clamp:2!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 max-height:2.22em!important;overflow:hidden!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:normal!important;text-align:center!important;
 line-height:1.08!important;text-wrap:balance!important
}
#lv:not([hidden]) #stg.stage #rm .rima-v79-hint-wait{
 max-width:100%!important;white-space:normal!important;opacity:.72!important
}
</style>'''
h=once(h,'<script id="rimalab-regression-integration-v79">',css+'\n<script id="rimalab-regression-integration-v79">','CSS V79')

m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='98': raise SystemExit('V79_FAIL: versionCode base não é 98')
g=g[:m.start(1)]+'99'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.6': raise SystemExit('V79_FAIL: versionName base não é 3.5.6')
g=g[:m.start(1)]+'3.5.7'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V79_OK: restore Palavras/Ligar duas palavras hint helper; restart selected preview and re-arm pre-turn lead-in; central hints toggle for all word modes and atq; fix V77 marquee 0s animation; responsive two-line stage copy; 3.5.7/code99')
