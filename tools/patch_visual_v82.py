#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V82_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-final-landscape-stack-and-clean-stage-v82' in h: raise SystemExit('V82_FAIL: patch já aplicado')
if 'rimalab-landscape-fit-and-tempo-style-v81' not in h: raise SystemExit('V82_FAIL: base V81 ausente')

# Remove the V79 placeholder bubble. Empty hint state must remain visually empty.
old="""  if(!unique.length){
   const wait=document.createElement('span');
   wait.textContent='As sugestões aparecem com a próxima palavra';
   wait.className='rima-v79-hint-wait';
   box.appendChild(wait);
  }
"""
if h.count(old)!=1: raise SystemExit('V82_FAIL: placeholder V79 não encontrado unicamente')
h=h.replace(old,'',1)

# The old animated pop on the countdown applies a scale+rotation to the main word,
# which makes the stage jump on every 3/2/1 update. Keep the count stable.
old="if(big)stamp(cb)"
if h.count(old)!=1: raise SystemExit('V82_FAIL: animação de contagem não encontrada unicamente')
h=h.replace(old,"if(big){cb.classList.remove('pop');cb.style.transform='none'}",1)

# Version 77 already defines Palavras at init and auto-selects the first valid beat
# on trainNext if the user has not selected one. Assert these invariants; don't replace them.
if "pk();setMode('pal');" not in h: raise SystemExit('V82_FAIL: inicialização Palavras não encontrada')
if "function selectDefault(){if(!window.ZS||ZS.key)return;" not in h: raise SystemExit('V82_FAIL: seleção automática do beat não encontrada')
if "zLP(0,0,'Boom bap')" not in h: raise SystemExit('V82_FAIL: seleção inicial do beat não encontrada')

