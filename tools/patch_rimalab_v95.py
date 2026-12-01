#!/usr/bin/env python3
from pathlib import Path
import sys
import re

root = Path(sys.argv[1]).resolve()
html_path = root / "app/src/main/assets/rima-lab.html"
if not html_path.is_file():
    raise SystemExit("V95_FAIL: HTML do app ausente")
h = html_path.read_text(encoding="utf-8")
marker = "rimalab-v95-player-queue-recovery-stable-word"
def once(old, new, label):
    global h
    n = h.count(old)
    if n == 1:
        h = h.replace(old, new, 1)
        return
    if n == 0 and new in h:
        return
    raise SystemExit(f"V95_FAIL: {label}: expected one original or already-patched segment; found {n}")
# V51 can reapply display:none!important inline after V93/V94 remove it.
# Match the specificity of the legacy body.pl:not(.sy):not(.rima-player-visible) #pbar rule.
player_css = r'''<style id="rimalab-v95-player-queue-recovery-stable-word">
body.pl:not(.sy).rima-v93-live-stage-player #pbar,
body.pl:not(.sy).rima-v51-player-eligible #pbar{
 display:flex!important;visibility:visible!important;opacity:1!important;
 pointer-events:auto!important;z-index:12000!important
}
body.pl:not(.sy).rima-v93-live-stage-player #pbar *{pointer-events:auto!important}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-challenge-copy{
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 max-height:3.25em!important;overflow:hidden!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:break-word!important;text-wrap:balance!important;
 font-size:clamp(22px,6.5vh,52px)!important;line-height:1.08!important;
 letter-spacing:-.025em!important;text-align:center!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-very-long,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-very-long>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content.rima-v79-very-long>.rima-challenge-copy{
 font-size:clamp(15px,4vw,22px)!important;letter-spacing:-.04em!important;
 overflow-wrap:anywhere!important;word-break:break-all!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content .rima-curve-char{
 display:inline!important;position:static!important;transform:none!important;
 vertical-align:baseline!important;white-space:normal!important
}
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>.card:not(.stage) #bq .bsl:not([hidden]),
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>.card:not(.stage) #bq .rima-v43-favlist:not([hidden]){
  min-height:0!important;overflow-y:auto!important;overflow-x:hidden!important;
  -webkit-overflow-scrolling:touch!important;overscroll-behavior-y:contain!important;
  touch-action:pan-y!important;pointer-events:auto!important
 }
}
</style>'''
once("function zWordFitV95_PLACEHOLDER(){", "function zWordFitV95_PLACEHOLDER(){", "sentinela") if "function zWordFitV95_PLACEHOLDER(){" in h else None

# Route media/decode failures through the active queue before the legacy fallback stops playback.
fallback_old = "function zFallback(msg){\n zEC=[];if(!play)return;\n const text="
fallback_new = "function zFallback(msg){\n zEC=[];if(!play)return;\n try{const failedKey=String(ZS&&ZS.key||'');if(failedKey&&window.rimaV41AdvanceFailedTrack&&window.rimaV41AdvanceFailedTrack(failedKey)){window.__rimaLastAutoSkippedKey=failedKey;zMsg('Beat indisponível. Procurando a próxima faixa…');return}}catch(e){window.__rimaQueueRecoveryError=String(e&&e.message||e)}\n const text="
once(fallback_old, fallback_new, "queue recovery must intercept zFallback before it stops playback")

# Remove transient inline font-size writes from wWord. The old countdown may remain large;
# the first actual word now uses one stable responsive CSS rule from its first painted frame.
once("w.style.fontSize=L>78?'21px':L>60?'23px':L>44?'27px':L>32?'32px':L>24?'38px':'44px';",
     "w.classList.add('rima-v95-word-content');w.classList.remove('rima-word-fitting');w.style.removeProperty('font-size');",
     "challenge word font-size")
once("w.style.fontSize=L>40?'26px':L>18?'34px':'56px';",
     "w.classList.add('rima-v95-word-content');w.classList.remove('rima-word-fitting');w.style.removeProperty('font-size');",
     "normal word font-size")
# V31's MutationObserver used to write a large cap then shrink it one frame later.
once("if(!e||!stage||!stage.clientWidth)return;\n  const text=(e.textContent||'').trim();",
     "if(!e||!stage||!stage.clientWidth)return;\n  if(e.classList.contains('rima-v95-word-content')){e.style.removeProperty('font-size');return;}\n  const text=(e.textContent||'').trim();",
     "word-fit observer transient resize")

once("let td=an.drop>0?g0+Math.round((an.drop-g0)/br)*br:-1;",
     "let td=-1;if(an.drop>0){const q=(an.drop-g0)/br,nearest=Math.round(q),k=Math.abs(q-nearest)<=.04?nearest:Math.ceil(q-.02);td=g0+k*br}",
     "analysis drop must not snap countdown backwards")

