#!/usr/bin/env python3
from pathlib import Path
import re, sys

root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None:
    raise SystemExit('V77_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8')
g=gp.read_text(encoding='utf-8')
if 'rimalab-final-training-player-landscape-v77' in h:
    raise SystemExit('V77_FAIL: patch já aplicado')
if 'rimalab-final-stage-hints-player-v76' not in h:
    raise SystemExit('V77_FAIL: base V76 ausente')

def replace_once(source, old, new, label):
    count=source.count(old)
    if count!=1:
        raise SystemExit(f'V77_FAIL: {label} esperado uma vez, encontrado {count}')
    return source.replace(old,new,1)

# 1) On entry, only treat a preview as active when the selected audio is
# actually playing. Resume a paused local/remote beat, or load it once.
old="const preview=play&&document.body.classList.contains('pv')&&ZS.k==='lib';"
new="const preview=play&&document.body.classList.contains('pv')&&ZS.k==='lib'&&zPL;"
h=replace_once(h,old,new,'detecção de preview pausado')
old="try{start();pk()}"
new="""try{
   start();
   if(ZS.k==='lib'&&ZS.key&&!zPL&&!ZS.loadingAudio){
    if(zA&&zA.pl){try{zSetPL(1)}catch(e){}}
    else if(zA&&typeof zA.play==='function'){
     try{const resumed=zA.play();if(resumed&&resumed.catch)resumed.catch(()=>{})}catch(e){}
    }else if(ZY.p&&typeof ZY.p.play==='function'){
     try{ZY.ps=0;ZY.p.play()}catch(e){}
    }else if(mode!=='atq'){
     zLoad(0);
    }
   }
   pk();
  }"""
h=replace_once(h,old,new,'início do treino com áudio selecionado')

# 2) Always reopen the Words module on app startup. Keep saving the current
# choice during the session, but do not restore a previous Desafios selection.
old="if(typeof s.mode==='string'&&MD3.some(x=>x[0]===s.mode))setMode(s.mode);"
h=replace_once(h,old,"setMode('pal');",'restauração do modo inicial')

# 3) Keep the existing Favorites component, but tighten only the live selector
# (#bq). Setup and the other selector instances retain their 6px spacing.
fav_id='rimalab-favorites-layout-runtime-v43'
a=h.find('<script id="'+fav_id+'">')
b=h.find('</script>',a)
if a<0 or b<0:
    raise SystemExit('V77_FAIL: runtime de Favoritos V43 ausente')
fav=h[a:b+9]
anchor="  bar.className='rima-v43-tools';\n"
fav=replace_once(fav,anchor,anchor+"  const categoryGap=root.id==='bq'?'2px':'6px';\n",'cálculo da margem do seletor ao vivo')
fav=replace_once(fav,"categoryRow.style.setProperty('margin-bottom','6px','important')","categoryRow.style.setProperty('margin-bottom',categoryGap,'important')",'margem da categoria')
fav=replace_once(fav,"bar.style.setProperty('margin-bottom','6px','important')","bar.style.setProperty('margin-bottom',categoryGap,'important')",'margem dos Favoritos')
h=h[:a]+fav+h[b+9:]

# 4) Remove the old V33 duplicated-title ticker at its source. Preserve its
# unrelated favorite-heart synchronization and paused-position behavior.
a=h.find('<script id="rimalab-player-polish-v33">')
b=h.find('</script>',a)
if a<0 or b<0:
    raise SystemExit('V77_FAIL: runtime V33 do player ausente')
v33=h[a:b+9]
m=re.search(r'function ticker\(\)\{.*?\n\}\nconst oldBar=',v33,re.S)
if not m:
    raise SystemExit('V77_FAIL: ticker duplicador V33 não encontrado')
v33=v33[:m.start()]+"function ticker(){}\nconst oldBar="+v33[m.end():]
v33=replace_once(v33,"oldBar.apply(this,arguments);ticker();syncHearts()","oldBar.apply(this,arguments);syncHearts()",'chamada do ticker V33')
v33=replace_once(v33,"function install(){syncHearts();ticker();","function install(){syncHearts();",'instalação do ticker V33')
h=h[:a]+v33+h[b+9:]

