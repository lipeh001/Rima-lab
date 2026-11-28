#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V83_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-landscape-viewport-and-catalog-tempo-v83' in h: raise SystemExit('V83_FAIL: patch já aplicado')
if 'rimalab-final-landscape-stack-and-clean-stage-v82' not in h: raise SystemExit('V83_FAIL: base V82 ausente')

# The Android landscape WebView is commonly narrower than 560 CSS px even when
# the physical screenshot is 1536 px wide. Lower only landscape breakpoints.
h,n=re.subn(r'(\(orientation:landscape\)\s+and\s+\(min-width:)\s*560px',r'\g<1>360px',h)
if n<8: raise SystemExit(f'V83_FAIL: poucos breakpoints horizontais atualizados: {n}')
h=h.replace("(orientation:landscape) and (min-width:560px)","(orientation:landscape) and (min-width:360px)")
h=h.replace("(orientation:landscape) and (max-height:420px) and (min-width:560px)","(orientation:landscape) and (max-height:420px) and (min-width:360px)")
h=h.replace("(orientation:landscape) and (min-width:560px) and (max-height:440px)","(orientation:landscape) and (min-width:360px) and (max-height:440px)")

old="return [audio,String(x[1]||'Beat'),Number(x[2])||0,Number(x[3])||0,id,st,String(x[6]||'Artista independente'),url,String(x[8]||'Licença na página'),download,allowed]};"
new="return [audio,String(x[1]||'Beat'),Number(x[2])||0,Number(x[3])||0,id,st,String(x[6]||'Artista independente'),url,String(x[8]||'Licença na página'),download,allowed,(Number(x[11])>=50&&Number(x[11])<=200)?Number(x[11]):0]};"
if h.count(old)!=1: raise SystemExit('V83_FAIL: normalizador do catálogo não encontrado unicamente')
h=h.replace(old,new,1)

old="ZS.name=(typeof rimaV59CleanTitle==='function'?rimaV59CleanTitle(x[1]):String(x[1]||'').replace(/[\\s\\u00A0]+/gu,' ').trim());ZS.bpm=ZS.b0=x[2]||ZLIB[ZS.s][0];ZS.off=x[3]||0;"
new="ZS.name=(typeof rimaV59CleanTitle==='function'?rimaV59CleanTitle(x[1]):String(x[1]||'').replace(/[\\s\\u00A0]+/gu,' ').trim());const catalogTempo=Number(x[2])>=50&&Number(x[2])<=200?Number(x[2]):(Number(x[11])>=50&&Number(x[11])<=200?Number(x[11]):0);ZS.catalogTempoHint=catalogTempo;ZS.bpm=ZS.b0=catalogTempo||ZLIB[ZS.s][0];ZS.off=x[3]||0;"
if h.count(old)!=1: raise SystemExit('V83_FAIL: atribuição BPM de seleção não encontrada unicamente')
h=h.replace(old,new,1)

old="if(b>=50&&b<=200){ZS.bpm=ZS.b0=b;"
new="if(b>=50&&b<=200&&!(ZS.catalogTempoHint>=50&&ZS.catalogTempoHint<=200)){ZS.bpm=ZS.b0=b;"
if h.count(old)!=1: raise SystemExit('V83_FAIL: fallback BPM do SoundCloud não encontrado unicamente')
h=h.replace(old,new,1)

h=h.replace("'an7_'+k","'an8_'+k")
old="const zAnGet=(k,d)=>{let a=ZMAN[k];if(!a)try{a=JSON.parse(localStorage.getItem('an8_'+k)||'null')}catch(e){}return a&&a.bpm>0&&a.g0>=0&&(!a.dur||Math.abs(a.dur-d)<.1)?a:null};"
new="const zAnGet=(k,d)=>{let a=ZMAN[k];if(!a||a.analysisVersion!==8)a=null;if(!a)try{a=JSON.parse(localStorage.getItem('an8_'+k)||'null')}catch(e){}return a&&a.analysisVersion===8&&a.bpm>0&&a.g0>=0&&(!a.dur||Math.abs(a.dur-d)<.1)?a:null};"
if h.count(old)!=1: raise SystemExit('V83_FAIL: leitura do cache de análise não encontrada unicamente')
h=h.replace(old,new,1)
old="const zAnPut=(k,a,d,status)=>{if(!k||!a||!(a.bpm>0)||!(a.g0>=0))return;try{localStorage.setItem('an8_'+k,JSON.stringify(Object.assign({dur:Math.round(d*100)/100,analysisStatus:status||'ok',analysisAt:Date.now()},a)))}catch(e){}};"
new="const zAnPut=(k,a,d,status)=>{if(!k||!a||!(a.bpm>0)||!(a.g0>=0))return;try{localStorage.setItem('an8_'+k,JSON.stringify(Object.assign({},a,{dur:Math.round(d*100)/100,analysisStatus:status||'ok',analysisAt:Date.now(),analysisVersion:8})))}catch(e){}};"
if h.count(old)!=1: raise SystemExit('V83_FAIL: gravação do cache de análise não encontrada unicamente')
h=h.replace(old,new,1)

