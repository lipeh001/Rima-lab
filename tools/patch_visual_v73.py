#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V73_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-selection-recovery-player-favorites-v73' in h: raise SystemExit('V73_FAIL: patch já aplicado')

# 1) A rejected request must release the loading state and refresh the player.
old="const fail=()=>{if(my!=zTok)return;ZS.loadingAudio=0;if(fall)fall();zMsg('Esse beat não abriu. Escolha outra faixa.');};"
new="const fail=()=>{if(my!=zTok)return;ZS.loadingAudio=0;if(fall)fall();zMsg('Esse beat não abriu. Escolha outra faixa.');try{zBarUI()}catch(e){}};"
if h.count(old)!=1: raise SystemExit('V73_FAIL: handler de falha de áudio não encontrado')

h=h.replace(old,new,1)

# 2) Selecting another track cancels any outstanding request, clears the old
# error/pending state and MUST NOT auto-start the training stage. The previous
# V58 wrapper used the pending flag to call start()/lvStart(), causing the jump.
old="function zLP(i,auto,style){if(style&&ZLIB[style])ZS.s=style;"
new="""function zLP(i,auto,style){
 const __rimaWasRecovering=!!window.__rimaV58RecoveryPending;
 const __rimaWasLoading=!!(ZS&&ZS.loadingAudio);
 window.__rimaV58RecoveryPending=false;
 if(__rimaWasRecovering||__rimaWasLoading){try{zKill()}catch(e){}}
 zMsg('');
 if(style&&ZLIB[style])ZS.s=style;"""
if h.count(old)!=1: raise SystemExit('V73_FAIL: entrada de zLP não encontrada unicamente')
h=h.replace(old,new,1)

# Refresh title/genre even when the selection changes after an error while
# playback is stopped (zSwap only refreshes the bar while play===true).
old="pk();requestAnimationFrame(()=>{try{pk()}catch(e){}})}\\nfunction zFile(i)"
new="pk();requestAnimationFrame(()=>{try{pk()}catch(e){}});try{zBarUI()}catch(e){}}\\nfunction zFile(i)"
if h.count(old)!=1: raise SystemExit('V73_FAIL: final de zLP não encontrado unicamente')
h=h.replace(old,new,1)

# 3) Recover the title from the selected catalog entry if ZS.name is blank or
# has fallen back to the generic label. This uses the same key as the selected row.
old="if(!n)return;n.textContent=ZS.name||'Beat';s.textContent="
new="""if(!n)return;
if((!ZS.name||ZS.name==='Beat')&&ZS.k==='lib'&&ZS.key){
 const __rimaTrack=(ZLIB[ZS.s]&&ZLIB[ZS.s][1]||[]).find(item=>zKey(item)===ZS.key);
 if(__rimaTrack&&__rimaTrack[1])ZS.name=typeof rimaV59CleanTitle==='function'?rimaV59CleanTitle(__rimaTrack[1]):String(__rimaTrack[1]).trim();
}
n.textContent=ZS.name||'Beat';s.textContent="""
if h.count(old)!=1: raise SystemExit('V73_FAIL: origem do título do player não encontrada unicamente')
h=h.replace(old,new,1)

# 4) Favorites title cards inherited centered alignment from .mc. Match the
# category rows: text starts at the same left edge, with no phantom indent.
css=r'''<style id="rimalab-selection-recovery-player-favorites-v73">
#bp .rima-v43-fav-play,#bq .rima-v43-fav-play,#bbq .rima-v43-fav-play{
 display:flex!important;align-items:center!important;justify-content:flex-start!important;
 box-sizing:border-box!important;width:100%!important;min-width:0!important;
 text-align:left!important;text-indent:0!important;
 padding:9px 12px!important;margin:0!important
}
#bp .rima-v43-fav-play b,#bq .rima-v43-fav-play b,#bbq .rima-v43-fav-play b{
 display:-webkit-box!important;-webkit-box-orient:vertical!important;-webkit-line-clamp:2!important;
 width:100%!important;max-width:100%!important;min-width:0!important;
 margin:0!important;padding:0!important;text-align:left!important;text-indent:0!important;
 white-space:normal!important;overflow:hidden!important
}
#pbar #pwn{min-width:0!important;overflow:hidden!important}
</style>'''
pos=h.lower().rfind('</body>')
if pos<0: raise SystemExit('V73_FAIL: </body> ausente')
h=h[:pos]+css+'\\n'+h[pos:]

m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='92': raise SystemExit('V73_FAIL: versionCode base não é 92')
g=g[:m.start(1)]+'93'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.0': raise SystemExit('V73_FAIL: versionName base não é 3.5.0')
g=g[:m.start(1)]+'3.5.1'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V73_OK: cancel stale audio requests on selection; remove stale error; no forced auto-start; refresh player title/status; left-align favorites; 3.5.1/code93')
