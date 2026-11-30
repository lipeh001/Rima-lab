#!/usr/bin/env python3
"""V88: restore visible landscape hints and wrap long stage prompts."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
hp = root / 'app/src/main/assets/rima-lab.html'
if not hp.is_file():
    raise SystemExit('V88_FAIL: HTML ausente')
h = hp.read_text(encoding='utf-8')
marker = 'rimalab-landscape-hints-and-long-challenge-wrap-v88'
if marker in h:
    raise SystemExit('V88_FAIL: patch já aplicado')
if 'rimalab-horizontal-stage-word-and-orientation-restore-v87' not in h:
    raise SystemExit('V88_FAIL: base V87 ausente')
css = r"""<style id="rimalab-landscape-hints-and-long-challenge-wrap-v88">
/* V88: reserve stage height and prevent the hint chips from shrinking to zero in landscape. */
@media (orientation:landscape) and (min-width:560px) and (max-height:850px) {
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) {
  grid-template-rows:34px minmax(210px,auto) minmax(250px,auto) 38px!important;
  overflow-x:hidden!important;overflow-y:auto!important;align-content:start!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage {
  display:flex!important;flex:0 0 auto!important;flex-direction:column!important;
  width:100%!important;min-width:0!important;min-height:210px!important;height:auto!important;max-height:none!important;
  padding:8px 12px!important;overflow:visible!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage #rm:not(:empty) {
  display:flex!important;position:relative!important;inset:auto!important;transform:none!important;
  flex:0 0 auto!important;flex-shrink:0!important;width:100%!important;max-width:100%!important;
  min-width:0!important;min-height:26px!important;height:auto!important;max-height:none!important;
  align-items:center!important;justify-content:center!important;flex-wrap:wrap!important;
  visibility:visible!important;opacity:1!important;overflow:visible!important;
  gap:3px!important;margin:3px auto!important;padding:1px 3px!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage #rm:not(:empty) > span {
  display:inline-flex!important;flex:0 1 auto!important;align-items:center!important;justify-content:center!important;
  min-width:0!important;max-width:48%!important;min-height:18px!important;height:auto!important;
  padding:3px 7px!important;font-size:clamp(10px,1.25vw,13px)!important;line-height:1.1!important;
  white-space:normal!important;overflow-wrap:anywhere!important;text-overflow:clip!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage .v3bar {
  display:flex!important;position:relative!important;inset:auto!important;flex:0 0 34px!important;flex-shrink:0!important;
  width:100%!important;min-width:0!important;min-height:34px!important;height:auto!important;max-height:none!important;
  align-items:center!important;justify-content:center!important;margin:3px auto 0!important;padding:0!important;
  visibility:visible!important;opacity:1!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage .v3bar button {
  min-width:0!important;min-height:30px!important;height:auto!important;max-width:100%!important;
  padding:4px 9px!important;font-size:11px!important;line-height:1.15!important;white-space:normal!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage #cb {
  flex:0 1 auto!important;min-width:0!important;max-width:100%!important;width:100%!important;
  min-height:58px!important;height:auto!important;max-height:80px!important;padding:4px 7px!important;
  box-sizing:border-box!important;overflow:hidden!important
 }
}

/* Challenge prompts may contain animated character spans. Force the copy to wrap. */
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap.rima-v79-very-long,
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb.rima-v79-word-wrap {
 display:flex!important;align-items:center!important;justify-content:center!important;
 width:100%!important;max-width:100%!important;min-width:0!important;box-sizing:border-box!important;
 padding:5px 8px!important;font-size:clamp(18px,4.8vw,25px)!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:normal!important;
 text-align:center!important;line-height:1.08!important;overflow:hidden!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap > .rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap > .rima-challenge-copy,
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb > .rima-challenge-copy,
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb > .rima-v79-stage-copy {
 display:block!important;position:relative!important;flex:1 1 auto!important;
 width:100%!important;max-width:100%!important;min-width:0!important;box-sizing:border-box!important;
 max-height:2.3em!important;overflow:hidden!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:break-word!important;text-wrap:balance!important;
 font-size:inherit!important;line-height:1.08!important;letter-spacing:-.02em!important;text-align:center!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-v79-word-token {
 display:inline!important;max-width:100%!important;min-width:0!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-curve-char {
 display:inline-block!important;white-space:normal!important;overflow-wrap:anywhere!important;vertical-align:baseline!important
}
</style>
<script id="rimalab-landscape-hints-and-long-challenge-wrap-v88-runtime">
(function(){
 'use strict';
 const stage=document.getElementById('stg'),hints=document.getElementById('rm'),lv=document.getElementById('lv');
 if(!stage)return;
 function apply(){
  const live=!!(lv&&!lv.hidden);
  if(!live)return;
  const horizontal=!!(window.matchMedia&&window.matchMedia('(orientation:landscape) and (min-width:560px) and (max-height:850px)').matches);
  if(horizontal&&document.body.classList.contains('pl')&&!document.body.classList.contains('pv')){
   stage.style.setProperty('min-height','210px','important');
   stage.style.setProperty('height','auto','important');
   stage.style.setProperty('flex','0 0 auto','important');
   stage.style.setProperty('overflow','visible','important');
   if(hints&&hints.children.length){
    hints.style.setProperty('display','flex','important');
    hints.style.setProperty('position','relative','important');
    hints.style.setProperty('flex','0 0 auto','important');
    hints.style.setProperty('flex-shrink','0','important');
    hints.style.setProperty('min-height','26px','important');
    hints.style.setProperty('height','auto','important');
    hints.style.setProperty('visibility','visible','important');
    hints.style.setProperty('opacity','1','important');
   }
  }
  const word=stage.querySelector('#cb'),copy=word&&word.querySelector(':scope > .rima-challenge-copy,:scope > .rima-v79-stage-copy');
  if(word&&copy&&word.classList.contains('rima-v79-very-long')){
   word.style.setProperty('display','flex','important');
   word.style.setProperty('width','100%','important');
   word.style.setProperty('min-width','0','important');
   word.style.setProperty('max-width','100%','important');
   word.style.setProperty('white-space','normal','important');
   copy.style.setProperty('display','block','important');
   copy.style.setProperty('width','100%','important');
   copy.style.setProperty('max-width','100%','important');
   copy.style.setProperty('min-width','0','important');
   copy.style.setProperty('white-space','normal','important');
   copy.style.setProperty('overflow-wrap','anywhere','important');
   copy.style.setProperty('word-break','break-word','important');
   copy.style.setProperty('font-size','clamp(18px,4.8vw,25px)','important');
  }
 }
 let queued=false;
 function schedule(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;apply()})}
 if(window.MutationObserver){
  const observer=new MutationObserver(schedule);
  observer.observe(stage,{childList:true,subtree:true,characterData:true});
  if(lv)observer.observe(lv,{attributes:true,attributeFilter:['hidden']});
 }
 ['resize','orientationchange','pageshow'].forEach(name=>window.addEventListener(name,()=>{schedule();setTimeout(schedule,120);setTimeout(schedule,360)},{passive:true}));
 if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule,{passive:true});
 schedule();setTimeout(schedule,180);setTimeout(schedule,650);
 window.rimaV88RefreshStageLayout=schedule;
})();
</script>"""
h = h.replace('</body>', css + '\n</body>', 1)
hp.write_text(h, encoding='utf-8')
print('V88_OK: landscape hint row and long challenge wrapping added')
