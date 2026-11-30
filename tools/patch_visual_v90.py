#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve(); hp=root/'app/src/main/assets/rima-lab.html'
if not hp.is_file(): raise SystemExit('V90_FAIL: HTML ausente')
h=hp.read_text(encoding='utf-8')
marker='rimalab-landscape-stage-selector-columns-v90'
if marker in h: raise SystemExit('V90_FAIL: patch já aplicado')
if 'rimalab-landscape-stage-hit-targets-v89' not in h: raise SystemExit('V90_FAIL: base V89 ausente')
css=r'''<style id="rimalab-landscape-stage-selector-columns-v90">
@media (orientation:landscape) and (min-width:560px) and (max-height:850px) {
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) {
  display:grid!important;grid-template-columns:minmax(0,1.42fr) minmax(0,1fr)!important;
  grid-template-rows:40px minmax(0,1fr) 40px!important;
  height:clamp(245px,calc(100svh - 110px),295px)!important;min-height:245px!important;max-height:295px!important;
  gap:6px 10px!important;align-content:stretch!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .bk {grid-column:2!important;grid-row:1!important}
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage {grid-column:1!important;grid-row:1/4!important}
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .card:not(.stage) {grid-column:2!important;grid-row:2!important;overflow-y:auto!important;overflow-x:hidden!important}
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .btn.w {grid-column:2!important;grid-row:3!important}
}
</style>'''
script=r'''<script id="rimalab-landscape-stage-selector-columns-v90-runtime">
(function(){
 'use strict';
 const lv=document.getElementById('lv'),stage=document.getElementById('stg');if(!lv||!stage)return;
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (min-width:560px) and (max-height:850px)');
 const card=Array.from(lv.children).find(el=>el.classList&&el.classList.contains('card')&&!el.classList.contains('stage'));
 const back=lv.querySelector(':scope > .bk'),go=lv.querySelector(':scope > .btn.w'),fav=lv.querySelector('#bq');
 const hint=document.getElementById('rmt'),list=lv.querySelector('#bq>.bsl:not([hidden]),#bq>.rima-v43-favlist:not([hidden])');
 const set=(el,k,v)=>el&&el.style.setProperty(k,v,'important');
 const clean=(el,props)=>el&&props.forEach(k=>el.style.removeProperty(k));
 function restore(){
  clean(lv,['position','inset','width','height','max-width','max-height','min-width','min-height','display','grid-template-columns','grid-template-rows','gap','align-content','align-items','overflow','box-sizing']);
  clean(stage,['grid-column','grid-row','position','z-index','isolation','display','flex-direction','align-self','width','height','min-width','min-height','max-height','margin','box-sizing','overflow','pointer-events']);
  clean(hint,['position','z-index','pointer-events','visibility','opacity']);
  clean(card,['grid-column','grid-row','position','z-index','align-self','width','height','min-width','min-height','max-height','margin','box-sizing','overflow-y','overflow-x','overscroll-behavior','touch-action','pointer-events']);
  clean(back,['grid-column','grid-row','width','height','min-height','max-height','margin']);clean(go,['grid-column','grid-row','position','z-index','width','height','min-height','max-height','margin']);
  clean(fav,['display','flex-direction','position','width','min-width','min-height','height','max-height','overflow']);
  clean(list,['flex','min-height','height','max-height','overflow-y','overflow-x','overscroll-behavior','touch-action','pointer-events']);
 }
 function apply(){
  if(!mq||!mq.matches||lv.hidden||!document.body.classList.contains('pl')||document.body.classList.contains('pv')||!document.body.classList.contains('rima-live-landscape')){restore();return}
  set(lv,'position','absolute');set(lv,'inset','4px 8px calc(108px + env(safe-area-inset-bottom,0px))');set(lv,'width','auto');set(lv,'height','auto');set(lv,'max-width','none');set(lv,'max-height','none');set(lv,'min-width','0');set(lv,'min-height','245px');
  set(lv,'display','grid');set(lv,'grid-template-columns','minmax(0,1.42fr) minmax(0,1fr)');set(lv,'grid-template-rows','40px minmax(0,1fr) 40px');set(lv,'gap','6px 10px');set(lv,'align-content','stretch');set(lv,'align-items','stretch');set(lv,'overflow','hidden');set(lv,'box-sizing','border-box');
  set(back,'grid-column','2');set(back,'grid-row','1');set(back,'width','100%');set(back,'height','40px');set(back,'min-height','40px');set(back,'max-height','40px');set(back,'margin','0');
  set(stage,'grid-column','1');set(stage,'grid-row','1/4');set(stage,'position','relative');set(stage,'z-index','82');set(stage,'isolation','isolate');set(stage,'display','flex');set(stage,'flex-direction','column');set(stage,'align-self','stretch');set(stage,'width','100%');set(stage,'height','100%');set(stage,'min-width','0');set(stage,'min-height','270px');set(stage,'max-height','none');set(stage,'margin','0');set(stage,'box-sizing','border-box');set(stage,'overflow','hidden');set(stage,'pointer-events','auto');
  if(hint){set(hint,'position','relative');set(hint,'z-index','12');set(hint,'pointer-events','auto');set(hint,'visibility','visible');set(hint,'opacity','1')}
  set(card,'grid-column','2');set(card,'grid-row','2');set(card,'position','relative');set(card,'z-index','1');set(card,'align-self','stretch');set(card,'width','100%');set(card,'height','100%');set(card,'min-width','0');set(card,'min-height','0');set(card,'max-height','none');set(card,'margin','0');set(card,'box-sizing','border-box');set(card,'overflow-y','auto');set(card,'overflow-x','hidden');set(card,'overscroll-behavior','contain');set(card,'touch-action','pan-y');set(card,'pointer-events','auto');
  set(go,'grid-column','2');set(go,'grid-row','3');set(go,'position','relative');set(go,'z-index','3');set(go,'width','100%');set(go,'height','40px');set(go,'min-height','40px');set(go,'max-height','40px');set(go,'margin','0');
  if(fav){set(fav,'display','flex');set(fav,'flex-direction','column');set(fav,'position','relative');set(fav,'width','100%');set(fav,'min-width','0');set(fav,'min-height','0');set(fav,'height','100%');set(fav,'max-height','100%');set(fav,'overflow','hidden')}
  if(list){set(list,'flex','1 1 0');set(list,'min-height','0');set(list,'height','auto');set(list,'max-height','none');set(list,'overflow-y','auto');set(list,'overflow-x','hidden');set(list,'overscroll-behavior','contain');set(list,'touch-action','pan-y');set(list,'pointer-events','auto')}
 }
 let queued=false;function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;apply()})}
 if(window.MutationObserver){new MutationObserver(schedule).observe(lv,{attributes:true,attributeFilter:['hidden']});new MutationObserver(schedule).observe(stage,{childList:true,subtree:true})}
 ['resize','orientationchange','pageshow'].forEach(n=>window.addEventListener(n,()=>{schedule();setTimeout(schedule,120);setTimeout(schedule,360)},{passive:true}));
 if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule,{passive:true});if(mq&&mq.addEventListener)mq.addEventListener('change',schedule);
 schedule();setTimeout(schedule,180);setTimeout(schedule,650);window.rimaV90RefreshStageSelectorColumns=schedule;
})();
</script>'''
h=h.replace('</body>',css+'\n'+script+'\n</body>',1);hp.write_text(h,encoding='utf-8')
print('V90_OK: runtime enforces isolated landscape columns and cleans V90 inline targets on rotation')
