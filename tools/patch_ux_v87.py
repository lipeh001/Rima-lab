#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V87_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-interaction-transition-cache-v87' in h: raise SystemExit('V87_FAIL: patch já aplicado')
if 'rimalab-final-landscape-stack-and-clean-stage-v82' not in h and 'rimalab-horizontal-page-scroll-and-touch-gutter-v85' not in h:
 raise SystemExit('V87_FAIL: base do app desconhecida')

# Patch zLocLoad at build time: keep its closure/native pipeline intact (no runtime eval).
load_start=h.find('function zLocLoad(')
load_end=h.find('\n/* lembra onde você parou',load_start)
if load_start<0 or load_end<0: raise SystemExit('V87_FAIL: zLocLoad source boundaries not found')
load=h[load_start:load_end]
old_timeout="const timeout=new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),35000));"
new_timeout="const makeTimeout=()=>new Promise((_,rej)=>setTimeout(()=>rej(new Error('tempo de carregamento excedido')),35000));"
if load.count(old_timeout)!=1: raise SystemExit('V87_FAIL: zLocLoad timeout not unique')
load=load.replace(old_timeout,new_timeout,1)
old_accept="decoded=1;ZS.loadingAudio=0;"
new_accept="decoded=1;ZS.loadingAudio=0;if(ck&&window.__rimaDecodedPutV87)window.__rimaDecodedPutV87(ck,buf);"
if load.count(old_accept)!=1: raise SystemExit('V87_FAIL: zLocLoad accept point not unique')
load=load.replace(old_accept,new_accept,1)
old_race="Promise.race([Promise.resolve().then(get),timeout]).then(ab=>ctx.decodeAudioData(ab)).then(accept).catch(fail)"
new_race="const hot=ck&&window.__rimaDecodedGetV87?window.__rimaDecodedGetV87(ck):null;const inflight=ck&&window.__rimaDecodedAwaitV87?window.__rimaDecodedAwaitV87(ck):null;if(hot)Promise.resolve(hot).then(accept).catch(fail);else if(inflight)Promise.race([inflight,makeTimeout()]).then(accept).catch(fail);else Promise.race([Promise.resolve().then(get),makeTimeout()]).then(ab=>ctx.decodeAudioData(ab)).then(accept).catch(fail)"
if load.count(old_race)!=1: raise SystemExit('V87_FAIL: zLocLoad audio race not unique')
load=load.replace(old_race,new_race,1)
h=h[:load_start]+load+h[load_end:]

# Patch only the V41 queue manager. Stable track IDs are re-resolved against the
# current catalog whenever the queue is advanced, so a background catalog refresh
# cannot make an old array index point at a different beat.
start=h.find('<script id="rimalab-playlist-player-landscape-v41">')
if start<0: raise SystemExit('V87_FAIL: gerenciador de fila V41 não encontrado')
end=h.find('</script>',start)
if end<0: raise SystemExit('V87_FAIL: fim do gerenciador V41 não encontrado')
v=h[start:end+9]

old="""  function playAt(i){
   if(!queue||!queue.length)return;
   i=(i+queue.length)%queue.length;const t=queue[i];if(!t)return;
   qIndex=i;internalPlay=true;
   try{window.zLP(t.i,0,t.cat)}finally{internalPlay=false}
   queueKind=queueKind||'category';
   setTimeout(syncQueueButtons,80);
  }"""