# 5) Replace the old side-by-side landscape CSS with one intentional layout:
# full-width stage above, full-width beat selector below, player reserved at bottom.
style75=r'''<style id="rimalab-horizontal-selector-player-splash-style-v75">
html.rima-splash-active,body.rima-splash-active{
 width:100%!important;height:100%!important;min-height:100%!important;
 overflow:hidden!important;overscroll-behavior:none!important;touch-action:none!important
}
#rima-splash:not(.done){position:fixed!important;inset:0!important;overflow:hidden!important;touch-action:none!important}
#pbar .pwi{display:flex!important;flex:1 1 auto!important;flex-direction:column!important;align-items:flex-start!important;justify-content:center!important;gap:2px!important;min-width:0!important;max-width:100%!important;overflow:hidden!important}
#pbar #pwn{display:block!important;position:relative!important;flex:0 0 auto!important;width:100%!important;min-width:0!important;max-width:100%!important;height:1.18em!important;margin:0!important;padding:0!important;overflow:hidden!important;white-space:nowrap!important;text-overflow:clip!important}
#pbar #pws{display:block!important;position:relative!important;flex:0 0 auto!important;width:100%!important;min-width:0!important;max-width:100%!important;height:1.1em!important;margin:0!important;padding:0!important;overflow:hidden!important;white-space:nowrap!important;text-overflow:ellipsis!important}
@media(orientation:portrait) and (max-width:760px){
 html body.pl:not(.pv) #lv:not([hidden]){overflow-x:hidden!important;overflow-y:auto!important;touch-action:pan-y!important}
 html body.pl:not(.pv) #lv:not([hidden])>.card:not(.stage){display:block!important;width:100%!important;height:auto!important;max-height:none!important;min-height:0!important;overflow:visible!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq{display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:column!important;width:100%!important;max-width:100%!important;min-width:0!important;height:auto!important;max-height:none!important;min-height:0!important;overflow:visible!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v50-category-row{display:flex!important;flex:0 0 auto!important;flex-flow:row nowrap!important;width:100%!important;min-height:38px!important;height:auto!important;overflow:visible!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.rima-v43-tools{display:flex!important;flex:0 0 42px!important;width:100%!important;height:42px!important;min-height:42px!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden]){display:block!important;position:relative!important;flex:0 0 auto!important;width:100%!important;min-width:0!important;height:auto!important;min-height:0!important;max-height:min(32vh,280px)!important;overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior:contain!important;-webkit-overflow-scrolling:touch!important;touch-action:pan-y!important}
 html body.pl:not(.pv) #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi{display:flex!important;flex-direction:row!important;width:100%!important;min-width:0!important;max-width:100%!important}
}
/* Landscape: one column. Stage takes the full upper lane; selector sits below it. */
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]){
  display:grid!important;position:fixed!important;
  inset:6px 10px calc(94px + env(safe-area-inset-bottom,0px)) 10px!important;
  width:auto!important;height:auto!important;min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;
  grid-template-columns:minmax(0,1fr)!important;
  grid-template-rows:34px minmax(140px,1.2fr) minmax(138px,.95fr) 38px!important;
  gap:6px 0!important;align-items:stretch!important;align-content:stretch!important;
  margin:0!important;padding:0!important;overflow:hidden!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>*{grid-column:1!important;min-width:0!important;max-width:100%!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.bk{
  grid-row:1!important;justify-self:start!important;align-self:stretch!important;
  width:auto!important;min-width:116px!important;height:34px!important;min-height:34px!important;
  max-height:34px!important;margin:0!important;padding:4px 13px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage{
  grid-row:2!important;position:relative!important;display:flex!important;flex-direction:column!important;
  width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;max-height:none!important;
  margin:0!important;padding:clamp(8px,1.3vh,13px) 12px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage #cb{
  flex:0 0 clamp(76px,14vh,112px)!important;height:clamp(76px,14vh,112px)!important;
  min-height:clamp(76px,14vh,112px)!important;max-height:clamp(76px,14vh,112px)!important;
  width:100%!important;max-width:100%!important;min-width:0!important;overflow:hidden!important;
  white-space:normal!important;box-sizing:border-box!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage){
  grid-row:3!important;display:flex!important;position:relative!important;flex-direction:column!important;
  align-items:stretch!important;width:100%!important;height:100%!important;min-width:0!important;
  min-height:0!important;max-width:100%!important;max-height:none!important;
  margin:0!important;padding:7px 10px!important;box-sizing:border-box!important;overflow:hidden!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage)>.row.nw{
  display:flex!important;flex:0 0 27px!important;align-items:center!important;min-height:27px!important;
  height:27px!important;margin:0 0 2px!important;padding:0!important;gap:5px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage)>p.mut{
  display:block!important;flex:0 0 13px!important;height:13px!important;min-height:13px!important;
  margin:0 0 2px!important;padding:0!important;font-size:10px!important;line-height:13px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq{
  display:flex!important;position:relative!important;flex:1 1 0%!important;flex-direction:column!important;
  grid-template-columns:none!important;grid-template-rows:none!important;gap:2px!important;
  width:100%!important;height:auto!important;max-width:100%!important;max-height:none!important;
  min-width:0!important;min-height:0!important;margin:0!important;padding:0!important;overflow:hidden!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>p.mut{display:none!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v50-category-row{
  display:flex!important;position:relative!important;flex:0 0 30px!important;flex-flow:row nowrap!important;
  align-items:center!important;width:100%!important;height:30px!important;min-height:30px!important;
  max-height:30px!important;margin:0!important;padding:0!important;gap:5px!important;overflow:hidden!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v50-category-row>.tag.chip{
  display:flex!important;flex:1 1 0!important;align-items:center!important;justify-content:center!important;
  width:auto!important;min-width:0!important;max-width:none!important;height:30px!important;min-height:30px!important;
  margin:0!important;padding:3px 3px!important;font-size:clamp(9px,1vw,12px)!important;line-height:1.1!important;white-space:nowrap!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-tools{
  display:flex!important;position:relative!important;flex:0 0 34px!important;align-items:center!important;
  width:100%!important;height:34px!important;min-height:34px!important;max-height:34px!important;
  margin:0!important;padding:0!important;overflow:visible!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-tools button{
  display:flex!important;align-items:center!important;justify-content:center!important;
  width:100%!important;height:34px!important;min-height:34px!important;max-height:34px!important;
  margin:0!important;padding:4px 8px!important;font-size:13px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden]),
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden]){
  display:block!important;position:relative!important;flex:1 1 0%!important;box-sizing:border-box!important;
  width:100%!important;max-width:100%!important;min-width:0!important;height:0!important;min-height:0!important;
  max-height:none!important;margin:0!important;padding:2px 4px!important;
  overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior-y:contain!important;
  -webkit-overflow-scrolling:touch!important;touch-action:pan-y!important;scrollbar-width:thin!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi{
  display:flex!important;position:relative!important;flex:0 0 auto!important;flex-direction:row!important;
  align-items:center!important;box-sizing:border-box!important;width:100%!important;max-width:100%!important;
  min-width:0!important;min-height:48px!important;height:auto!important;margin:0 0 4px!important;padding:3px 5px!important;gap:6px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi>.beat-info{
  display:flex!important;flex:1 1 0%!important;flex-direction:column!important;min-width:0!important;max-width:100%!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi .mc{
  display:block!important;width:100%!important;min-width:0!important;max-width:100%!important;
  min-height:36px!important;height:auto!important;padding:6px 8px!important;white-space:normal!important;overflow-wrap:anywhere!important;text-align:left!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi .beat-meta{min-width:0!important;overflow:hidden!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden])>.bi .dlb{flex:0 0 34px!important;width:34px!important;min-width:34px!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.btn.w{
  grid-row:4!important;width:100%!important;height:38px!important;min-height:38px!important;max-height:38px!important;
  margin:0!important;padding:4px 10px!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) nav{display:none!important;visibility:hidden!important;pointer-events:none!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]){overscroll-behavior:none!important}
}
@media(orientation:landscape) and (min-width:560px) and (max-height:440px){
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]){
  inset:4px 7px calc(80px + env(safe-area-inset-bottom,0px)) 7px!important;
  grid-template-rows:30px minmax(112px,1fr) minmax(118px,.98fr) 34px!important;gap:4px 0!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.bk{height:30px!important;min-height:30px!important;max-height:30px!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.btn.w{height:34px!important;min-height:34px!important;max-height:34px!important}
}
</style>
'''
style_pattern=r'<style id="rimalab-horizontal-selector-player-splash-style-v75">.*?</style>'
h,n=re.subn(style_pattern,lambda _:style75,h,count=1,flags=re.S)
if n!=1:
    raise SystemExit('V77_FAIL: CSS horizontal V75 não encontrado unicamente')

