#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V84_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-horizontal-stage-width-only-v84' in h: raise SystemExit('V84_FAIL: patch já aplicado')
if 'rimalab-landscape-viewport-and-catalog-tempo-v83' not in h: raise SystemExit('V84_FAIL: base V83 ausente')

# Remove V83's player and viewport runtime wholesale; restore V82-era player rules.
h,n=re.subn(r'<style id="rimalab-landscape-viewport-and-catalog-tempo-v83">[\s\S]*?</style>\s*<script id="rimalab-landscape-viewport-runtime-v83">[\s\S]*?</script>','',h,count=1)
if n!=1: raise SystemExit('V84_FAIL: bloco de layout/player V83 não encontrado')

# Undo the global landscape breakpoint changes introduced by V83, preserving all
# earlier CSS/JS behavior. The new stage-only layout below has its own 360px gate.
h=h.replace('(orientation:landscape) and (min-width:360px)','(orientation:landscape) and (min-width:560px)')

# Restore the BPM selection, catalog normalization, SoundCloud fallback and cache
# exactly to the V82 implementation. Do not retain V83 tempo-engine changes.
old="return [audio,String(x[1]||'Beat'),Number(x[2])||0,Number(x[3])||0,id,st,String(x[6]||'Artista independente'),url,String(x[8]||'Licença na página'),download,allowed,(Number(x[11])>=50&&Number(x[11])<=200)?Number(x[11]):0]};"
new="return [audio,String(x[1]||'Beat'),Number(x[2])||0,Number(x[3])||0,id,st,String(x[6]||'Artista independente'),url,String(x[8]||'Licença na página'),download,allowed]};"
if h.count(old)!=1: raise SystemExit('V84_FAIL: normalizador BPM V83 não encontrado')
h=h.replace(old,new,1)

old="ZS.name=(typeof rimaV59CleanTitle==='function'?rimaV59CleanTitle(x[1]):String(x[1]||'').replace(/[\\s\\u00A0]+/gu,' ').trim());const catalogTempo=Number(x[2])>=50&&Number(x[2])<=200?Number(x[2]):(Number(x[11])>=50&&Number(x[11])<=200?Number(x[11]):0);ZS.catalogTempoHint=catalogTempo;ZS.bpm=ZS.b0=catalogTempo||ZLIB[ZS.s][0];ZS.off=x[3]||0;"
new="ZS.name=(typeof rimaV59CleanTitle==='function'?rimaV59CleanTitle(x[1]):String(x[1]||'').replace(/[\\s\\u00A0]+/gu,' ').trim());ZS.bpm=ZS.b0=x[2]||ZLIB[ZS.s][0];ZS.off=x[3]||0;"
if h.count(old)!=1: raise SystemExit('V84_FAIL: atribuição BPM V83 não encontrada')
h=h.replace(old,new,1)

old="if(b>=50&&b<=200&&!(ZS.catalogTempoHint>=50&&ZS.catalogTempoHint<=200)){ZS.bpm=ZS.b0=b;"
new="if(b>=50&&b<=200){ZS.bpm=ZS.b0=b;"
if h.count(old)!=1: raise SystemExit('V84_FAIL: fallback SoundCloud V83 não encontrado')
h=h.replace(old,new,1)

# Restore old cache namespace and record shape, so previous analyses are reused.
h=h.replace("'an8_'+","'an7_'+")
old="const zAnGet=(k,d)=>{let a=ZMAN[k];if(!a||a.analysisVersion!==8)a=null;if(!a)try{a=JSON.parse(localStorage.getItem('an7_'+k)||'null')}catch(e){}return a&&a.analysisVersion===8&&a.bpm>0&&a.g0>=0&&(!a.dur||Math.abs(a.dur-d)<.1)?a:null};"
new="const zAnGet=(k,d)=>{let a=ZMAN[k];if(!a)try{a=JSON.parse(localStorage.getItem('an7_'+k)||'null')}catch(e){}return a&&a.bpm>0&&a.g0>=0&&(!a.dur||Math.abs(a.dur-d)<.1)?a:null};"
if h.count(old)!=1: raise SystemExit('V84_FAIL: leitura de cache V83 não encontrada')
h=h.replace(old,new,1)
old="const zAnPut=(k,a,d,status)=>{if(!k||!a||!(a.bpm>0)||!(a.g0>=0))return;try{localStorage.setItem('an7_'+k,JSON.stringify(Object.assign({},a,{dur:Math.round(d*100)/100,analysisStatus:status||'ok',analysisAt:Date.now(),analysisVersion:8})))}catch(e){}};"
new="const zAnPut=(k,a,d,status)=>{if(!k||!a||!(a.bpm>0)||!(a.g0>=0))return;try{localStorage.setItem('an7_'+k,JSON.stringify(Object.assign({dur:Math.round(d*100)/100,analysisStatus:status||'ok',analysisAt:Date.now()},a)))}catch(e){}};"
if h.count(old)!=1: raise SystemExit('V84_FAIL: gravação de cache V83 não encontrada')
h=h.replace(old,new,1)

