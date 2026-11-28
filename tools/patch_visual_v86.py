#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V86_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-landscape-stage-and-vertical-beat-list-v86' in h: raise SystemExit('V86_FAIL: patch já aplicado')
if 'rimalab-horizontal-page-scroll-and-touch-gutter-v85' not in h: raise SystemExit('V86_FAIL: base V85 ausente')

# Root cause: an older runtime function keeps forcing the beat list into a
# 112px horizontal strip. Replace only that function; keep its listeners/callers.
pattern=r'function fixLandscapeList\(\)\{[\s\S]*?\n\}'
m=re.search(pattern,h)
if not m: raise SystemExit('V86_FAIL: fixLandscapeList original não encontrada')
old=m.group(0)
if "height','112px'" not in old or "flex-direction','row'" not in old:
    raise SystemExit('V86_FAIL: função encontrada não corresponde ao conflito conhecido')
new=r'''function fixLandscapeList(){
 if(!document.body.classList.contains('rima-live-landscape'))return;
 const list=document.querySelector('#bq>.bsl:not([hidden])');if(!list)return;
 list.style.setProperty('display','flex','important');
 list.style.setProperty('flex-direction','column','important');
 list.style.setProperty('flex-wrap','nowrap','important');
 list.style.setProperty('align-items','stretch','important');
 list.style.setProperty('width','calc(100% - 40px)','important');
 list.style.setProperty('max-width','none','important');
 list.style.setProperty('height','auto','important');
 list.style.setProperty('min-height','88px','important');
 list.style.setProperty('max-height','min(34vh,190px)','important');
 list.style.setProperty('flex','1 1 auto','important');
 list.style.setProperty('flex-shrink','1','important');
 list.style.setProperty('overflow-x','hidden','important');
 list.style.setProperty('overflow-y','auto','important');
 list.style.setProperty('touch-action','pan-y','important');
 list.style.setProperty('overscroll-behavior-y','contain','important');
 list.style.setProperty('margin','6px auto 10px','important');
 list.querySelectorAll(':scope > .bi').forEach(card=>{
  card.style.setProperty('flex','0 0 auto','important');
  card.style.setProperty('width','100%','important');
  card.style.setProperty('max-width','100%','important');
  card.style.setProperty('height','auto','important');
  card.style.setProperty('min-height','76px','important');
 });
}'''
h=h[:m.start()]+new+h[m.end():]