# 6) Use the existing V76 style slot, retaining all V76 hint/challenge work while
# replacing only its player title rules with one single-copy marquee.
style76=r'''<style id="rimalab-final-stage-hints-player-style-v76">
#bp>.rima-v50-category-row,#bq>.rima-v50-category-row,#bbq>.rima-v50-category-row{margin-bottom:2px!important}
#bp>.rima-v43-tools,#bq>.rima-v43-tools,#bbq>.rima-v43-tools{margin-top:0!important;margin-bottom:2px!important}
#bp>.rima-v43-tools button,#bq>.rima-v43-tools button,#bbq>.rima-v43-tools button{min-height:42px!important}
#lv:not([hidden]) #stg.stage #rm{
 display:flex!important;position:relative!important;flex:0 0 auto!important;align-items:center!important;
 justify-content:center!important;flex-wrap:wrap!important;width:100%!important;min-width:0!important;
 min-height:0!important;gap:6px!important;margin:4px auto 3px!important;padding:0 4px!important;
 box-sizing:border-box!important;overflow:visible!important
}
#lv:not([hidden]) #stg.stage #rm:empty{display:none!important;margin:0!important;padding:0!important}
#lv:not([hidden]) #stg.stage #rm span{
 display:inline-flex!important;align-items:center!important;justify-content:center!important;max-width:48%!important;
 min-width:0!important;padding:5px 11px!important;font-size:clamp(11px,1.55vw,16px)!important;
 line-height:1.15!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important
}
#lv:not([hidden]) #stg.stage #sg{margin-top:3px!important}
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb{
 display:flex!important;align-items:center!important;justify-content:center!important;box-sizing:border-box!important;
 width:100%!important;max-width:100%!important;min-width:0!important;min-height:clamp(88px,17vh,132px)!important;
 height:clamp(88px,17vh,132px)!important;max-height:clamp(88px,17vh,132px)!important;
 flex:0 0 clamp(88px,17vh,132px)!important;padding:4px 8px!important;overflow:hidden!important;
 white-space:normal!important;line-height:1.08!important;text-align:center!important;contain:layout paint!important
}
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb .rima-challenge-copy{
 display:-webkit-box!important;-webkit-box-orient:vertical!important;-webkit-line-clamp:2!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 max-height:2.22em!important;overflow:hidden!important;white-space:normal!important;overflow-wrap:anywhere!important;
 word-break:normal!important;text-align:center!important;line-height:1.08!important;text-wrap:balance!important
}
/* The player has one title track. It moves in both orientations without cloning the title. */
#pbar .pwi{
 display:flex!important;flex:1 1 auto!important;flex-direction:column!important;align-items:flex-start!important;
 justify-content:center!important;gap:2px!important;min-width:0!important;max-width:100%!important;
 overflow:hidden!important;padding:0 2px!important
}
#pbar #pwn{
 display:block!important;position:relative!important;flex:0 0 auto!important;width:100%!important;
 min-width:0!important;max-width:100%!important;height:1.18em!important;margin:0!important;padding:0!important;
 overflow:hidden!important;white-space:nowrap!important;text-overflow:clip!important;text-align:left!important;line-height:1.15!important
}
#pbar #pws{
 display:block!important;position:relative!important;flex:0 0 auto!important;width:100%!important;
 min-width:0!important;max-width:100%!important;height:1.1em!important;margin:0!important;padding:0!important;
 overflow:hidden!important;white-space:nowrap!important;text-overflow:ellipsis!important;text-align:left!important;
 font-size:10px!important;line-height:1.1!important
}
#pbar #pwn .rima-v77-title-track{
 display:block!important;position:absolute!important;left:0!important;top:0!important;height:100%!important;
 width:max-content!important;max-width:none!important;white-space:nowrap!important;will-change:transform!important;
 animation:rima-v77-title-scroll linear infinite!important
}
#pbar #pwn .rima-v77-title-track>span{display:block!important;width:max-content!important;max-width:none!important;white-space:nowrap!important}
@keyframes rima-v77-title-scroll{
 from{transform:translateX(var(--rima-v77-from))}
 to{transform:translateX(var(--rima-v77-to))}
}
@media(orientation:landscape){#pbar .pwrow{gap:8px!important}#pbar .pwi{flex:1 1 auto!important;min-width:0!important}#pbar #pwn{font-size:clamp(12px,1.05vw,16px)!important}#pbar #pws{font-size:10px!important}}
@media(orientation:portrait){#pbar .pwi{flex:1 1 0!important;min-width:0!important}#pbar #pwn{font-size:clamp(11px,3vw,14px)!important}#pbar #pws{font-size:10px!important}}
</style>
'''
style_pattern=r'<style id="rimalab-final-stage-hints-player-style-v76">.*?</style>'
h,n=re.subn(style_pattern,lambda _:style76,h,count=1,flags=re.S)
if n!=1:
    raise SystemExit('V77_FAIL: CSS V76 de dicas/player não encontrado unicamente')