css=r'''<style id="rimalab-horizontal-stage-width-only-v84">
/* Horizontal-only repair: keep the existing player and detection engine untouched. */
@media (orientation:landscape) and (min-width:360px) {
 html body.pl:not(.pv) #lv:not([hidden]) {
  position:fixed!important;left:8px!important;right:8px!important;top:4px!important;
  bottom:calc(92px + env(safe-area-inset-bottom,0px))!important;
  display:grid!important;grid-template-columns:minmax(0,1fr)!important;
  grid-template-rows:24px minmax(0,1fr) minmax(0,1.08fr) 28px!important;
  gap:4px 0!important;align-items:stretch!important;align-content:stretch!important;
  width:auto!important;max-width:none!important;min-width:0!important;
  height:auto!important;max-height:none!important;min-height:0!important;
  margin:0!important;padding:0!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.bk {
  grid-row:1!important;grid-column:1/-1!important;justify-self:start!important;
  width:auto!important;min-width:104px!important;height:24px!important;min-height:24px!important;
  max-height:24px!important;margin:0!important;padding:2px 10px!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage {
  grid-row:2!important;grid-column:1/-1!important;justify-self:stretch!important;align-self:stretch!important;
  display:flex!important;position:relative!important;left:0!important;right:0!important;
  transform:none!important;float:none!important;clear:both!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:100%!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:6px 12px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #ck {flex:0 0 auto!important}
 html body.pl:not(.pv) #lv:not([hidden])>#stg.stage #cb {
  display:flex!important;flex:1 1 auto!important;align-items:center!important;justify-content:center!important;
  width:100%!important;min-width:0!important;max-width:100%!important;
  height:auto!important;min-height:0!important;max-height:100%!important;
  margin:0!important;box-sizing:border-box!important;overflow:hidden!important;text-align:center!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage) {
  grid-row:3!important;grid-column:1/-1!important;justify-self:stretch!important;align-self:stretch!important;
  display:flex!important;position:relative!important;flex-direction:column!important;align-items:stretch!important;
  width:100%!important;min-width:0!important;max-width:none!important;
  height:100%!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:5px 8px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq {
  display:flex!important;position:relative!important;flex:1 1 0!important;flex-direction:column!important;
  width:100%!important;min-width:0!important;max-width:100%!important;
  height:100%!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:0!important;overflow:hidden!important
 }
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden]),
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden]),
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v42-favlist:not([hidden]) {
  display:flex!important;position:relative!important;flex:1 1 0!important;flex-direction:column!important;
  width:100%!important;min-width:0!important;max-width:100%!important;
  height:100%!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:0!important;overflow-x:hidden!important;overflow-y:auto!important;
  -webkit-overflow-scrolling:touch!important;overscroll-behavior-y:contain!important;touch-action:pan-y!important
 }
 html body.pl:not(.pv) #lv:not([hidden])>.btn.w {
  grid-row:4!important;grid-column:1/-1!important;width:100%!important;
  height:28px!important;min-height:28px!important;max-height:28px!important;margin:0!important
 }
}
</style>
<script id="rimalab-horizontal-stage-width-runtime-v84">
(function(){
 'use strict';
 const mq=window.matchMedia&&window.matchMedia('(orientation:landscape) and (min-width:360px)');
 const lv=document.getElementById('lv');
 function apply(){
  if(!mq||!mq.matches||!document.body.classList.contains('pl')||document.body.classList.contains('pv')||!lv||lv.hidden)return;
  const set=(el,k,v)=>el&&el.style.setProperty(k,v,'important');
  set(lv,'left','8px');set(lv,'right','8px');set(lv,'top','4px');
  set(lv,'bottom','calc(92px + env(safe-area-inset-bottom,0px))');
  set(lv,'width','auto');set(lv,'max-width','none');set(lv,'margin','0');
  const stage=document.getElementById('stg');
  if(stage&&stage.parentElement===lv){
   ['left','right','transform','float'].forEach(k=>stage.style.removeProperty(k));
   set(stage,'display','flex');set(stage,'position','relative');set(stage,'grid-column','1 / -1');
   set(stage,'width','100%');set(stage,'min-width','0');set(stage,'max-width','none');
   set(stage,'justify-self','stretch');set(stage,'align-self','stretch');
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
if not m or m.group(1)!='103': raise SystemExit('V84_FAIL: versionCode base não é 103')
g=g[:m.start(1)]+'104'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.6.1': raise SystemExit('V84_FAIL: versionName base não é 3.6.1')
g=g[:m.start(1)]+'3.6.2'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V84_OK: restored V82 tempo engine/cache and pre-V83 player CSS; horizontal-only stage full-width repair; 3.6.2/code104')