new="""  function refreshQueue(){
   if(!queue)return;
   const anchor=queue[qIndex]&&queue[qIndex].key?String(queue[qIndex].key):String(ZS&&ZS.key||'');
   const seen=new Set(),fresh=[];
   for(const t of queue){
    if(!t||!t.cat||!t.key||seen.has(String(t.key)))continue;
    const rows=(ZLIB[t.cat]&&ZLIB[t.cat][1])||[];
    const i=rows.findIndex(x=>keyOf(x)===String(t.key));
    if(i<0)continue;
    seen.add(String(t.key));fresh.push({cat:t.cat,x:rows[i],i,key:String(t.key)});
   }
   queue=fresh;
   if(!queue.length){qIndex=0;return}
   const current=queue.findIndex(t=>t.key===anchor);
   if(current>=0)qIndex=current;
   else qIndex=Math.max(0,Math.min(qIndex,queue.length-1));
  }
  function uniqueTracks(items){
   const seen=new Set(),out=[];
   for(const t of items||[]){if(!t||!t.key||seen.has(String(t.key)))continue;seen.add(String(t.key));out.push(t)}
   return out;
  }
  function playAt(i){
   refreshQueue();
   if(!queue||!queue.length)return;
   i=Math.max(0,Math.min(queue.length-1,Math.floor(Number(i)||0)));
   const t=queue[i];if(!t)return;
   const rows=(ZLIB[t.cat]&&ZLIB[t.cat][1])||[];
   const resolved=rows.findIndex(x=>keyOf(x)===String(t.key));
   if(resolved<0){queue.splice(i,1);return playAt(Math.min(i,queue.length-1))}
   queue[i]={cat:t.cat,x:rows[resolved],i:resolved,key:String(t.key)};
   qIndex=i;internalPlay=true;
   try{window.zLP(resolved,0,t.cat)}finally{internalPlay=false}
   queueKind=queueKind||'category';
   setTimeout(syncQueueButtons,80);
  }"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: função playAt não encontrada unicamente')
v=v.replace(old,new,1)

old="""  function startFavorites(k){
   const all=tracks(),saved=readFav();
   queue=all.filter(t=>saved.includes(t.key));queueKind='favorites';
   if(!queue.length){queue=null;return}
   let i=queue.findIndex(t=>t.key===String(k));if(i<0)i=0;
   playAt(i);
  }
  function startCategory(cat,index){
   const all=tracks().filter(t=>t.cat===cat);if(!all.length)return;
   queue=all;queueKind='category';
   const i=queue.findIndex(t=>t.i===index);playAt(i<0?0:i);
  }"""
new="""  function startFavorites(k){
   const all=tracks(),saved=new Set(readFav());
   queue=uniqueTracks(all.filter(t=>saved.has(String(t.key))));queueKind='favorites';
   if(!queue.length){queue=null;qIndex=0;queueKind='';syncQueueButtons();return}
   let i=queue.findIndex(t=>t.key===String(k));if(i<0)i=0;
   playAt(i);
  }
  function startCategory(cat,index){
   const rows=(ZLIB[cat]&&ZLIB[cat][1])||[];
   const selected=rows[index],selectedKey=selected?keyOf(selected):String(ZS&&ZS.key||'');
   const all=tracks().filter(t=>t.cat===cat);queue=uniqueTracks(all);queueKind='category';
   if(!queue.length){queue=null;qIndex=0;queueKind='';syncQueueButtons();return}
   qIndex=queue.findIndex(t=>t.key===selectedKey);
   if(qIndex<0)qIndex=0;
   syncQueueButtons();
  }"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: startFavorites/startCategory não encontrados')
v=v.replace(old,new,1)

old="""  const wrapped=function(s){queue=null;qIndex=0;queueKind='';const r=oldLS.apply(this,arguments);syncQueueButtons();return r};"""
new="""  const wrapped=function(s){
    const keepActive=!!(window.play&&ZS&&ZS.k==='lib'&&ZS.key&&queue&&queue.length);
    const r=oldLS.apply(this,arguments);
    if(!keepActive){queue=null;qIndex=0;queueKind=''}
    else refreshQueue();
    syncQueueButtons();return r
   };"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: wrapper zLS não encontrado')
v=v.replace(old,new,1)

old="""  window.zStep=function(d){
   if(queue&&queue.length){
    if(ZS.rep==='one'){playAt(qIndex);return}
    let n=qIndex+(d<0?-1:1);
    if(n<0)n=ZS.rep==='all'?queue.length-1:0;
    if(n>=queue.length)n=ZS.rep==='all'?0:queue.length-1;
    if(n===qIndex&&ZS.rep!=='all')return;
    playAt(n);return;
   }
   return oldStep&&oldStep(d);
  };"""
new="""  window.zStep=function(d){
   if(queue&&queue.length){
    refreshQueue();if(!queue.length)return oldStep&&oldStep(d);
    if(ZS.rep==='one'){playAt(qIndex);return}
    let n=qIndex+(d<0?-1:1);
    if(n<0)n=ZS.rep==='all'?queue.length-1:0;
    if(n>=queue.length)n=ZS.rep==='all'?0:queue.length-1;
    if(n===qIndex&&ZS.rep!=='all')return;
    playAt(n);return;
   }
   return oldStep&&oldStep(d);
  };"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: wrapper zStep não encontrado')
