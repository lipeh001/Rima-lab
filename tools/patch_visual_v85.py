#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V85_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-horizontal-page-scroll-and-touch-gutter-v85' in h: raise SystemExit('V85_FAIL: patch já aplicado')
if 'rimalab-horizontal-stage-width-only-v84' not in h: raise SystemExit('V85_FAIL: base V84 ausente')

# CSS-only layout correction. The existing landscape rules have higher specificity
# because the runtime adds .rima-live-landscape. Match that specificity deliberately.
css=r'''<style id="rimalab-horizontal-page-scroll-and-touch-gutter-v85">
/* V85: natural vertical page flow in landscape; keep player and audio engine unchanged. */
@media (orientation:landscape) and (min-width:360px) {
 html body.pl:not(.pv).rima-live-landscape main {
  position:fixed!important;inset:0!important;left:0!important;right:0!important;top:0!important;bottom:0!important;
  width:100vw!important;max-width:100vw!important;height:100vh!important;max-height:100vh!important;
  margin:0!important;padding:4px 8px calc(176px + env(safe-area-inset-bottom,0px))!important;
  box-sizing:border-box!important;overflow-x:hidden!important;overflow-y:auto!important;
  overscroll-behavior-y:contain!important;-webkit-overflow-scrolling:touch!important;
  touch-action:pan-y!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) {
  position:relative!important;inset:auto!important;left:auto!important;right:auto!important;top:auto!important;bottom:auto!important;
  display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:flex-start!important;
  gap:10px!important;width:100%!important;max-width:none!important;min-width:0!important;
  height:auto!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:0!important;overflow:visible!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>* {
  position:relative!important;left:auto!important;right:auto!important;float:none!important;transform:none!important;
  flex:0 0 auto!important;grid-column:auto!important;grid-row:auto!important;
  width:100%!important;min-width:0!important;max-width:none!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.bk {
  align-self:flex-start!important;width:auto!important;min-width:112px!important;max-width:45%!important;
  height:34px!important;min-height:34px!important;max-height:34px!important;margin:0!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage {
  display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:center!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:clamp(210px,62vh,290px)!important;max-height:none!important;
  flex:0 0 auto!important;margin:0!important;padding:10px 14px!important;
  overflow:visible!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage #ck,
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage #cs,
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage #cn,
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage #sg {
  flex:0 0 auto!important;max-width:100%!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage #cb {
  flex:0 0 auto!important;width:100%!important;max-width:100%!important;min-width:0!important;
  height:auto!important;min-height:clamp(70px,17vh,112px)!important;max-height:none!important;
  margin:5px auto!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage) {
  display:flex!important;position:relative!important;flex-direction:column!important;align-items:stretch!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:260px!important;max-height:none!important;
  flex:0 0 auto!important;margin:0!important;padding:8px 10px!important;
  overflow:visible!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage)>.row.nw {
  display:flex!important;flex:0 0 auto!important;width:100%!important;height:auto!important;min-height:28px!important;
  margin:0 0 2px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage)>p.mut {
  display:block!important;flex:0 0 auto!important;width:100%!important;height:auto!important;min-height:12px!important;
  margin:0 0 3px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq {
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:column!important;
  gap:6px!important;width:100%!important;height:auto!important;min-width:0!important;min-height:0!important;
  max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;overflow:visible!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v50-category-row,
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-tools {
  flex:0 0 auto!important;width:100%!important;max-width:none!important;margin:0!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden]),
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden]),
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden]) {
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:column!important;
  flex-wrap:nowrap!important;align-items:stretch!important;gap:7px!important;
  width:calc(100% - 48px)!important;max-width:none!important;min-width:0!important;
  height:auto!important;min-height:100px!important;max-height:min(44vh,230px)!important;
  margin:2px auto 8px!important;padding:10px 12px!important;box-sizing:border-box!important;
  overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior-y:contain!important;
  -webkit-overflow-scrolling:touch!important;touch-action:pan-y!important;scrollbar-width:thin!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi,
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden])>.rima-v43-fav-row,
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden])>.rima-v43-fav-row {
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:row!important;
  align-items:center!important;width:100%!important;min-width:0!important;max-width:100%!important;
  height:auto!important;min-height:56px!important;max-height:none!important;margin:0!important;
  box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.btn.w {
  width:100%!important;height:38px!important;min-height:38px!important;max-height:38px!important;margin:0 0 8px!important
 }
}
</style>
<script id="rimalab-horizontal-page-scroll-runtime-v85">
(function(){
 'use strict';
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (min-width:360px)');
 const body=document.body,main=document.querySelector('body>main'),lv=document.getElementById('lv');
 function apply(){
  if(!mq||!mq.matches||!body.classList.contains('pl')||body.classList.contains('pv')||!lv||lv.hidden||!main)return;
  const set=(el,k,v)=>el&&el.style.setProperty(k,v,'important');
  set(main,'overflow-y','auto');set(main,'overflow-x','hidden');set(main,'touch-action','pan-y');
  set(lv,'position','relative');set(lv,'inset','auto');set(lv,'width','100%');set(lv,'height','auto');
  set(lv,'max-height','none');set(lv,'overflow','visible');set(lv,'display','flex');set(lv,'flex-direction','column');
  const stage=document.getElementById('stg');
  if(stage&&stage.parentElement===lv){
   ['left','right','transform','float'].forEach(k=>stage.style.removeProperty(k));
   set(stage,'width','100%');set(stage,'max-width','none');set(stage,'min-width','0');
  }
 }
 let queued=false;
 const schedule=()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;apply()})};
 if(lv&&window.MutationObserver)new MutationObserver(schedule).observe(lv,{attributes:true,attributeFilter:['hidden']});
 ['resize','orientationchange','pageshow'].forEach(e=>window.addEventListener(e,()=>{schedule();setTimeout(schedule,120);setTimeout(schedule,360)},{passive:true}));
 if(mq&&mq.addEventListener)mq.addEventListener('change',schedule);
 schedule();setTimeout(schedule,180);setTimeout(schedule,650);
})();
</script>'''
h=h.replace('</body>',css+'\n</body>',1)

m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='104': raise SystemExit('V85_FAIL: versionCode base não é 104')
g=g[:m.start(1)]+'105'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.6.2': raise SystemExit('V85_FAIL: versionName base não é 3.6.2')
g=g[:m.start(1)]+'3.6.3'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V85_OK: landscape main page scroll, full-width stage, vertically scrollable inset beat list with touch gutters; player and BPM engine untouched; 3.6.3/code105')
