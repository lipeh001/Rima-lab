#!/usr/bin/env python3
"""Consolidated Rima Lab runtime stability fixes: queue recovery, fast failure and stable typography."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
html_path = root / "app/src/main/assets/rima-lab.html"
if not html_path.is_file():
    raise SystemExit("RIMALAB_STABILITY_FAIL: HTML do app ausente")
html = html_path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global html
    count = html.count(old)
    if count == 1:
        html = html.replace(old, new, 1)
    elif count == 0 and new in html:
        return
    else:
        raise SystemExit(f"RIMALAB_STABILITY_FAIL: {label}: esperado 1 trecho, encontrado {count}")

# V95 used an undefined variable here. zLocLoad receives the active track key as ck.
replace_once(
    "window.rimaV41AdvanceFailedTrack(key)",
    "window.rimaV41AdvanceFailedTrack(ck)",
    "chave da faixa que falhou"
)

replace_once(
    "if(window.rimaV41AdvanceFailedTrack&&window.rimaV41AdvanceFailedTrack(ck)){zMsg('Beat indisponível. Procurando a próxima faixa…');return}",
    "if(window.rimaV41AdvanceFailedTrack&&window.rimaV41AdvanceFailedTrack(ck)){zMsg('');try{zBarUI()}catch(e){}return}",
    "estado visual depois do avanço automático"
)

# Refresh the Favorites queue from the real saved list before skipping a broken favorite.
# This prevents stale/removed favorites from being played and keeps recovery in the playlist.
old_queue = """ function advanceFailedTrack(key){
  if(!queue||!queue.length)return false;
  failedQueueKeys.add(String(key||''));
  for(let step=1;step<=queue.length;step++){
   const index=(qIndex+step)%queue.length,item=queue[index];
   if(!item||failedQueueKeys.has(item.key))continue;
   qIndex=index;playAt(index);return true;
  }
  return false;
 }"""
new_queue = """ function advanceFailedTrack(key){
  const failedKey=String(key||'');
  if(queueKind==='favorites'){
   const saved=new Set(readFav());
   queue=tracks().filter(t=>saved.has(t.key));
  }else if(queueKind==='category'&&ZS&&ZS.s){
   queue=tracks().filter(t=>t.cat===ZS.s);
  }
  if(!queue||!queue.length)return false;
  failedQueueKeys.add(failedKey);
  const failedIndex=queue.findIndex(t=>t.key===failedKey);
  qIndex=failedIndex>=0?failedIndex:-1;
  for(let step=1;step<=queue.length;step++){
   const index=(qIndex+step+queue.length)%queue.length,item=queue[index];
   if(!item||failedQueueKeys.has(item.key))continue;
   qIndex=index;playAt(index);return true;
  }
  return false;
 }"""
replace_once(old_queue, new_queue, "recuperação limitada à fila ativa")

# V91 was reapplying an inline !important font-size on every landscape layout pass,
# racing with the measured fit routine and causing 21.6px/28px oscillation.
replace_once(
    "font-size:clamp(28px,7vh,56px)!important;",
    "/* Word size is owned by V96 and fitMain, not by the landscape shell. */",
    "regra CSS de escala do V91"
)
replace_once(
    "function fitMain(){\n  const word=$('#cb'),stage=$('#stg');if(!word||!stage||!stage.clientWidth)return;\n  const text=(word.textContent||'').trim();if(!text)return;",
    "function fitMain(){\n  const word=$('#cb'),stage=$('#stg');if(!word||!stage||!stage.clientWidth)return;\n  if(word.classList.contains('rima-v95-word-content')){word.style.removeProperty('font-size');return;}\n  const text=(word.textContent||'').trim();if(!text)return;",
    "V36 não pode disputar escala com V96 no palco"
)

replace_once(
    "set(cb,'font-size','clamp(28px,7vh,56px)');",
    "/* V96 and fitMain own word sizing; avoid an inline !important race. */",
    "proprietário inline de escala do V91"
)

prefetch_queue = """ function prefetchNext(){
  if(!queue||queue.length<2||!ZS||ZS.k!=='lib'||ZS.rep==='one')return false;
  const currentKey=String(ZS.key||'');
  if(queueKind==='favorites'){
   const saved=new Set(readFav());
   const current=queue.find(t=>t.key===currentKey);
   queue=queue.filter(t=>saved.has(t.key)||t.key===currentKey);
   qIndex=queue.findIndex(t=>t.key===currentKey);
   if(qIndex<0&&current){queue.unshift(current);qIndex=0}
  }
  if(!queue.length||qIndex<0)return false;
  let candidate=null;
  for(let step=1;step<queue.length;step++){
   let index=qIndex+step;
   if(index>=queue.length){
    if(ZS.rep!=='all')break;
    index%=queue.length;
   }
   const item=queue[index];
   if(!item||item.key===currentKey||failedQueueKeys.has(item.key))continue;
   if(queueKind==='category'&&item.cat!==ZS.s)continue;
   if(queueKind==='favorites'&&!readFav().includes(item.key))continue;
   candidate=item;break;
  }
  if(!candidate)return false;
  const key=String(candidate.key||''),x=candidate.x;
  if(!key||!x||ZLOCAL.has(key)||ZDL[key]||ZDS[key]==='busy'||
     (window.RIMA_PRELOADED&&window.RIMA_PRELOADED.has(key))||
     (window.RIMA_PRELOAD_WAIT&&window.RIMA_PRELOAD_WAIT.has(key)))return false;
  const source=(x[10]===true&&x[9])?String(x[9]):String(x[0]||'');
  if(!source||source.startsWith('rima-generated://'))return false;
  try{const task=window.rimaPreloadTrack&&window.rimaPreloadTrack(key,source);if(task&&typeof task.catch==='function')task.catch(()=>{});return !!task}
  catch(_){return false}
 }
 window.rimaV41PrefetchNext=prefetchNext;
