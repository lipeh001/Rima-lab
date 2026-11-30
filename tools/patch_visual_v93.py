from pathlib import Path
import sys

root = Path(sys.argv[1])
html_path = root / "app" / "src" / "main" / "assets" / "rima-lab.html"
if not html_path.is_file():
    raise SystemExit(f"V93_FAIL: HTML do app ausente: {html_path}")

html = html_path.read_text(encoding="utf-8")
marker = "rimalab-live-stage-player-persistent-v93"
if marker in html:
    raise SystemExit("V93_FAIL: patch V93 já aplicado; não duplicar runtime.")

required = [
    "rimalab-player-stage-gate-runtime-v51",
    "window.rimaV51SyncPlayer",
    "rimalab-favorites-layout-runtime-v43",
]
missing = [item for item in required if item not in html]
if missing:
    raise SystemExit("V93_FAIL: pré-requisitos ausentes: " + ", ".join(missing))

css = r'''<style id="rimalab-live-stage-player-persistent-v93">
/* V93: the live-stage player follows stage + selected beat, not transient audio-playing state. */
body.rima-v93-live-stage-player #pbar{
 display:flex!important;visibility:visible!important;opacity:1!important;
 pointer-events:auto!important;z-index:12000!important
}
</style>'''

runtime = r'''<script id="rimalab-live-stage-player-persistent-v93-runtime">
(function(){
 'use strict';
 const body=document.body,lv=document.getElementById('lv'),bar=document.getElementById('pbar');
 if(!body||!lv||!bar)return;
 let queued=false;
 function selected(){
  const state=window.ZS||{};
  return state.k==='lib'&&!!String(state.key||'').trim();
 }
 function apply(){
  const setup=document.getElementById('train-step-2');
  const live=!lv.hidden&&(!setup||setup.hidden)&&!body.classList.contains('pv')&&!body.classList.contains('sy');
  const eligible=live&&selected();
  body.classList.toggle('rima-v93-live-stage-player',eligible);
  if(eligible){
   bar.style.removeProperty('display');
   bar.style.removeProperty('visibility');
   bar.style.removeProperty('opacity');
   bar.style.removeProperty('pointer-events');
  }
  return eligible;
 }
 function schedule(){
  if(queued)return;
  queued=true;
  requestAnimationFrame(function(){queued=false;apply()});
 }
 function wrap(name){
  const original=window[name];
  if(typeof original!=='function'||original.__rimaV93Wrapped)return;
  const wrapped=function(){
   const result=original.apply(this,arguments);
   schedule();
   return result;
  };
  wrapped.__rimaV93Wrapped=true;
  window[name]=wrapped;
 }
 ['zLP','zBarUI','zSetPL','rimaV41StartFavorites','rimaV51SyncPlayer'].forEach(wrap);
 const observer=new MutationObserver(schedule);
 observer.observe(body,{attributes:true,attributeFilter:['class']});
 observer.observe(lv,{attributes:true,attributeFilter:['hidden']});
 observer.observe(bar,{childList:true,subtree:true,characterData:true});
 window.addEventListener('resize',schedule,{passive:true});
 window.addEventListener('orientationchange',schedule,{passive:true});
 window.addEventListener('pageshow',schedule);
 document.addEventListener('visibilitychange',schedule);
 window.rimaV93SyncPlayer=apply;
 schedule();
 [80,220,500].forEach(delay=>setTimeout(schedule,delay));
})();
</script>'''

addition = "\n" + css + "\n" + runtime + "\n"
if "</body>" in html:
    html = html.replace("</body>", addition + "</body>", 1)
else:
    html += addition

html_path.write_text(html, encoding="utf-8")
print("V93_OK: player persistente somente no palco ao vivo com beat selecionado; estado não depende de áudio transitório.")