css=r'''<style id="rimalab-landscape-viewport-and-catalog-tempo-v83">
@media (orientation:landscape) and (min-width:360px){
 html body.pl:not(.pv) #lv:not([hidden]){
  position:fixed!important;inset:4px 8px 8px 8px!important;
  display:grid!important;grid-template-columns:minmax(0,1fr)!important;
  grid-template-rows:24px minmax(0,.92fr) minmax(0,1.08fr) 28px!important;
  gap:3px 0!important;align-content:stretch!important;align-items:stretch!important;
  width:auto!important;height:auto!important;min-width:0!important;min-height:0!important;
  max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;
  overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>*{
  grid-column:1!important;min-width:0!important;width:100%!important;max-width:none!important;
  margin:0!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.bk{
  grid-row:1!important;justify-self:start!important;align-self:stretch!important;
  width:auto!important;min-width:104px!important;height:24px!important;min-height:24px!important;
  max-height:24px!important;padding:2px 10px!important;font-size:12px!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage{
  grid-row:2!important;display:flex!important;position:relative!important;flex-direction:column!important;
  align-items:stretch!important;justify-content:center!important;width:100%!important;height:100%!important;
  min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;
  margin:0!important;padding:5px 10px!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #ck{flex:0 0 auto!important;margin:0 0 2px!important}
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #cb{
  display:flex!important;flex:1 1 auto!important;align-items:center!important;justify-content:center!important;
  width:100%!important;max-width:100%!important;min-width:0!important;min-height:0!important;height:auto!important;
  max-height:100%!important;margin:0!important;padding:2px 8px!important;box-sizing:border-box!important;
  overflow:hidden!important;text-align:center!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #cs,
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #cn{margin:2px 0!important;max-width:100%!important}
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage){
  grid-row:3!important;display:flex!important;position:relative!important;flex-direction:column!important;
  align-items:stretch!important;width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;
  max-width:none!important;max-height:none!important;margin:0!important;padding:5px 8px!important;
  overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage)>.row.nw{
  display:flex!important;flex:0 0 20px!important;height:20px!important;min-height:20px!important;
  margin:0 0 1px!important;padding:0!important;gap:4px!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage)>p.mut{
  flex:0 0 10px!important;height:10px!important;min-height:10px!important;
  margin:0 0 1px!important;padding:0!important;font-size:9px!important;line-height:10px!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq{
  display:flex!important;position:relative!important;flex:1 1 0!important;flex-direction:column!important;
  width:100%!important;height:100%!important;max-width:100%!important;max-height:none!important;
  min-width:0!important;min-height:0!important;margin:0!important;padding:0!important;
  grid-template-columns:minmax(0,1fr)!important;grid-template-rows:none!important;gap:2px!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>p.mut:first-child{display:none!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row{
  display:flex!important;position:relative!important;flex:0 0 24px!important;flex-flow:row nowrap!important;
  width:100%!important;height:24px!important;min-height:24px!important;max-height:24px!important;
  margin:0!important;padding:0!important;gap:4px!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row>.tag.chip{
  display:flex!important;flex:1 1 0!important;align-items:center!important;justify-content:center!important;
  min-width:0!important;width:auto!important;max-width:none!important;height:24px!important;min-height:24px!important;
  margin:0!important;padding:2px!important;font-size:clamp(9px,1vw,11px)!important;white-space:nowrap!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-tools{
  display:flex!important;flex:0 0 26px!important;width:100%!important;height:26px!important;
  min-height:26px!important;max-height:26px!important;margin:0!important;padding:0!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden]),
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden]),
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden]){
  display:flex!important;position:relative!important;flex:1 1 0!important;flex-direction:column!important;
  flex-wrap:nowrap!important;width:100%!important;max-width:100%!important;height:100%!important;
  min-width:0!important;min-height:0!important;max-height:none!important;margin:0!important;padding:0!important;
  overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior-y:contain!important;
  -webkit-overflow-scrolling:touch!important;touch-action:pan-y!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi,
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden])>.rima-v43-fav-row,
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden])>.rima-v43-fav-row{
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:row!important;
  width:100%!important;min-width:0!important;max-width:100%!important;height:auto!important;
  min-height:48px!important;max-height:none!important;margin:0 0 3px!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.btn.w{
  grid-row:4!important;width:100%!important;height:28px!important;min-height:28px!important;
  max-height:28px!important;margin:0!important;padding:2px 8px!important
 }
 html body.pl:not(.pv) #pbar{
  left:8px!important;right:8px!important;bottom:calc(4px + env(safe-area-inset-bottom,0px))!important;
  width:auto!important;max-width:none!important;height:48px!important;min-height:48px!important;
  max-height:48px!important;margin:0!important;padding:3px 8px!important;flex-direction:row!important
 }
}
</style>
<script id="rimalab-landscape-viewport-runtime-v83">
(function(){
 'use strict';
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (min-width:360px)');
 const body=document.body,lv=document.getElementById('lv'),bar=document.getElementById('pbar');
 const live=()=>!!(mq&&mq.matches&&body.classList.contains('pl')&&!body.classList.contains('pv')&&lv&&!lv.hidden);
 function apply(){
  if(!live())return;
  body.classList.add('rima-live-landscape');document.documentElement.classList.add('rima-live-landscape');
  const set=(e,k,v)=>e&&e.style.setProperty(k,v,'important');
  set(lv,'left','8px');set(lv,'right','8px');set(lv,'top','4px');
  const visible=bar&&getComputedStyle(bar).display!=='none'&&bar.getBoundingClientRect().height>0;
  const reserve=visible?Math.max(54,window.innerHeight-bar.getBoundingClientRect().top+5):8;
  set(lv,'bottom','calc('+Math.ceil(reserve)+'px + env(safe-area-inset-bottom,0px))');
  set(lv,'width','auto');set(lv,'max-width','none');set(lv,'margin','0');
  const roots=['#bq>.bsl:not([hidden])','#bq>.rima-v43-favlist:not([hidden])','#bq>.rima-v42-favlist:not([hidden])'];
  roots.forEach(sel=>document.querySelectorAll(sel).forEach(list=>{
   const put=(k,v)=>set(list,k,v);
   put('display','flex');put('flex-direction','column');put('flex-wrap','nowrap');put('width','100%');
   put('max-width','100%');put('height','100%');put('min-height','0');put('max-height','none');
   put('flex','1 1 0');put('overflow-x','hidden');put('overflow-y','auto');put('touch-action','pan-y');
   list.querySelectorAll(':scope > .bi,:scope > .rima-v43-fav-row').forEach(card=>{
    const c=(k,v)=>set(card,k,v);
    c('display','flex');c('flex','0 0 auto');c('flex-direction','row');c('width','100%');
    c('min-width','0');c('max-width','100%');c('height','auto');c('min-height','48px');c('max-height','none');
   });
  }));
 }
 let pending=false;
 function schedule(){if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;apply()})}
 if(lv&&window.MutationObserver)new MutationObserver(schedule).observe(lv,{attributes:true,attributeFilter:['hidden']});
 const bq=document.getElementById('bq');
 if(bq&&window.MutationObserver)new MutationObserver(schedule).observe(bq,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden','style']});
 ['resize','orientationchange','pageshow'].forEach(e=>window.addEventListener(e,()=>{schedule();setTimeout(schedule,100);setTimeout(schedule,320)},{passive:true}));
 if(mq&&mq.addEventListener)mq.addEventListener('change',schedule);
 schedule();setTimeout(schedule,180);setTimeout(schedule,650);
})();
</script>'''
h=h.replace('</body>',css+'\n</body>',1)

m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='102': raise SystemExit('V83_FAIL: versionCode base não é 102')
g=g[:m.start(1)]+'103'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.6.0': raise SystemExit('V83_FAIL: versionName base não é 3.6.0')
g=g[:m.start(1)]+'3.6.1'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print(f'V83_OK: landscape CSS at 360 CSS px; full-width stage and vertical selector; responsive player reservation; per-track catalog BPM hints; invalidate an7 cache; 3.6.1/code103')