"""
replace_once(
    " window.rimaV41AdvanceFailedTrack=advanceFailedTrack;",
    prefetch_queue + " window.rimaV41AdvanceFailedTrack=advanceFailedTrack;",
    "pré-carregamento da próxima faixa da fila ativa"
)


# A failed download should not leave the user waiting on long network timeouts.
replace_once(
    "const timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),10000));",
    "const timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),7500));",
    "timeout do carregamento"
)
replace_once(
    "rej(new Error('tempo excedido'))}},8000);ZWAIT[k]",
    "rej(new Error('tempo excedido'))}},6000);ZWAIT[k]",
    "timeout do download nativo"
)
replace_once(
    "finish(reject,new Error('tempo excedido ao recuperar beat salvo')),6000);",
    "finish(reject,new Error('tempo excedido ao recuperar beat salvo')),4000);",
    "timeout da recuperação local"
)
replace_once(
    "if(ZDRILL_WAV_V8.size>3)ZDRILL_WAV_V8.delete(ZDRILL_WAV_V8.keys().next().value);",
    "if(ZDRILL_WAV_V8.size>2)ZDRILL_WAV_V8.delete(ZDRILL_WAV_V8.keys().next().value);",
    "limite de memória do cache de WAV Drill"
)

replace_once(
    "return saved?go().catch(()=>pull()):pull()}",
    """const preload=window.RIMA_PRELOAD_WAIT&&window.RIMA_PRELOAD_WAIT.get(k);