css=r'''<style id="rimalab-landscape-stage-and-vertical-beat-list-v86">
/* V86: live landscape contains only the stage and its beat selector. */
@media (orientation:landscape) and (max-height:850px) {
 html body.pl:not(.pv).rima-live-landscape #ao {
  position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;height:100dvh!important;
  max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;
  z-index:79!important;overflow:visible!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su {
  display:block!important;position:static!important;width:100%!important;max-width:none!important;
  height:auto!important;max-height:none!important;column-count:1!important;overflow:visible!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > .home-hero,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #train-step-1,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #train-step-2 {
  display:none!important;visibility:hidden!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) {
  position:absolute!important;inset:4px 8px calc(108px + env(safe-area-inset-bottom,0px))!important;
  z-index:80!important;display:grid!important;
  grid-template-columns:minmax(0,1fr)!important;
  grid-template-rows:34px minmax(160px,auto) minmax(250px,auto) 38px!important;
  grid-auto-flow:row!important;gap:7px!important;
  align-content:start!important;align-items:stretch!important;justify-items:stretch!important;
  width:auto!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:0 4px 12px!important;box-sizing:border-box!important;
  overflow-x:hidden!important;overflow-y:auto!important;
  overscroll-behavior-y:contain!important;-webkit-overflow-scrolling:touch!important;
  touch-action:pan-y!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .bk {
  grid-column:1!important;grid-row:1!important;justify-self:start!important;
  width:auto!important;min-width:112px!important;max-width:45%!important;
  height:34px!important;min-height:34px!important;max-height:34px!important;
  margin:0!important;padding:4px 12px!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > #stg.stage {
  grid-column:1!important;grid-row:2!important;justify-self:stretch!important;align-self:stretch!important;
  display:flex!important;position:relative!important;inset:auto!important;transform:none!important;float:none!important;
  flex-direction:column!important;align-items:stretch!important;justify-content:center!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:160px!important;max-height:none!important;
  margin:0!important;padding:8px 14px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .card:not(.stage) {
  grid-column:1!important;grid-row:3!important;justify-self:stretch!important;align-self:stretch!important;
  display:flex!important;position:relative!important;flex-direction:column!important;align-items:stretch!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:250px!important;max-height:none!important;
  margin:0!important;padding:8px 10px!important;box-sizing:border-box!important;overflow:visible!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .card:not(.stage) > .row.nw {
  display:flex!important;flex:0 0 auto!important;width:100%!important;min-height:26px!important;margin:0 0 2px!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .card:not(.stage) > p.mut {
  display:block!important;flex:0 0 auto!important;width:100%!important;margin:0 0 3px!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq {
  display:flex!important;position:relative!important;flex:1 1 auto!important;flex-direction:column!important;
  align-items:stretch!important;gap:5px!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:0!important;overflow:visible!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .row,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .rima-v29-tools,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .rima-v43-tools,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .catalog-attribution {
  flex:0 0 auto!important;width:100%!important;max-width:none!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .bsl:not([hidden]) {
  display:flex!important;flex:1 1 auto!important;flex-direction:column!important;flex-wrap:nowrap!important;
  align-items:stretch!important;gap:7px!important;
  width:calc(100% - 40px)!important;min-width:0!important;max-width:none!important;
  height:auto!important;min-height:88px!important;max-height:min(34vh,190px)!important;
  margin:6px auto 10px!important;padding:8px 10px!important;box-sizing:border-box!important;
  overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior-y:contain!important;
  -webkit-overflow-scrolling:touch!important;touch-action:pan-y!important;scrollbar-width:thin!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .bsl:not([hidden]) > .bi {
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:row!important;
  align-items:center!important;width:100%!important;min-width:0!important;max-width:100%!important;
  height:auto!important;min-height:76px!important;margin:0!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .card:not(.stage) > p.mut {
  display:none!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > p.mut {display:none!important}
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .row {
  min-height:32px!important;margin:0!important;gap:5px!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .row .tag,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .row button {
  min-height:30px!important;height:32px!important;padding:4px 8px!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .rima-v29-tools,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .rima-v43-tools {
  min-height:32px!important;margin:0 auto!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .rima-v29-tools button,
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) #bq > .rima-v43-tools button {
  min-height:30px!important;height:32px!important;padding:4px 12px!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao > #su > #lv:not([hidden]) > .btn.w {
  grid-column:1!important;grid-row:4!important;justify-self:stretch!important;
  width:100%!important;height:38px!important;min-height:38px!important;max-height:38px!important;margin:0!important
 }
}
</style>
<script id="rimalab-landscape-stage-and-list-runtime-v86">
(function(){
 'use strict';
 const body=document.body,root=document.documentElement,lv=document.getElementById('lv');
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (max-height:850px)');
 function apply(){
  if(!mq||!mq.matches||!body.classList.contains('pl')||body.classList.contains('pv')||!lv||lv.hidden)return;
  body.classList.add('rima-live-landscape');root.classList.add('rima-live-landscape');
  const su=document.querySelector('#ao > #su');
  if(su){
   su.style.setProperty('display','block','important');
   su.style.setProperty('column-count','1','important');
   su.querySelectorAll(':scope > .home-hero,:scope > #train-step-1,:scope > #train-step-2').forEach(el=>{
    el.style.setProperty('display','none','important');el.setAttribute('aria-hidden','true');
   });
  }
  const set=(el,k,v)=>el&&el.style.setProperty(k,v,'important');
  set(lv,'position','absolute');set(lv,'inset','4px 8px calc(108px + env(safe-area-inset-bottom,0px))');
  set(lv,'width','auto');set(lv,'height','auto');set(lv,'max-width','none');set(lv,'max-height','none');
  set(lv,'display','grid');set(lv,'grid-template-columns','minmax(0,1fr)');
  set(lv,'grid-template-rows','34px minmax(160px,auto) minmax(250px,auto) 38px');
  set(lv,'overflow-y','auto');set(lv,'overflow-x','hidden');set(lv,'touch-action','pan-y');
  const stage=document.getElementById('stg');
  if(stage){['left','right','transform','float'].forEach(k=>stage.style.removeProperty(k));set(stage,'width','100%');set(stage,'max-width','none')}
  if(typeof window.fixLandscapeList==='function')window.fixLandscapeList();
 }
 let queued=false;
 const schedule=()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;apply()})};
 if(lv&&window.MutationObserver)new MutationObserver(schedule).observe(lv,{attributes:true,attributeFilter:['hidden']});
 ['resize','orientationchange','pageshow'].forEach(e=>window.addEventListener(e,()=>{schedule();setTimeout(schedule,140);setTimeout(schedule,420)},{passive:true}));
 if(mq&&mq.addEventListener)mq.addEventListener('change',schedule);
 schedule();setTimeout(schedule,220);setTimeout(schedule,700);
})();
</script>'''
# V82's landscape observer also wrote height:100% and min-height:0 inline,
# collapsing the list inside its content-sized parent. Normalize its sizing at source.
old="set('height','100%');set('min-height','0');set('max-height','none');set('flex','1 1 0');set('flex-shrink','1');"
new="set('height','auto');set('min-height','88px');set('max-height','min(34vh,190px)');set('flex','1 1 auto');set('flex-shrink','1');"
if h.count(old)!=1: raise SystemExit('V86_FAIL: observer V82 de altura zero não encontrado')
h=h.replace(old,new,1)
old="set('display','flex');set('flex-direction','column');set('flex-wrap','nowrap');set('width','100%');set('max-width','100%');"
new="set('display','flex');set('flex-direction','column');set('flex-wrap','nowrap');set('width','calc(100% - 40px)');set('max-width','none');set('margin','6px auto 10px');"
if h.count(old)!=1: raise SystemExit('V86_FAIL: largura/centralização do observer V82 não encontrada')
h=h.replace(old,new,1)
h=h.replace('</body>',css+'\n</body>',1)

m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='105': raise SystemExit('V86_FAIL: versionCode base não é 105')
g=g[:m.start(1)]+'106'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.6.3': raise SystemExit('V86_FAIL: versionName base não é 3.6.3')
g=g[:m.start(1)]+'3.6.4'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V86_OK: hide setup step while live, full-width single-column stage, centered vertical beat list, full-card visibility, scrollable live screen; player and BPM engine untouched; 3.6.4/code106')
