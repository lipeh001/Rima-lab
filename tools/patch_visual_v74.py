#!/usr/bin/env python3
from pathlib import Path
import re, sys

root = Path(sys.argv[1]).resolve()
hp = root / 'app/src/main/assets/rima-lab.html'
gp = next((p for p in (root / 'app/build.gradle', root / 'app/build.gradle.kts') if p.exists()), None)
if not hp.is_file() or gp is None:
    raise SystemExit('V74_FAIL: HTML/Gradle ausente')
h = hp.read_text(encoding='utf-8')
g = gp.read_text(encoding='utf-8')
marker = 'rimalab-saved-audio-recovery-v74'
if marker in h:
    raise SystemExit('V74_FAIL: patch já aplicado')
if 'rimalab-selection-recovery-player-favorites-v73' not in h:
    raise SystemExit('V74_FAIL: base V73 ausente')

# Download a fresh copy of a saved beat through the existing Android bridge.
# This is only called after a saved local beat cannot be decoded.
pos = h.find('const ZFETCHING_V8=')
if pos < 0:
    raise SystemExit('V74_FAIL: ponto de inserção do helper não encontrado')
new_get = r'''function zBeatGetFreshV74(key){
 const k=String(key||ZS.key||''),L=(ZLIB[ZS.s]||[])[1]||[];
 const it=L.find(y=>zKey(y)===k)||ZMETA[k]||null;
 const allowed=!!(it&&it[10]===true&&it[9]);
 const source=allowed?String(it[9]):String((it&&it[0])||ZS.src||'');
 if(!(window.RimaNative&&RimaNative.baixar)||!source)return Promise.reject(new Error('sem fonte para recuperar o beat salvo'));
 const fetchLocal=()=>fetch('dl/'+encodeURIComponent(k)+'.mp3',{cache:'no-store'}).then(r=>{
  if(!r.ok)throw new Error('arquivo recuperado indisponível');
  return r.arrayBuffer();
 }).then(ab=>{if(!ab||ab.byteLength<128)throw new Error('arquivo recuperado incompleto');return ab});
 return new Promise((resolve,reject)=>{
  let settled=false;
  const finish=(fn,value)=>{if(settled)return;settled=true;clearTimeout(timer);delete ZWAIT[k];fn(value)};
  const timer=setTimeout(()=>finish(reject,new Error('tempo excedido ao recuperar beat salvo')),32000);
  ZWAIT[k]=[v=>finish(resolve,v),e=>finish(reject,e||new Error('falha ao recuperar beat salvo'))];
  try{RimaNative.baixar(k,source,0)}catch(e){finish(reject,e)}
 }).then(fetchLocal);
}
'''
h = h[:pos] + new_get + h[pos:]

# Retry exactly once when a locally saved beat is present but its bytes cannot
# be decoded. Keep the same zTok guard so changing tracks cancels stale retries.
a = h.find('function zLocLoad(')
b = h.find('\n/* lembra onde você parou', a)
if a < 0 or b < 0:
    raise SystemExit('V74_FAIL: função zLocLoad não encontrada')
