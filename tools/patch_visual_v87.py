#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve(); hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V87_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-horizontal-stage-word-and-orientation-restore-v87' in h: raise SystemExit('V87_FAIL: já aplicado')
if 'rimalab-landscape-stage-and-vertical-beat-list-v86' not in h: raise SystemExit('V87_FAIL: base V86 ausente')
css=r'''<style id="rimalab-horizontal-stage-word-and-orientation-restore-v87">
@media (orientation:landscape) and (max-height:850px){
 html body.pl:not(.pv).rima-live-landscape #stg.stage{
  min-height:clamp(190px,43vh,310px)!important;padding:12px 16px!important;gap:8px!important;justify-content:center!important
 }
 html body.pl:not(.pv).rima-live-landscape #stg.stage #ck{
  display:block!important;visibility:visible!important;opacity:1!important;margin:0 auto 4px!important;padding:0!important;
  min-height:20px!important;font-size:clamp(14px,2.4vh,20px)!important;line-height:1.25!important;text-align:center!important
 }
 html body.pl:not(.pv).rima-live-landscape #stg.stage #cb{
  display:flex!important;align-items:center!important;justify-content:center!important;margin:8px auto 12px!important;
  min-height:clamp(78px,18vh,126px)!important;font-size:clamp(40px,8vh,68px)!important;line-height:1.05!important;
  padding:8px 10px!important;width:100%!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #stg.stage #cs,
 html body.pl:not(.pv).rima-live-landscape #stg.stage #cn,
 html body.pl:not(.pv).rima-live-landscape #stg.stage #sg{display:block!important;visibility:visible!important;opacity:1!important}
}
</style>
<script id="rimalab-orientation-cleanup-runtime-v87">
(function(){
 'use strict';
 const body=document.body,root=document.documentElement,lv=document.getElementById('lv');
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (max-height:850px)');
 const su=document.querySelector('#ao > #su');
 const cleanProps=['position','inset','left','right','top','bottom','width','height','max-width','max-height','min-width','min-height','display','grid-template-columns','grid-template-rows','overflow-x','overflow-y','overflow','touch-action','column-count','flex-direction','flex-wrap','align-items','justify-content','flex','flex-shrink','margin','padding','gap','transform','float'];
 function clean(el,props=cleanProps){if(el)props.forEach(k=>el.style.removeProperty(k))}
 function restore(){
  body.classList.remove('rima-live-landscape');root.classList.remove('rima-live-landscape');
  if(su){clean(su,['display','column-count','width','max-width','height','max-height','overflow']);su.querySelectorAll(':scope > .home-hero,:scope > #train-step-1,:scope > #train-step-2').forEach(el=>{el.style.removeProperty('display');el.removeAttribute('aria-hidden')})}
  clean(lv);const stage=document.getElementById('stg');clean(stage);
  ['ck','cb','cs','sg','cn'].forEach(id=>clean(document.getElementById(id)));
  const bq=document.getElementById('bq');clean(bq);
  if(bq){const list=bq.querySelector('.bsl:not([hidden])');clean(list);if(list)list.querySelectorAll('.bi').forEach(el=>clean(el))}
 }
 function check(){if(mq&&mq.matches&&body.classList.contains('pl')&&!body.classList.contains('pv'))return;restore()}
 // The landscape runtime hides setup steps with inline !important styles.
 // Leaving the live stage while still in landscape must restore them immediately,
 // even when no resize/orientation event occurs after the user taps Back.
 if(lv&&window.MutationObserver){
  let wasHidden=lv.hidden;
  new MutationObserver(()=>{
   const hidden=lv.hidden;
   if(!wasHidden&&hidden)requestAnimationFrame(()=>{restore();});
   wasHidden=hidden;
  }).observe(lv,{attributes:true,attributeFilter:['hidden']});
 }
 window.addEventListener('resize',check,{passive:true});window.addEventListener('orientationchange',check,{passive:true});window.addEventListener('pageshow',check,{passive:true});
 if(mq&&mq.addEventListener)mq.addEventListener('change',check);check();
})();
</script>'''
h=h.replace('</body>',css+'\n</body>',1)
m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='106':raise SystemExit('V87_FAIL: versionCode não 106')
g=g[:m.start(1)]+'107'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.6.4':raise SystemExit('V87_FAIL: versionName não 3.6.4')
g=g[:m.start(1)]+'3.6.5'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V87_OK: enlarge/lower word, restore upper text and portrait layout; 3.6.5/code107')