v=v.replace(old,new,1)

old="""  window.zShuf=function(){
   if(queue&&queue.length>1){
    ZS.shuf^=1;
    if(ZS.shuf){const current=queue[qIndex],rest=queue.filter((_,i)=>i!==qIndex);for(let i=rest.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[rest[i],rest[j]]=[rest[j],rest[i]]}queue=[current,...rest];qIndex=0}
    else if(queueKind==='favorites'){const saved=readFav();queue=tracks().filter(t=>saved.includes(t.key));qIndex=Math.max(0,queue.findIndex(t=>t.key===String(ZS.key)))}
    else {const cat=ZS.s;queue=tracks().filter(t=>t.cat===cat);qIndex=Math.max(0,queue.findIndex(t=>t.key===String(ZS.key)))}
    syncQueueButtons();if(typeof window.zBarUI==='function')zBarUI();return;
   }
   return oldShuffle&&oldShuffle();
  };"""
new="""  window.zShuf=function(){
   if(queue&&queue.length>1){
    refreshQueue();if(!queue||queue.length<2)return;
    const currentKey=String(ZS&&ZS.key||'');
    ZS.shuf^=1;
    if(ZS.shuf){
     const current=queue.find(t=>t.key===currentKey)||queue[qIndex];
     const rest=queue.filter(t=>t.key!==current.key);
     for(let i=rest.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[rest[i],rest[j]]=[rest[j],rest[i]]}
     queue=[current,...rest];qIndex=0;
    }else if(queueKind==='favorites'){
     const saved=new Set(readFav());queue=uniqueTracks(tracks().filter(t=>saved.has(String(t.key))));qIndex=Math.max(0,queue.findIndex(t=>t.key===currentKey));
    }else{
     const cat=(queue.find(t=>t.key===currentKey)||queue[qIndex]||{}).cat||ZS.s;
     queue=uniqueTracks(tracks().filter(t=>t.cat===cat));qIndex=Math.max(0,queue.findIndex(t=>t.key===currentKey));
    }
    syncQueueButtons();if(typeof window.zBarUI==='function')zBarUI();return;
   }
   return oldShuffle&&oldShuffle();
  };"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: wrapper zShuf não encontrado')
v=v.replace(old,new,1)

old="""  const oldEnd=window.zEnd;
  if(typeof oldEnd==='function'&&!oldEnd.__rimaV41){
   const wrapped=function(){
    if(queue&&queue.length&&ZS.k==='lib'){
     if(ZS.rep==='one'){playAt(qIndex);return}
     if(qIndex<queue.length-1){playAt(qIndex+1);return}
     if(ZS.rep==='all'){playAt(0);return}
     queue=null;qIndex=0;queueKind='';
    }
    return oldEnd.apply(this,arguments);
   };wrapped.__rimaV41=true;window.zEnd=wrapped;
  }"""
new="""  const oldEnd=window.zEnd;
  let lastEndToken=-1,lastEndAt=-Infinity;
  if(typeof oldEnd==='function'&&!oldEnd.__rimaV41){
   const wrapped=function(my){
    const token=Number.isFinite(Number(my))?Number(my):Number(window.zTok||0);
    if(token!==Number(window.zTok||0))return;
    const now=performance.now();
    if(token===lastEndToken&&now-lastEndAt<1600)return;
    lastEndToken=token;lastEndAt=now;
    if(queue&&queue.length&&ZS.k==='lib'){
     refreshQueue();
     if(queue&&queue.length&&ZS.rep==='one')return oldEnd.apply(this,arguments);
     if(queue&&queue.length&&qIndex<queue.length-1){
      try{window.zAutoSaveFinishedBeatV8&&window.zAutoSaveFinishedBeatV8()}catch(_){}
      playAt(qIndex+1);return;
     }
     if(queue&&queue.length&&ZS.rep==='all'){
      try{window.zAutoSaveFinishedBeatV8&&window.zAutoSaveFinishedBeatV8()}catch(_){}
      playAt(0);return;
     }
     queue=null;qIndex=0;queueKind='';
    }
    return oldEnd.apply(this,arguments);
   };wrapped.__rimaV41=true;window.zEnd=wrapped;
  }"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: wrapper zEnd não encontrado')