# 7) Replace V76 player renderer. The single text span travels across the whole
# viewport; it never creates a second title or disables movement in landscape.
runtime77=r'''<script id="rimalab-final-stage-hints-player-v76">
(function(){
 'use strict';
 const bar=document.getElementById('pbar'),titleEl=document.getElementById('pwn');
 if(!bar||!titleEl)return;
 let pending=false;
 const selectedTitle=()=>{
  try{
   const s=window.ZS;
   if(s&&s.k==='lib'&&s.key&&window.ZLIB&&typeof window.zKey==='function'){
    const key=String(s.key);
    for(const category of Object.keys(window.ZLIB)){
     const rows=window.ZLIB[category]&&window.ZLIB[category][1];
     if(!Array.isArray(rows))continue;
     const item=rows.find(row=>String(window.zKey(row))===key);
     if(item&&item[1])return typeof window.rimaV59CleanTitle==='function'?window.rimaV59CleanTitle(item[1]):String(item[1]).replace(/[\s\u00a0]+/g,' ').trim();
    }
   }
   if(s&&s.name&&s.name!=='Beat')return String(s.name).replace(/[\s\u00a0]+/g,' ').trim();
  }catch(_){}
  return String(titleEl.textContent||'Beat').replace(/[\s\u00a0]+/g,' ').trim()||'Beat';
 };
 function render(){
  pending=false;
  const name=selectedTitle();
  if(titleEl.dataset.rimaV77Title===name&&titleEl.querySelector('.rima-v77-title-track'))return;
  titleEl.dataset.rimaV77Title=name;
  titleEl.setAttribute('aria-label',name);
  titleEl.textContent='';
  if(!name||name==='Beat'){titleEl.textContent='Beat';return}
  const track=document.createElement('span'),line=document.createElement('span');
  track.className='rima-v77-title-track';line.textContent=name;track.appendChild(line);titleEl.appendChild(track);
  requestAnimationFrame(()=>{
   if(!track.isConnected||titleEl.dataset.rimaV77Title!==name)return;
   const textWidth=Math.max(line.scrollWidth,line.getBoundingClientRect().width);
   const viewport=Math.max(1,titleEl.clientWidth);
   const travel=viewport+textWidth+16;
   track.style.setProperty('--rima-v77-from',(viewport+8)+'px');
   track.style.setProperty('--rima-v77-to',(-textWidth-8)+'px');
   track.style.animationDuration=Math.max(10,Math.min(34,travel/29))+'s';
  });
 }
 function schedule(){if(pending)return;pending=true;requestAnimationFrame(()=>requestAnimationFrame(render))}
 const oldBar=window.zBarUI;
 if(typeof oldBar==='function'&&!oldBar.__rimaV77Title){
  const wrapped=function(){const out=oldBar.apply(this,arguments);schedule();return out};
  wrapped.__rimaV77Title=true;window.zBarUI=wrapped;
 }
 const oldLP=window.zLP;
 if(typeof oldLP==='function'&&!oldLP.__rimaV77Title){
  const wrapped=function(){const out=oldLP.apply(this,arguments);schedule();requestAnimationFrame(schedule);return out};
  wrapped.__rimaV77Title=true;window.zLP=wrapped;
 }
 window.addEventListener('resize',schedule,{passive:true});
 window.addEventListener('orientationchange',schedule,{passive:true});
 if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule,{passive:true});
 if(typeof ResizeObserver==='function'){const ro=new ResizeObserver(schedule);ro.observe(titleEl)}
 if(document.fonts&&document.fonts.ready)document.fonts.ready.then(schedule).catch(()=>{});
 window.rimaPlayerTitleRefreshV77=schedule;
 window.rimaPlayerTitleRefreshV76=schedule;
 window.rimaPlayerTitleRefreshV72=schedule;
 schedule();
})();
</script>'''
runtime_pattern=r'<script id="rimalab-final-stage-hints-player-v76">.*?</script>'
h,n=re.subn(runtime_pattern,lambda _:runtime77,h,count=1,flags=re.S)
if n!=1:
    raise SystemExit('V77_FAIL: runtime V76 do player não encontrado unicamente')

# 8) Player marquee updates must not be overwritten by the earlier V33 ticker.
# Keep V33 heart synchronization and playback controls untouched.
if 'function ticker(){}' not in v33:
    raise SystemExit('V77_FAIL: ticker V33 não foi desativado')

# Version bump.
m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='96':
    raise SystemExit('V77_FAIL: versionCode base não é 96')
g=g[:m.start(1)]+'97'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.4':
    raise SystemExit('V77_FAIL: versionName base não é 3.5.4')
g=g[:m.start(1)]+'3.5.5'+g[m.end(1):]

hp.write_text(h,encoding='utf-8')
gp.write_text(g,encoding='utf-8')
print('V77_OK: resume paused selected beat on training entry; do not misclassify paused preview; restore Palavras on app launch; live selector gap 2px; full-width landscape stage above scrollable selector; remove legacy duplicate ticker; single-copy right-to-left marquee in both orientations; preserve V76 hints/challenges; 3.5.5/code97')