new_loc = r'''function zLocLoad(my,get,ck,hint,fall){ini();try{ctx.resume()}catch(e){}let had=0;try{had=ck&&(ZMAN[ck]||localStorage.getItem('an7_'+ck))}catch(e){}ZS.analysisCached=!!had;zMsg(had?'Abrindo o beat salvo...':'Preparando o beat...');
let decoded=0,savedRetry=0;
const isSaved=()=>{try{return !!(ck&&((ZLOCAL&&ZLOCAL.has(ck))||(ZDL&&ZDL[ck])||localStorage.getItem('rima_auto_saved_'+ck)==='1'))}catch(e){return !!(ck&&((ZLOCAL&&ZLOCAL.has(ck))||(ZDL&&ZDL[ck])))} };
const finalFail=()=>{if(my!=zTok)return;ZS.loadingAudio=0;if(fall)fall();zMsg('Esse beat não abriu. Escolha outra faixa.');try{zBarUI()}catch(e){}};
const timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),35000));
const accept=buf=>{if(my!=zTok||!play)return;decoded=1;ZS.loadingAudio=0;
const seguro=an=>(an&&isFinite(an.bpm)&&an.bpm>=50&&an.bpm<=170&&isFinite(an.g0)&&an.g0>=0)?{bpm:an.bpm,g0:an.g0,drop:isFinite(an.drop)&&an.drop>0?an.drop:-1}:{bpm:hint||90,g0:0,drop:-1};
const a=zA=new WAP(buf);a.onplaying=()=>zSetPL(1);a.onpause=a.onwaiting=()=>zSetPL(0);a.onended=()=>zEnd(my);
const cached=ck&&zAnGet(ck,buf.duration);ZS.analysisCached=!!cached;const provisional=cached?seguro(cached):{bpm:hint||90,g0:0,drop:-1};
try{ZS.dp=1;zGridSet(my,provisional)}catch(e){try{ZS.dp=1;zGridSet(my,{bpm:90,g0:0,drop:-1})}catch(e2){ZS.dp=0;zMsg('Beat carregado. Ajustando a grade básica.')}}
try{const p=a.play();if(p&&p.catch)p.catch(()=>{if(my==zTok)finalFail()})}catch(e){finalFail();return}try{zBarUI()}catch(e){}
if(cached){ZS.analysisCached=1;return}
if(ck&&ZANALYZING.has(ck)){ZS.dp=0;zBarUI();return}
if(ck)ZANALYZING.add(ck);
zAnalyzeAsync(buf,hint,an=>{if(ck)ZANALYZING.delete(ck);const finalAn=an?seguro(an):provisional;/* Salva o resultado mesmo se o usuário trocar de beat antes do fim; a próxima reprodução já reutiliza essa análise. */zAnPut(ck,finalAn,buf.duration,an?'ok':'fallback');if(my!=zTok||!play)return;if(an&&WD&&WD.ph===0&&WD.nw===0){try{ZS.dp=1;zGridSet(my,finalAn)}catch(e){ZS.dp=0}}else{ZS.dp=0;zBarUI()}});
};
const fail=err=>{if(my!=zTok)return;if(!decoded&&!savedRetry&&ZS.k==='lib'&&isSaved()&&typeof zBeatGetFreshV74==='function'){
 savedRetry=1;ZS.loadingAudio=1;zMsg('Recuperando o beat salvo...');try{zBarUI()}catch(e){}
 const retryTimeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de recuperação excedido')),35000));
 Promise.race([Promise.resolve().then(()=>zBeatGetFreshV74(ck)),retryTimeout]).then(ab=>ctx.decodeAudioData(ab&&ab.slice?ab.slice(0):ab)).then(accept).catch(finalFail);return;
 }finalFail()};
Promise.race([Promise.resolve().then(get),timeout]).then(ab=>ctx.decodeAudioData(ab)).then(accept).catch(fail)}'''
h = h[:a] + new_loc + h[b:]

# Version bump for this targeted saved-file recovery only.
m = re.search(r'\bversionCode\s*(?:=\s*)?(\d+)', g)
if not m or m.group(1) != '93':
    raise SystemExit('V74_FAIL: versionCode base não é 93')
g = g[:m.start(1)] + '94' + g[m.end(1):]
m = re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']', g)
if not m or m.group(1) != '3.5.1':
    raise SystemExit('V74_FAIL: versionName base não é 3.5.1')
g = g[:m.start(1)] + '3.5.2' + g[m.end(1):]

# Add a marker outside the executable flow for reliable auditability.
style = '<style id="rimalab-saved-audio-recovery-v74">#pbar #pwn{min-width:0!important;overflow:hidden!important}</style>\n'
pos = h.lower().rfind('</body>')
if pos < 0:
    raise SystemExit('V74_FAIL: </body> ausente')
h = h[:pos] + style + h[pos:]
hp.write_text(h, encoding='utf-8')
gp.write_text(g, encoding='utf-8')
print('V74_OK: one-shot fresh-download retry for undecodable saved audio; stale retries cancelled by zTok; 3.5.2/code94')