# Never snap the detected downbeat backwards to an earlier grid beat. The previous
# nearest-beat rule could start 3-2-1 before the first audible transient by up to 0.45 beat.
once("if(sv)td=sv.p+Math.round((td-sv.p)/br)*br;else{const q=td/br,k4=Math.round(q/4)*4,k1=Math.round(q),k=Math.abs(q-k4)<=.6?k4:k1;if(k>=1&&Math.abs(q-k)<=.45)td=k*br}",
     "if(sv){const q=(td-sv.p)/br,k=Math.ceil(q-0.02);if(k>=1&&k-q<=.52)td=sv.p+k*br}else{const q=td/br,k=Math.ceil(q-0.02);if(k>=1&&k-q<=.52)td=k*br}",
     "saved beat phase must not snap countdown backwards")

once("const q=td/br,k4=Math.round(q/4)*4,k1=Math.round(q),k=Math.abs(q-k4)<=.6?k4:k1;if(k>=1&&Math.abs(q-k)<=.45)td=k*br",
     "const q=td/br,k=Math.ceil(q-0.02);if(k>=1&&k-q<=.52)td=k*br",
     "downbeat snap must not move countdown before detected onset")

# Keep the player's visibility deterministic; no audio-playing transition is required
# to keep the controls mounted once the live stage has a selected library track.
old_final = "const finalFail=()=>{if(my!=zTok)return;ZS.loadingAudio=0;if(fall)fall();zMsg('Esse beat não abriu. Escolha outra faixa.');try{zBarUI()}catch(e){}};"
new_final = "const finalFail=()=>{if(my!=zTok)return;ZS.loadingAudio=0;try{if(window.rimaV41AdvanceFailedTrack&&window.rimaV41AdvanceFailedTrack(key)){zMsg('Beat indisponível. Procurando a próxima faixa…');return}}catch(e){}if(fall)fall();zMsg('Esse beat não abriu. Escolha outra faixa.');try{zBarUI()}catch(e){}};"
once(old_final, new_final, "auto-skip on failed audio")

# Bound failed network and saved-file recovery waits so one broken source cannot stall the queue.
once("const timer=setTimeout(()=>{if(!settled){settled=true;delete ZWAIT[k];rej(new Error('tempo excedido'))}},32000);",
     "const timer=setTimeout(()=>{if(!settled){settled=true;delete ZWAIT[k];rej(new Error('tempo excedido'))}},8000);",
     "native download timeout")
once("const timer=setTimeout(()=>finish(reject,new Error('tempo excedido ao recuperar beat salvo')),32000);",
     "const timer=setTimeout(()=>finish(reject,new Error('tempo excedido ao recuperar beat salvo')),6000);",
     "native saved retry timeout")
once("const timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),35000));",
     "const timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),10000));",
     "audio load timeout")
once("const retryTimeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de recuperação excedido')),35000));",
     "const retryTimeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de recuperação excedido')),6000));",
     "saved recovery timeout")

# Expose a bounded queue-aware skip. Favorites queues contain favorites only; category
# queues contain the selected category only. Each failed key is tried at most once per queue.
anchor = " let queue=null,qIndex=0,queueKind='',internalPlay=false,frozenTime=null;"
once(anchor, anchor + "\n const failedQueueKeys=new Set();", "queue failure state")
once("  queue=all.filter(t=>saved.includes(t.key));queueKind='favorites';",
     "  failedQueueKeys.clear();queue=all.filter(t=>saved.includes(t.key));queueKind='favorites';",
     "reset favorites queue failures")
once("  const all=tracks().filter(t=>t.cat===cat);if(!all.length)return;\n  queue=all;queueKind='category';",
     "  const all=tracks().filter(t=>t.cat===cat);if(!all.length)return;\n  failedQueueKeys.clear();queue=all;queueKind='category';",
     "reset category queue failures")
anchor2 = " window.rimaV29PlayFav=startFavorites;"
insert = """ function advanceFailedTrack(key){
  if(!queue||!queue.length)return false;
  failedQueueKeys.add(String(key||''));
  for(let step=1;step<=queue.length;step++){
   const index=(qIndex+step)%queue.length,item=queue[index];
   if(!item||failedQueueKeys.has(item.key))continue;
   qIndex=index;playAt(index);return true;
  }
  return false;
 }
 window.rimaV41AdvanceFailedTrack=advanceFailedTrack;
"""
once(anchor2, insert + anchor2, "queue failure skip export")

# Remove three verified no-op markers left by earlier patches. Their globals/IDs have
# no consumers in the shipped runtime; their executable bodies only set unused flags.
for tag, block_id in [
    ("script", "rimalab-startup-unfreeze-v57"),
    ("script", "rimalab-word-render-recovery-and-normal-timer-v78"),
    ("style", "rimalab-hints-single-owner-v92"),
]:
    pattern = re.compile(r'<'+tag+r'\s+id="'+re.escape(block_id)+r'">.*?</'+tag+r'>', re.S)
    h, removed = pattern.subn('', h)
    if removed > 1 or (removed == 0 and block_id in h):
        raise SystemExit(f"V95_FAIL: cleanup {block_id}: expected one removable block or already absent; found {removed}")

# Strong specificity for hidden list scroll area in landscape; preserve touch scrolling.
if marker not in h:
    h = h.replace("</body>", "\n" + player_css + "\n</body>", 1) if "</body>" in h else h + "\n" + player_css
html_path.write_text(h, encoding="utf-8")
print("V95_OK: player live persistente; fila de favoritos/categoria avança ao falhar; timeouts limitados; palavra sem salto de escala; lista horizontal rolável.")
