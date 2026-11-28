#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V80_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-stage-copy-curvature-v80' in h: raise SystemExit('V80_FAIL: patch já aplicado')
if 'rimalab-regression-integration-v79' not in h: raise SystemExit('V80_FAIL: base V79 ausente')

runtime=r'''<script id="rimalab-stage-copy-curvature-v80">
(function(){
 'use strict';
 const cb=document.getElementById('cb');
 if(!cb)return;
 function groupCurveChars(wrapper){
  const nodes=[...wrapper.childNodes];
  if(!nodes.some(n=>n.nodeType===1&&n.classList.contains('rima-curve-char')))return;
  wrapper.textContent='';
  let token=null,space=false;
  function flush(){
   if(token&&token.childNodes.length)wrapper.appendChild(token);
   token=null;
  }
  for(const node of nodes){
   const value=String(node.textContent||'');
   const isSpace=(node.nodeType===3&&/^\s+$/u.test(value))||
    (node.nodeType===1&&node.classList.contains('rima-curve-char')&&/^\s+$/u.test(value));
   if(isSpace){flush();space=true;continue}
   if(space&&wrapper.lastChild)wrapper.appendChild(document.createTextNode(' '));
   space=false;
   if(node.nodeType===1&&node.classList.contains('rima-v79-word-token')){
    flush();wrapper.appendChild(node);continue;
   }
   if(!token){token=document.createElement('span');token.className='rima-v79-word-token'}
   token.appendChild(node);
  }
  flush();
 }
 function apply(){
  const content=(cb.textContent||'').trim();
  const challenge=typeof mode!=='undefined'&&mode==='des';
  const wrap=challenge||content.length>=17||cb.scrollWidth>cb.clientWidth+8||
   (content.length>=15&&/\s/.test(content));
  cb.classList.toggle('rima-v79-word-wrap',wrap);
  cb.classList.toggle('rima-v79-very-long',content.length>=34);
  if(!wrap)return;
  let wrapper=cb.querySelector(':scope > .rima-v79-stage-copy');
  if(!wrapper){
   const challengeCopy=cb.querySelector(':scope > .rima-challenge-copy');
   if(challengeCopy){
    wrapper=challengeCopy;wrapper.classList.add('rima-v79-stage-copy');
   }else{
    wrapper=document.createElement('span');wrapper.className='rima-v79-stage-copy';
    while(cb.firstChild)wrapper.appendChild(cb.firstChild);
    cb.appendChild(wrapper);
   }
  }
  groupCurveChars(wrapper);
  const stageFont=content.length>=52?15:content.length>=38?17:content.length>=26?20:26;
  cb.style.setProperty('font-size',stageFont+'px','important');
  cb.style.setProperty('line-height','1.08','important');
  /* Match V25's curve cache to the normalized wrapped text so it won't replace the wrapper on the next observer pass. */
  cb.dataset.rimaCurveText=(cb.textContent||'').trim();
 }
 let pending=false;
 function schedule(){
  if(pending)return;pending=true;
  setTimeout(()=>{pending=false;try{apply()}catch(e){window.__rimaStageWrapErrorV80=String(e&&e.message||e)}},0);
 }
 const observer=new MutationObserver(schedule);
 observer.observe(cb,{childList:true,subtree:true,characterData:true});
 const fontObserver=new MutationObserver(()=>{
  if(!cb.classList.contains('rima-v79-word-wrap'))return;
  const len=(cb.textContent||'').trim().length;
  const desired=(len>=52?15:len>=38?17:len>=26?20:26)+'px';
  if(cb.style.getPropertyValue('font-size')!==desired)cb.style.setProperty('font-size',desired,'important');
 });
 fontObserver.observe(cb,{attributes:true,attributeFilter:['style']});
 const oldWord=window.wWord;
 if(typeof oldWord==='function'&&!oldWord.__rimaV80Stage){
  const wrapped=function(){const out=oldWord.apply(this,arguments);schedule();return out};
  wrapped.__rimaV80Stage=true;window.wWord=wrapped;
 }
 const oldAtq=window.atqBar;
 if(typeof oldAtq==='function'&&!oldAtq.__rimaV80Stage){
  const wrapped=function(){const out=oldAtq.apply(this,arguments);schedule();return out};
  wrapped.__rimaV80Stage=true;window.atqBar=wrapped;
 }
 window.rimaStageCopyRefreshV80=schedule;
 apply();
})();
</script>'''
css=r'''<style id="rimalab-stage-copy-curvature-style-v80">
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-challenge-copy{
 display:block!important;box-sizing:border-box!important;width:100%!important;
 max-width:100%!important;min-width:0!important;max-height:2.22em!important;
 overflow:hidden!important;white-space:normal!important;overflow-wrap:anywhere!important;
 word-break:normal!important;text-align:center!important;line-height:1.08!important;
 text-wrap:balance!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-v79-word-token{
 display:inline!important;white-space:normal!important;overflow-wrap:anywhere!important;
 word-break:normal!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-curve-char{
 display:inline-block!important;white-space:normal!important;vertical-align:baseline!important
}
</style>'''
h=h.replace('</body>',css+'\n'+runtime+'\n</body>',1)
m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='99': raise SystemExit('V80_FAIL: versionCode base não é 99')
g=g[:m.start(1)]+'100'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.7': raise SystemExit('V80_FAIL: versionName base não é 3.5.7')
g=g[:m.start(1)]+'3.5.8'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V80_OK: wrap curve-animated characters into balanced word tokens; preserve per-character animation; stage/atq text responsive two-line layout; 3.5.8/code100')
