#!/usr/bin/env python3
from pathlib import Path
import re, sys

root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V75_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8')
if 'rimalab-horizontal-selector-player-splash-v75' in h: raise SystemExit('V75_FAIL: patch já aplicado')
if 'rimalab-saved-audio-recovery-v74' not in h: raise SystemExit('V75_FAIL: base V74 ausente')

runtime=r'''<script id="rimalab-horizontal-selector-player-splash-v75">
(function(){
 'use strict';
 const body=document.body,html=document.documentElement,lv=document.getElementById('lv');
 // The app keeps these as top-level lexical bindings; expose stable aliases for the existing V69/V72 marquee runtimes.
 try{window.ZS=ZS;window.ZLIB=ZLIB;window.zKey=zKey}catch(_){}
 const mq=window.matchMedia?window.matchMedia('(orientation:landscape) and (min-width:560px)'):null;
 function wide(){return !!(mq&&mq.matches)}
 function syncOrientation(){
  const active=wide()&&!!(lv&&!lv.hidden)&&body.classList.contains('pl')&&!body.classList.contains('pv');
  body.classList.toggle('rima-live-landscape',active);
  html.classList.toggle('rima-live-landscape',active);
  const root=document.querySelector('#lv:not([hidden]) #bq');
  if(root){
   root.dataset.rimaV75Mode=active?'landscape':'portrait';
   root.querySelectorAll(':scope > .bsl').forEach(list=>{
    ['height','min-height','max-height','overflow','overflow-x','overflow-y','flex','display','touch-action','width','max-width'].forEach(k=>list.style.removeProperty(k));
   });
  }
  if(window.rimaPlayerTitleRefreshV72)window.rimaPlayerTitleRefreshV72();
 }
 let settleTimer=0;
 function settle(){cancelAnimationFrame(settleTimer);requestAnimationFrame(syncOrientation);[100,260,520].forEach(ms=>setTimeout(syncOrientation,ms))}
 if(lv&&window.MutationObserver)new MutationObserver(settle).observe(lv,{attributes:true,attributeFilter:['hidden']});
 window.addEventListener('resize',settle,{passive:true});
 window.addEventListener('orientationchange',settle,{passive:true});
 window.addEventListener('pageshow',settle,{passive:true});
 if(window.visualViewport)window.visualViewport.addEventListener('resize',settle,{passive:true});
 if(mq){if(mq.addEventListener)mq.addEventListener('change',settle);else if(mq.addListener)mq.addListener(settle)}

 // Resolve the player title by stable track key across every catalog category.
 function selectedTitle(){
  try{
   if(typeof ZS==='undefined'||ZS.k!=='lib'||!ZS.key||typeof ZLIB==='undefined'||typeof zKey!=='function')return '';
   const key=String(ZS.key);
   for(const category of Object.keys(ZLIB)){
    const rows=ZLIB[category]&&ZLIB[category][1];
    if(!Array.isArray(rows))continue;
    const item=rows.find(row=>String(zKey(row))===key);
    if(item&&item[1])return typeof window.rimaV59CleanTitle==='function'?rimaV59CleanTitle(item[1]):String(item[1]).replace(/[\s\u00a0]+/g,' ').trim();
   }
  }catch(_){}
  return '';
 }
 function refreshTitle(){
  const title=selectedTitle();
  if(title&&typeof ZS!=='undefined')ZS.name=title;
  try{if(typeof window.zBarUI==='function')zBarUI()}catch(_){}
  try{if(window.rimaPlayerTitleRefreshV72)rimaPlayerTitleRefreshV72()}catch(_){}
 }
 const oldLP=window.zLP;
 if(typeof oldLP==='function'&&!oldLP.__rimaV75){
  const wrapped=function(){
   const result=oldLP.apply(this,arguments);
   refreshTitle();
   requestAnimationFrame(refreshTitle);
   setTimeout(refreshTitle,80);
   return result;
  };
  wrapped.__rimaV75=true;window.zLP=wrapped;
 }
 // Keep the marquee measured after a rotation or a change in available player width.
 const pwn=document.getElementById('pwn');
 if(pwn&&window.MutationObserver){
  let pending=false;
  const schedule=()=>{if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;refreshTitle()})};
  new MutationObserver(schedule).observe(pwn,{childList:true,subtree:true,characterData:true});
 }
 window.addEventListener('resize',()=>{if(window.rimaPlayerTitleRefreshV72)rimaPlayerTitleRefreshV72()},{passive:true});

 // Lock document scrolling only while the splash is actually visible.
 const splash=document.getElementById('rima-splash');
 if(splash){
  const lock=()=>{const active=!splash.classList.contains('done');html.classList.toggle('rima-splash-active',active);body.classList.toggle('rima-splash-active',active)};
  lock();
  if(window.MutationObserver)new MutationObserver(lock).observe(splash,{attributes:true,attributeFilter:['class']});
  const block=e=>{if(!splash.classList.contains('done')&&!splash.contains(e.target))e.preventDefault()};
  document.addEventListener('touchmove',block,{passive:false,capture:true});
  document.addEventListener('wheel',block,{passive:false,capture:true});
 }
 window.rimaV75SyncOrientation=syncOrientation;
 syncOrientation();
})();
</script>
'''
css=r'''<style id="rimalab-horizontal-selector-player-splash-style-v75">
/* Splash: no page movement while the loading screen is visible. */
html.rima-splash-active,body.rima-splash-active{
 width:100%!important;height:100%!important;min-height:100%!important;
 overflow:hidden!important;overscroll-behavior:none!important;touch-action:none!important
}
#rima-splash:not(.done){position:fixed!important;inset:0!important;overflow:hidden!important;touch-action:none!important}

/* Player: title is a single clipped viewport; the V72 track scrolls only when its text is longer. */
#pbar .pwi{display:flex!important;flex:1 1 auto!important;min-width:0!important;max-width:100%!important;overflow:hidden!important}
#pbar #pwn{display:block!important;position:relative!important;flex:1 1 auto!important;width:100%!important;min-width:0!important;max-width:100%!important;overflow:hidden!important;white-space:nowrap!important;text-overflow:clip!important}
#pbar #pwn .rima-title-track{display:inline-flex!important;flex-wrap:nowrap!important;align-items:center!important;width:max-content!important;max-width:none!important;white-space:nowrap!important;will-change:transform!important}
#pbar #pwn .rima-title-track>span{display:inline-block!important;flex:0 0 auto!important;width:max-content!important;max-width:none!important;white-space:nowrap!important}
#pbar #pwn .rima-title-track.is-long{animation:rima-title-marquee-v69 linear infinite!important}

/* Portrait: return to the normal stacked selector and vertical page scrolling. */
@media(orientation:portrait) and (max-width:760px){
 html body.pl:not(.pv) #lv:not([hidden]){overflow-x:hidden!important;overflow-y:auto!important;touch-action:pan-y!important}
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage){display:block!important;width:100%!important;height:auto!important;max-height:none!important;min-height:0!important;overflow:visible!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq{
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:column!important;
  width:100%!important;max-width:100%!important;min-width:0!important;height:auto!important;max-height:none!important;
  min-height:0!important;overflow:visible!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row{display:flex!important;flex:0 0 auto!important;flex-flow:row nowrap!important;width:100%!important;min-height:38px!important;height:auto!important;overflow:visible!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-tools{display:flex!important;flex:0 0 42px!important;width:100%!important;height:42px!important;min-height:42px!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden]){
  display:block!important;position:relative!important;flex:0 0 auto!important;width:100%!important;min-width:0!important;
  height:auto!important;min-height:0!important;max-height:min(32vh,280px)!important;
  overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior:contain!important;
  -webkit-overflow-scrolling:touch!important;touch-action:pan-y!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi{display:flex!important;flex-direction:row!important;width:100%!important;min-width:0!important;max-width:100%!important}
}

/* Landscape live stage: the right card is a flex column; its beat list owns a real vertical scroll area. */
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage){
  display:flex!important;position:relative!important;flex-direction:column!important;align-items:stretch!important;
  box-sizing:border-box!important;width:100%!important;height:100%!important;max-height:100%!important;
  min-width:0!important;min-height:0!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq{
  display:flex!important;position:relative!important;flex:1 1 0%!important;flex-direction:column!important;align-items:stretch!important;
  box-sizing:border-box!important;width:100%!important;height:100%!important;max-width:100%!important;max-height:100%!important;
  min-width:0!important;min-height:0!important;overflow:hidden!important;gap:5px!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>p.mut:first-child{display:none!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row{
  display:flex!important;position:relative!important;flex:0 0 34px!important;flex-flow:row nowrap!important;
  align-items:stretch!important;width:100%!important;height:34px!important;min-height:34px!important;
  max-height:34px!important;margin:0!important;padding:0!important;gap:5px!important;overflow:visible!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row>.tag.chip{
  display:flex!important;flex:1 1 0!important;align-items:center!important;justify-content:center!important;
  box-sizing:border-box!important;width:auto!important;min-width:0!important;max-width:none!important;
  height:34px!important;min-height:34px!important;margin:0!important;padding:3px 2px!important;
  font-size:clamp(9px,1vw,12px)!important;white-space:nowrap!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-tools{
  display:flex!important;position:relative!important;flex:0 0 40px!important;align-items:stretch!important;
  width:100%!important;height:40px!important;min-height:40px!important;max-height:40px!important;
  margin:0!important;padding:0!important;overflow:visible!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-tools button{
  display:flex!important;align-items:center!important;justify-content:center!important;
  width:100%!important;height:40px!important;min-height:40px!important;max-height:40px!important;
  margin:0!important;padding:5px 8px!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>p.mut:not(:first-child){
  display:block!important;position:relative!important;flex:0 0 13px!important;
  width:100%!important;height:13px!important;min-height:13px!important;max-height:13px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;white-space:nowrap!important;
  text-overflow:ellipsis!important;font-size:9px!important;line-height:13px!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden]){
  display:block!important;position:relative!important;flex:1 1 0%!important;
  box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
  height:0!important;min-height:0!important;max-height:none!important;margin:0!important;padding:3px 5px!important;
  overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior-y:contain!important;
  -webkit-overflow-scrolling:touch!important;touch-action:pan-y!important;scrollbar-width:thin!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi{
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:row!important;
  align-items:center!important;box-sizing:border-box!important;width:100%!important;max-width:100%!important;
  min-width:0!important;min-height:62px!important;height:auto!important;margin:0 0 6px!important;padding:4px!important;
  gap:7px!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi>.beat-info{
  display:flex!important;flex:1 1 0%!important;flex-direction:column!important;
  min-width:0!important;max-width:100%!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi .mc{
  display:block!important;width:100%!important;min-width:0!important;max-width:100%!important;
  min-height:42px!important;height:auto!important;padding:8px 10px!important;
  white-space:normal!important;overflow-wrap:anywhere!important;text-align:left!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi .beat-meta{min-width:0!important;overflow:hidden!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi .dlb{flex:0 0 38px!important;width:38px!important;min-width:38px!important}
 html body.pl:not(.pv) #lv:not([hidden]) nav{display:none!important;visibility:hidden!important;pointer-events:none!important}
 html body.pl:not(.pv) #lv:not([hidden]){overflow:hidden!important;overscroll-behavior:none!important}
}
</style>
'''
pos=h.lower().rfind('</body>')
if pos<0: raise SystemExit('V75_FAIL: </body> ausente')
h=h[:pos]+css+'\n'+runtime+'\n'+h[pos:]
m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='94': raise SystemExit('V75_FAIL: versionCode base não é 94')
g=g[:m.start(1)]+'95'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.2': raise SystemExit('V75_FAIL: versionName base não é 3.5.2')
g=g[:m.start(1)]+'3.5.3'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V75_OK: vertical-scroll landscape selector; orientation reflow; title lookup by key across categories and marquee refresh; splash scroll lock; 3.5.3/code95')