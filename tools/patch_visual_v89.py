#!/usr/bin/env python3
"""V89: prevent the landscape beat card from intercepting the live-stage hint control."""
from pathlib import Path
import sys

root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
if not hp.is_file():
    raise SystemExit('V89_FAIL: HTML ausente')
h=hp.read_text(encoding='utf-8')
marker='rimalab-landscape-stage-hit-targets-v89'
if marker in h:
    raise SystemExit('V89_FAIL: patch já aplicado')
if 'rimalab-landscape-hints-and-long-challenge-wrap-v88' not in h:
    raise SystemExit('V89_FAIL: base V88 ausente')
css=r"""<style id="rimalab-landscape-stage-hit-targets-v89">
@media (orientation:landscape) and (max-height:850px) {
 /* Keep the stage's complete content row above the following beat-selection card. */
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) {
  grid-template-rows:34px minmax(270px,auto) minmax(230px,auto) 38px!important;
  align-content:start!important;overflow-x:hidden!important;overflow-y:auto!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage {
  grid-row:2!important;position:relative!important;z-index:82!important;isolation:isolate!important;
  display:flex!important;flex:0 0 auto!important;flex-direction:column!important;
  min-width:0!important;min-height:270px!important;height:auto!important;max-height:none!important;
  overflow:visible!important;pointer-events:auto!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage #rmt {
  display:inline-flex!important;position:relative!important;z-index:12!important;
  flex:0 0 auto!important;flex-shrink:0!important;align-self:center!important;
  min-width:110px!important;min-height:30px!important;height:auto!important;max-height:none!important;
  margin:4px auto!important;padding:5px 12px!important;pointer-events:auto!important;
  visibility:visible!important;opacity:1!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage #rm:not(:empty) {
  position:relative!important;z-index:11!important;flex:0 0 auto!important;flex-shrink:0!important;
  min-height:28px!important;height:auto!important;max-height:none!important;overflow:visible!important;
  pointer-events:auto!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .card:not(.stage) {
  grid-row:3!important;position:relative!important;z-index:1!important;
  margin-top:0!important;pointer-events:auto!important
 }
}
</style>
<script id="rimalab-landscape-stage-hit-targets-v89-runtime">
(function(){
 'use strict';
 const stage=document.getElementById('stg'),lv=document.getElementById('lv');
 if(!stage||!lv)return;
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (max-height:850px)');
 function apply(){
  if(!mq||!mq.matches||!document.body.classList.contains('pl')||document.body.classList.contains('pv')||lv.hidden)return;
  stage.style.setProperty('position','relative','important');
  stage.style.setProperty('z-index','82','important');
  stage.style.setProperty('isolation','isolate','important');
  stage.style.setProperty('min-height','270px','important');
  stage.style.setProperty('height','auto','important');
  stage.style.setProperty('overflow','visible','important');
  const button=document.getElementById('rmt');
  if(button){
   button.style.setProperty('position','relative','important');
   button.style.setProperty('z-index','12','important');
   button.style.setProperty('pointer-events','auto','important');
   button.style.setProperty('visibility','visible','important');
   button.style.setProperty('opacity','1','important');
  }
  const card=Array.from(lv.children).find(el=>el.classList&&el.classList.contains('card')&&!el.classList.contains('stage'));
  if(card){card.style.setProperty('position','relative','important');card.style.setProperty('z-index','1','important')}
 }
 let queued=false;
 function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;apply()})}
 if(window.MutationObserver){new MutationObserver(schedule).observe(lv,{attributes:true,attributeFilter:['hidden']});new MutationObserver(schedule).observe(stage,{childList:true,subtree:true})}
 ['resize','orientationchange','pageshow'].forEach(n=>window.addEventListener(n,()=>{schedule();setTimeout(schedule,120);setTimeout(schedule,360)},{passive:true}));
 if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule,{passive:true});
 if(mq&&mq.addEventListener)mq.addEventListener('change',schedule);
 schedule();setTimeout(schedule,180);setTimeout(schedule,650);
 window.rimaV89RefreshStageHitTargets=schedule;
})();
</script>"""
h=h.replace('</body>',css+'\n</body>',1)
hp.write_text(h,encoding='utf-8')
print('V89_OK: landscape stage hit targets elevated over following beat card')