css=r'''<style id="rimalab-final-landscape-stack-and-clean-stage-v82">
/* Remove the V79 empty-state chip completely; the area exists only for real suggestions. */
#lv:not([hidden]) #stg.stage #rm:empty{display:none!important;margin:0!important;padding:0!important;height:0!important;min-height:0!important}
#lv:not([hidden]) #stg.stage #rm .rima-v79-hint-wait{display:none!important}

/* Landscape is a single vertical stack regardless of whether the orientation class was toggled. */
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv) #lv:not([hidden]){
  display:grid!important;position:fixed!important;inset:4px 8px calc(88px + env(safe-area-inset-bottom,0px)) 8px!important;
  width:auto!important;height:auto!important;min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;
  grid-template-columns:minmax(0,1fr)!important;
  grid-template-rows:30px minmax(112px,.92fr) minmax(148px,1.08fr) 34px!important;
  gap:4px 0!important;align-items:stretch!important;align-content:stretch!important;
  margin:0!important;padding:0!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>*{grid-column:1!important;min-width:0!important;max-width:100%!important}
 html body.pl:not(.pv) #lv:not([hidden])>.bk{
  grid-row:1!important;justify-self:start!important;align-self:stretch!important;width:auto!important;
  min-width:108px!important;height:30px!important;min-height:30px!important;max-height:30px!important;
  margin:0!important;padding:3px 12px!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage{
  grid-row:2!important;display:flex!important;position:relative!important;flex-direction:column!important;
  width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:7px 12px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #cb{
  flex:0 1 auto!important;width:100%!important;max-width:100%!important;min-width:0!important;
  min-height:clamp(64px,12vh,104px)!important;max-height:clamp(64px,12vh,104px)!important;
  height:auto!important;margin:3px auto!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage){
  grid-row:3!important;display:flex!important;position:relative!important;flex-direction:column!important;
  align-items:stretch!important;width:100%!important;height:100%!important;min-width:0!important;
  min-height:0!important;max-width:100%!important;max-height:none!important;
  margin:0!important;padding:6px 9px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage)>.row.nw{
  display:flex!important;flex:0 0 25px!important;align-items:center!important;min-height:25px!important;
  height:25px!important;margin:0 0 1px!important;padding:0!important;gap:5px!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage)>p.mut{
  display:block!important;flex:0 0 12px!important;height:12px!important;min-height:12px!important;
  margin:0 0 2px!important;padding:0!important;font-size:9px!important;line-height:12px!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq{
  display:flex!important;position:relative!important;flex:1 1 0!important;flex-direction:column!important;
  grid-template-columns:minmax(0,1fr)!important;grid-template-rows:none!important;gap:3px!important;
  width:100%!important;height:auto!important;max-width:100%!important;max-height:none!important;
  min-width:0!important;min-height:0!important;margin:0!important;padding:0!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>p.mut:first-child{display:none!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row{
  display:flex!important;position:relative!important;flex:0 0 30px!important;flex-flow:row nowrap!important;
  align-items:center!important;width:100%!important;height:30px!important;min-height:30px!important;
  max-height:30px!important;margin:0!important;padding:0!important;gap:5px!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row>.tag.chip{
  display:flex!important;flex:1 1 0!important;align-items:center!important;justify-content:center!important;
  width:auto!important;min-width:0!important;max-width:none!important;height:30px!important;min-height:30px!important;
  margin:0!important;padding:3px 3px!important;font-size:clamp(9px,1vw,12px)!important;line-height:1.1!important;white-space:nowrap!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-tools{
  display:flex!important;position:relative!important;flex:0 0 34px!important;align-items:center!important;
  width:100%!important;height:34px!important;min-height:34px!important;max-height:34px!important;
  margin:0!important;padding:0!important;overflow:visible!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden]),
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden]),
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden]){
  display:flex!important;position:relative!important;flex:1 1 0!important;flex-direction:column!important;flex-wrap:nowrap!important;
  width:100%!important;max-width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;
  max-height:none!important;margin:0!important;padding:0!important;overflow-x:hidden!important;overflow-y:auto!important;
  overscroll-behavior-y:contain!important;-webkit-overflow-scrolling:touch!important;touch-action:pan-y!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi,
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden])>.bi,
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden])>.bi{
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:row!important;
  width:100%!important;min-width:0!important;max-width:100%!important;height:auto!important;min-height:64px!important;
  max-height:none!important;margin:0 0 4px!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.btn.w{
  grid-row:4!important;width:100%!important;height:34px!important;min-height:34px!important;max-height:34px!important;
  margin:0!important;padding:4px 8px!important
 }
}

/* Countdown digits remain stable; no scale/rotation frame-jump on every second. */
#lv:not([hidden]) #stg.stage #cb.pop{animation:none!important;transform:none!important}
</style>
<script id="rimalab-final-landscape-stack-and-clean-stage-runtime-v82">
(function(){
 'use strict';
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (min-width:560px)');
 const live=()=>!!(mq&&mq.matches&&document.body.classList.contains('pl')&&!document.body.classList.contains('pv')&&!document.getElementById('lv')?.hidden);
 function apply(){
  if(!live())return;
  const roots=['#bq>.bsl:not([hidden])','#bq>.rima-v43-favlist:not([hidden])','#bq>.rima-v42-favlist:not([hidden])'];
  roots.forEach(sel=>document.querySelectorAll(sel).forEach(list=>{
   const set=(k,v)=>list.style.setProperty(k,v,'important');
   set('display','flex');set('flex-direction','column');set('flex-wrap','nowrap');set('width','100%');set('max-width','100%');
   set('height','100%');set('min-height','0');set('max-height','none');set('flex','1 1 0');set('flex-shrink','1');
   set('overflow-x','hidden');set('overflow-y','auto');set('touch-action','pan-y');set('-webkit-overflow-scrolling','touch');
   list.querySelectorAll(':scope > .bi').forEach(card=>{
    const cs=(k,v)=>card.style.setProperty(k,v,'important');
    cs('display','flex');cs('flex','0 0 auto');cs('flex-direction','row');cs('width','100%');cs('min-width','0');
    cs('max-width','100%');cs('height','auto');cs('min-height','64px');cs('max-height','none');
   });
  }));
 }
 let pending=false;
 function schedule(){if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;apply()})}
 const bq=document.getElementById('bq');
 if(bq&&window.MutationObserver)new MutationObserver(schedule).observe(bq,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden','style']});
 ['resize','orientationchange','pageshow'].forEach(e=>window.addEventListener(e,()=>{schedule();setTimeout(schedule,120);setTimeout(schedule,360)},{passive:true}));
 if(mq&&mq.addEventListener)mq.addEventListener('change',schedule);
 schedule();setTimeout(schedule,200);setTimeout(schedule,700);
})();
</script>'''
h=h.replace('</body>',css+'\n</body>',1)

m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='101': raise SystemExit('V82_FAIL: versionCode base não é 101')
g=g[:m.start(1)]+'102'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.9': raise SystemExit('V82_FAIL: versionName base não é 3.5.9')
g=g[:m.start(1)]+'3.6.0'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V82_OK: remove V79 empty hint bubble; stable countdown; enforce full-width landscape stage above vertically scrollable beat list; preserve Palavras and default beat selection; 3.6.0/code102')