const readLocal=()=>go().then(ab=>{if(!ab||ab.byteLength<128)throw new Error('arquivo local incompleto');return ab});
if(saved||(window.RIMA_PRELOADED&&window.RIMA_PRELOADED.has(k)))return readLocal().catch(()=>pull());
if(preload)return preload.promise.then(readLocal).catch(()=>pull());
return pull()}""",
    "reutilização do próximo beat pré-carregado"
)
replace_once(
    "a.onplaying=()=>zSetPL(1);",
    "a.onplaying=()=>{zSetPL(1);try{if(window.rimaV41PrefetchNext)window.rimaV41PrefetchNext()}catch(e){}};",
    "início do pré-carregamento depois do primeiro áudio"
)

# Stable text layout: glyphs must be inline so long words can wrap; disable per-glyph
# transforms in this state to eliminate the one-frame grow/shrink effect.
marker = "rimalab-stability-queue-and-word-layout"
if marker not in html:
    css = r'''<style id="rimalab-stability-queue-and-word-layout">
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-challenge-copy{
 display:flex!important;align-items:center!important;justify-content:center!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
 text-wrap:balance!important;font-size:clamp(20px,5.5vh,46px)!important;
 line-height:1.08!important;letter-spacing:-.035em!important;
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-challenge-copy{
 display:block!important;position:relative!important;flex:1 1 auto!important;
 width:100%!important;max-width:100%!important;min-width:0!important;
 max-height:3.25em!important;overflow:hidden!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:break-word!important;text-wrap:balance!important;
 font-size:inherit!important;line-height:1.08!important;letter-spacing:inherit!important;
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content .rima-curve-char{
 display:inline!important;position:static!important;transform:none!important;animation:none!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
 vertical-align:baseline!important;
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content .rima-v79-word-token{
 display:inline!important;position:static!important;max-width:100%!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
}
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content>.rima-v79-stage-copy,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content>.rima-challenge-copy{
  font-size:clamp(20px,5.5vh,28px)!important;line-height:1.08!important;
  letter-spacing:-.035em!important;overflow-wrap:anywhere!important;word-break:break-word!important;
 }
}
</style>'''
    if "</body>" not in html:
        raise SystemExit("RIMALAB_STABILITY_FAIL: </body> ausente")
    html = html.replace("</body>", css + "\n</body>", 1)


# Preload only the next track in the active Favorites/category queue while the current beat plays.
if "rimalab-next-track-prefetch" not in html:
    prefetch_script = r'''<script id="rimalab-next-track-prefetch">
(function(){
 'use strict';
 const pending=window.RIMA_PRELOAD_WAIT=window.RIMA_PRELOAD_WAIT||new Map();
 const ready=window.RIMA_PRELOADED=window.RIMA_PRELOADED||new Set();
 window.rimaPreloadTrack=function(key,source){
  const k=String(key||''),src=String(source||'');
  if(!k||!src||src.indexOf('rima-generated://')===0||
     !(window.RimaNative&&typeof RimaNative.baixar==='function'))return false;
  if(ready.has(k))return Promise.resolve(true);
  if(pending.has(k))return pending.get(k).promise;
  if(pending.size>=1)return false;
  let resolve,reject;
  const promise=new Promise((yes,no)=>{resolve=yes;reject=no});
  const entry={promise,resolve,reject,timer:null};
  entry.timer=setTimeout(()=>{
   if(pending.get(k)!==entry)return;
   pending.delete(k);reject(new Error('prefetch excedeu o tempo limite'));
  },7500);
  pending.set(k,entry);
  try{RimaNative.baixar(k,src,0)}
  catch(e){pending.delete(k);clearTimeout(entry.timer);reject(e)}
  return promise;
 };
 const previous=window.__dl;
 window.__dl=function(key,status,permission){
  const k=String(key||''),entry=pending.get(k);
  if(entry&&Number(permission)===0){
   pending.delete(k);clearTimeout(entry.timer);
   if(status==='ok'){
    ready.add(k);
    while(ready.size>8)ready.delete(ready.values().next().value);
    entry.resolve(true);
   }else entry.reject(new Error('prefetch do próximo beat falhou'));
  }
  if(typeof previous==='function')return previous.apply(this,arguments);
 };
})();
</script>'''
    if "</body>" not in html:
        raise SystemExit("RIMALAB_STABILITY_FAIL: </body> ausente para prefetch")
    html = html.replace("</body>", prefetch_script + "\n</body>", 1)


# Long phrases in challenges must not stay split into per-character curved spans.
# Keep the curvature effect for short single words; flatten only long phrases so CSS
# can wrap at spaces and at long unbroken words without clipping the stage.
if "rimalab-plain-long-stage-copy" not in html:
    plain_flow = r'''<style id="rimalab-plain-long-stage-copy-style">
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap{
 display:flex!important;align-items:center!important;justify-content:center!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap>.rima-challenge-copy{
 display:block!important;flex:1 1 auto!important;position:relative!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
 text-wrap:balance!important;max-height:3.25em!important;overflow:hidden!important;
}
</style>
<script id="rimalab-plain-long-stage-copy">
(function(){
 'use strict';
 const cb=document.getElementById('cb');
 if(!cb)return;
 let queued=false;
 function apply(){
  const raw=String(cb.textContent||'').replace(/\u00a0/g,' ').replace(/\s+/g,' ').trim();
  if(!raw)return;
  const target=cb.querySelector(':scope > .rima-v79-stage-copy')||
               cb.querySelector(':scope > .rima-challenge-copy')||cb;
  const challenge=typeof mode!=='undefined'&&mode==='des';
  const shouldWrap=challenge||raw.length>=17||cb.scrollWidth>cb.clientWidth+8||(raw.length>=15&&raw.includes(' '));
  cb.classList.toggle('rima-v79-word-wrap',shouldWrap);
  cb.classList.toggle('rima-v79-very-long',raw.length>=34);
  if(raw.length<18){
   if(target.dataset.rimaPlainFlow)delete target.dataset.rimaPlainFlow;
   return;
  }
  cb.classList.add('rima-v95-word-content');
  if(target.dataset.rimaPlainFlow===raw)return;
  target.textContent=raw;
  target.dataset.rimaPlainFlow=raw;
 }
 function schedule(){
  if(queued)return;
  queued=true;
  requestAnimationFrame(()=>requestAnimationFrame(()=>{queued=false;apply()}));
 }
 const observer=new MutationObserver(schedule);
 observer.observe(cb,{childList:true,subtree:true,characterData:true});
 ['wWord','atqBar'].forEach(name=>{
  const original=window[name];
  if(typeof original!=='function'||original.__rimaPlainFlowWrapped)return;
  const wrapped=function(){const result=original.apply(this,arguments);schedule();return result};
  wrapped.__rimaPlainFlowWrapped=true;
  window[name]=wrapped;
 });
 window.rimaPlainLongStageCopyRefresh=schedule;
 schedule();
})();
</script>'''
    if "</body>" not in html:
        raise SystemExit("RIMALAB_STABILITY_FAIL: </body> ausente para texto longo")
    html = html.replace("</body>", plain_flow + "\\n</body>", 1)

# V80 must not recreate per-character inline-block spans after the plain-flow
# renderer has flattened a long phrase. Otherwise it reintroduces nowrap overflow.
replace_once(
    "groupCurveChars(wrapper);",
    "if(cb.dataset.rimaPlainFlow||wrapper.dataset.rimaPlainFlow)return;\n  groupCurveChars(wrapper);",
    "V80 não pode reintroduzir spans em frases de fluxo simples"
)

# Rotation can trigger the legacy V25 MutationObserver after the plain-flow renderer.
# Preserve the curve for short words, but never let it recreate per-character spans for
# a long phrase that has already been flattened for responsive wrapping.
replace_once(
    "const raw=(e.textContent||'').trim();if(!raw||e.dataset.rimaCurveText===raw)return;",
    "const raw=(e.textContent||'').trim();if(!raw||e.dataset.rimaCurveText===raw)return;\\n  if(e.dataset.rimaPlainFlow){e.dataset.rimaCurveText=raw;return;}",
    "V25 deve respeitar o fluxo simples de frases longas"
)
replace_once(
    "if(target.dataset.rimaPlainFlow)delete target.dataset.rimaPlainFlow;\\n   return;",
    "if(target.dataset.rimaPlainFlow)delete target.dataset.rimaPlainFlow;\\n   if(cb.dataset.rimaPlainFlow)delete cb.dataset.rimaPlainFlow;\\n   return;",
    "limpar marcador do fluxo simples ao voltar para palavra curta"
)
replace_once(
    "if(target.dataset.rimaPlainFlow===raw)return;\\n  target.textContent=raw;\\n  target.dataset.rimaPlainFlow=raw;",
    "const hasCurveChars=!!target.querySelector('.rima-curve-char');\\n  if(target.dataset.rimaPlainFlow===raw&&!hasCurveChars)return;\\n  target.textContent=raw;\\n  target.dataset.rimaPlainFlow=raw;\\n  cb.dataset.rimaPlainFlow=raw;",
    "reaplicar fluxo simples se spans reaparecerem após rotação"
)


# Responsive fit for wrapped phrases. V96's generic 46px cap can dominate short-but-wrapped
# challenge prompts, while V95's long-word rule can be overridden by the landscape shell.
# Keep the display type, but choose a size from the actual available viewport dimension.
marker = "rimalab-stage-wrap-responsive-fit-v97"
if marker not in html:
    responsive_fit = r'''<style id="rimalab-stage-wrap-responsive-fit-v97">
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap:not(.rima-v79-very-long),
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap:not(.rima-v79-very-long)>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap:not(.rima-v79-very-long)>.rima-challenge-copy{
 font-size:clamp(20px,5.5vw,28px)!important;
 letter-spacing:-.045em!important;line-height:1.08!important;
 max-width:100%!important;min-width:0!important;box-sizing:border-box!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
 text-wrap:balance!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-very-long,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-very-long>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-very-long>.rima-challenge-copy{
 font-size:clamp(13px,3.6vw,17px)!important;
 letter-spacing:-.06em!important;line-height:1.08!important;
 max-width:100%!important;min-width:0!important;box-sizing:border-box!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important;
 text-wrap:balance!important
}
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap:not(.rima-v79-very-long),
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap:not(.rima-v79-very-long)>.rima-v79-stage-copy,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content.rima-v79-word-wrap:not(.rima-v79-very-long)>.rima-challenge-copy{
  font-size:clamp(20px,5.5vh,28px)!important
 }
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content.rima-v79-very-long,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content.rima-v79-very-long>.rima-v79-stage-copy,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content.rima-v79-very-long>.rima-challenge-copy{
  font-size:clamp(13px,3.6vw,17px)!important
 }
}
</style>'''
    if "</body>" not in html:
        raise SystemExit("RIMALAB_STABILITY_FAIL: </body> ausente para ajuste responsivo")
    html = html.replace("</body>", responsive_fit + "\n</body>", 1)

html_path.write_text(html, encoding="utf-8")
print("RIMALAB_STABILITY_OK: auto-skip com a chave correta e somente na fila ativa; timeouts reduzidos; texto longo com quebra real e escala estável.")