v=v.replace(old,new,1)

old="  window.rimaV41StartFavorites=startFavorites;"
new="""  window.rimaV41StartFavorites=startFavorites;
  window.__rimaQueueSnapshotV87=function(){
   refreshQueue();
   return {kind:queueKind,index:qIndex,repeat:ZS&&ZS.rep||'off',items:(queue||[]).map(t=>({category:t.cat,key:String(t.key),index:t.i}))};
  };
  window.__rimaQueueNextV87=function(){
   refreshQueue();if(!queue||!queue.length||ZS&&ZS.rep==='one')return null;
   let i=qIndex+1;if(i>=queue.length){if(ZS&&ZS.rep==='all')i=0;else return null}
   const t=queue[i];return t?{category:t.cat,key:String(t.key),index:t.i}:null;
  };"""
if v.count(old)!=1: raise SystemExit('V87_FAIL: ponto de exposição da fila não encontrado')
v=v.replace(old,new,1)

h=h[:start]+v+h[end+9:]

# Inject the stage transition status and decoded-audio prefetch logic without adding CSS.
runtime=r'''<script id="rimalab-interaction-transition-cache-v87">
(function(){
 'use strict';
 const body=document.body,stage=document.getElementById('stg');
 const liveStage=()=>!!(window.play&&stage&&!stage.hidden&&document.getElementById('lv')&&!document.getElementById('lv').hidden&&!body.classList.contains('pv'));
 const decoded=new Map(),pending=new Map();let decodedBytes=0,prefetchBusy=null,pendingStageKey='';
 const MAX_BYTES=40*1024*1024,MAX_ITEMS=2;
 function putDecoded(key,buffer){
  key=String(key||'');if(!key||!buffer||!(buffer.duration>0))return;
  const bytes=(buffer.length||0)*(buffer.numberOfChannels||1)*4;
  if(bytes>MAX_BYTES)return;
  if(decoded.has(key)){decodedBytes-=decoded.get(key).bytes;decoded.delete(key)}
  while(decoded.size>=MAX_ITEMS||decodedBytes+bytes>MAX_BYTES){
   const first=decoded.keys().next().value;if(!first)break;
   decodedBytes-=decoded.get(first).bytes;decoded.delete(first);
  }
  decoded.set(key,{buffer,bytes,at:Date.now()});decodedBytes+=bytes;
 }
 function getDecoded(key){
  key=String(key||'');const entry=decoded.get(key);if(!entry)return null;
  decoded.delete(key);decoded.set(key,entry);return entry.buffer;
 }
 window.__rimaDecodedPutV87=putDecoded;
 window.__rimaDecodedGetV87=getDecoded;
 window.__rimaDecodedAwaitV87=key=>pending.get(String(key||''))||null;

 // Reuse an already decoded AudioBuffer while preserving the original zLocLoad scope.
 const decoded=new Map(),pending=new Map();let decodedBytes=0,prefetchBusy=null,pendingStageKey='';
 const MAX_BYTES=40*1024*1024,MAX_ITEMS=2;
 function putDecoded(key,buffer){
  key=String(key||'');if(!key||!buffer||!(buffer.duration>0))return;
  const bytes=(buffer.length||0)*(buffer.numberOfChannels||1)*4;
  if(bytes>MAX_BYTES)return;
  if(decoded.has(key)){decodedBytes-=decoded.get(key).bytes;decoded.delete(key)}
  while(decoded.size>=MAX_ITEMS||decodedBytes+bytes>MAX_BYTES){
   const first=decoded.keys().next().value;if(!first)break;
   decodedBytes-=decoded.get(first).bytes;decoded.delete(first);
  }
  decoded.set(key,{buffer,bytes,at:Date.now()});decodedBytes+=bytes;
 }
 function getDecoded(key){
  key=String(key||'');const entry=decoded.get(key);if(!entry)return null;
  decoded.delete(key);decoded.set(key,entry);return entry.buffer;
 }
 window.__rimaDecodedPutV87=putDecoded;
 window.__rimaDecodedGetV87=getDecoded;
 window.__rimaDecodedAwaitV87=key=>pending.get(String(key||''))||null;

 // Tell the user that the next track is being prepared. The stage is reset only
 // after the selected beat has actually been decoded and its grid has been set.
 const oldLP=window.zLP;
 if(typeof oldLP==='function'&&!oldLP.__rimaTransitionV87){
  const wrapped=function(i,a,s){
   const cat=s&&ZLIB[s]?s:ZS.s,rows=(ZLIB[cat]&&ZLIB[cat][1])||[],row=rows[Number(i)],targetKey=row&&typeof zKey==='function'?String(zKey(row)):'';
   if(liveStage()&&targetKey&&targetKey!==String(ZS.key||'')){
    pendingStageKey=targetKey;
    const ck=document.getElementById('ck'),cb=document.getElementById('cb'),cs=document.getElementById('cs');
    if(ck)ck.textContent='Próxima faixa';
    if(cb)cb.textContent='🎧';
    if(cs)cs.textContent='Preparando o próximo beat. O palco inicia automaticamente assim que carregar.';
   }else if(liveStage()&&targetKey&&targetKey===String(ZS.key||'')&&ZS.loadingAudio){
    return false;
   }
   const result=oldLP.apply(this,arguments);
   if(pendingStageKey&&String(ZS.key||'')!==pendingStageKey)pendingStageKey='';
   return result;
  };
  wrapped.__rimaTransitionV87=true;window.zLP=wrapped;
 }

 const oldWStart=window.wStart;
 if(typeof oldWStart==='function'&&!oldWStart.__rimaTransitionV87){
  const wrapped=function(){
   const result=oldWStart.apply(this,arguments);
   if(pendingStageKey&&String(ZS.key||'')===pendingStageKey&&liveStage()){
    const ck=document.getElementById('ck'),cb=document.getElementById('cb');
    if(ck)ck.textContent='Prepare-se';
    if(cb)cb.textContent='🎧';
    pendingStageKey='';
   }
   return result;
  };
  wrapped.__rimaTransitionV87=true;window.wStart=wrapped;
 }
 const oldFallback=window.zFallback;
 if(typeof oldFallback==='function'&&!oldFallback.__rimaTransitionV87){
  const wrapped=function(){pendingStageKey='';return oldFallback.apply(this,arguments)};
  wrapped.__rimaTransitionV87=true;window.zFallback=wrapped;
 }

 function prefetchNext(){
  if(prefetchBusy||!liveStage()||!ZS||ZS.k!=='lib'||!ZS.key||!window.__rimaQueueNextV87)return;
  let next=null;try{next=window.__rimaQueueNextV87()}catch(_){}
  if(!next||!next.key||next.key===String(ZS.key)||decoded.has(next.key)||pending.has(next.key))return;
  const rows=(ZLIB[next.category]&&ZLIB[next.category][1])||[],index=rows.findIndex(x=>String(zKey(x))===String(next.key));
  if(index<0)return;
  const row=rows[index],saved={s:ZS.s,i:ZS.i,k:ZS.k,tab:ZS.tab,key:ZS.key,src:ZS.src,lid:ZS.lid,name:ZS.name,b0:ZS.b0,bpm:ZS.bpm,off:ZS.off,adj:ZS.adj};
  let request;
  try{
   ZS.s=next.category;ZS.i=index;ZS.k='lib';ZS.tab='lib';ZS.key=String(next.key);
   ZS.src=row[0];ZS.lid=row[7]||'';ZS.name=String(row[1]||'Beat');
   ZS.b0=Number(row[2])||ZLIB[next.category][0];ZS.bpm=ZS.b0;ZS.off=Number(row[3])||0;ZS.adj=0;
   request=window.zBeatGet();
  }catch(e){request=Promise.reject(e)}
  finally{Object.assign(ZS,saved)}
  if(!request||typeof request.then!=='function')return;
  prefetchBusy=String(next.key);
  const task=Promise.resolve(request).then(ab=>{
   const copy=ab&&ab.slice?ab.slice(0):ab;
   return ctx.decodeAudioData(copy);
  }).then(buffer=>{
   putDecoded(next.key,buffer);
   try{
    const hint=Number(row[2])||ZLIB[next.category][0];
    if(typeof zAnGet==='function'&&!zAnGet(next.key,buffer.duration)&&typeof zAnalyzeAsync==='function'&&typeof zAnPut==='function'){
     zAnalyzeAsync(buffer,hint,an=>{if(an)try{zAnPut(next.key,an,buffer.duration,'preloaded')}catch(_){}});
    }
   }catch(_){}
   return buffer;
  }).catch(()=>null).finally(()=>{
   pending.delete(String(next.key));
   if(prefetchBusy===String(next.key))prefetchBusy=null;
  });
  pending.set(String(next.key),task);
 }
 const oldGrid=window.zGridSet;
 if(typeof oldGrid==='function'&&!oldGrid.__rimaPrefetchV87){
  const wrapped=function(){
   const result=oldGrid.apply(this,arguments);
   setTimeout(prefetchNext,500);
   return result;
  };
  wrapped.__rimaPrefetchV87=true;window.zGridSet=wrapped;
 }
 const oldStart=window.lvStart;
 if(typeof oldStart==='function'&&!oldStart.__rimaPrefetchV87){
  const wrapped=function(){const result=oldStart.apply(this,arguments);setTimeout(prefetchNext,700);return result};
  wrapped.__rimaPrefetchV87=true;window.lvStart=wrapped;
 }

 // Re-synchronize the existing player controls and labels after rotation or
 // returning to the app; this does not alter player markup or styling.
 let syncTimer=0;
 function syncPlayer(){
  clearTimeout(syncTimer);
  syncTimer=setTimeout(()=>{
   try{if(typeof zBarUI==='function')zBarUI();if(typeof zUI==='function')zUI();if(window.rimaPlayerTitleRefreshV76)window.rimaPlayerTitleRefreshV76()}catch(_){}
  },100);
 }
 ['orientationchange','resize','pageshow'].forEach(e=>window.addEventListener(e,syncPlayer,{passive:true}));
 if(window.visualViewport)window.visualViewport.addEventListener('resize',syncPlayer,{passive:true});
 window.addEventListener('visibilitychange',()=>{if(!document.hidden)syncPlayer()});
 window.__rimaInteractionDiagnosticsV87=()=>({
  cacheEntries:decoded.size,cacheBytes:decodedBytes,pendingKeys:Array.from(pending.keys()),
  queue:window.__rimaQueueSnapshotV87?window.__rimaQueueSnapshotV87():null,
  stagePendingKey:pendingStageKey
 });
})();
</script>'''
if '</body>' not in h: raise SystemExit('V87_FAIL: </body> não encontrado')
h=h.replace('</body>',runtime+'\n</body>',1)

# Confirm no CSS or visual tokens were modified/added by this patch.
if '<style' in runtime.lower(): raise SystemExit('V87_FAIL: patch de interação não pode adicionar CSS')
m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='106': raise SystemExit('V87_FAIL: versionCode base não é 106')
g=g[:m.start(1)]+'107'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.6.4': raise SystemExit('V87_FAIL: versionName base não é 3.6.4')
g=g[:m.start(1)]+'3.6.5'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V87_OK: stable-key playlist transitions; category browsing preserves active queue; duplicate end-event guard; pending next-beat stage feedback; decoded AudioBuffer cache and next-track prefetch; player controls re-sync on orientation; no CSS changes; 3.6.5/code107')
