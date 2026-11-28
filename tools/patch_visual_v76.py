#!/usr/bin/env python3
from pathlib import Path
import re, sys

root = Path(sys.argv[1]).resolve()
hp = root / 'app/src/main/assets/rima-lab.html'
gp = next((p for p in (root/'app/build.gradle', root/'app/build.gradle.kts') if p.exists()), None)
if not hp.is_file() or gp is None:
    raise SystemExit('V76_FAIL: HTML/Gradle ausente')
h = hp.read_text(encoding='utf-8')
g = gp.read_text(encoding='utf-8')
if 'rimalab-final-stage-hints-player-v76' in h:
    raise SystemExit('V76_FAIL: patch já aplicado')
if 'rimalab-horizontal-selector-player-splash-v75' not in h:
    raise SystemExit('V76_FAIL: base V75 ausente')

# 1) Reduce the category-to-Favorites gap at its source. This is shared by
# setup and live selectors, so no conflicting per-screen spacer is introduced.
old = "categoryRow.style.setProperty('margin-bottom','12px','important')"
new = "categoryRow.style.setProperty('margin-bottom','6px','important')"
if h.count(old) != 1:
    raise SystemExit('V76_FAIL: margem da linha de categorias não encontrada unicamente')
h = h.replace(old, new, 1)
old = "bar.style.setProperty('margin-bottom','10px','important')"
new = "bar.style.setProperty('margin-bottom','6px','important')"
if h.count(old) != 1:
    raise SystemExit('V76_FAIL: margem de Favoritos não encontrada unicamente')
h = h.replace(old, new, 1)

# 2) Make suggestions data-driven by the current exercise, rather than trying
# to rhyme the entire text of a challenge or the literal ending "-OSTE".
a = h.find('function mk(m){')
b = h.find('\nconst stamp=', a)
if a < 0 or b < 0:
    raise SystemExit('V76_FAIL: função mk não encontrada')
new_mk = r'''const TROCA_RIMAS_V76={
 conta:['afronta','desmonta','pronta','ponta'],
 manga:['franga','zanga','canga','tanga'],
 banco:['tranco','barranco','flanco','arranco'],
 pena:['pequena','serena','antena','morena'],
 vela:['janela','tabela','passarela','aquarela'],
 rede:['parede','sede','mede','cede'],
 salto:['asfalto','sobressalto','alto','assalto'],
 linha:['vizinha','sozinha','farinha','rainha'],
 cobra:['obra','sobra','manobra','descobre'],
 cola:['escola','bola','mola','sacola'],
 nó:['pó','só','avó','cipó'],
 jogo:['fogo','logo','rogo','desafogo'],
 papel:['cordel','anel','hotel','fiel'],
 cara:['prepara','dispara','repara','declara'],
 bomba:['sombra','assombra','desemboca','tromba'],
 letra:['caneta','meta','completa','reta'],
 ponte:['horizonte','monte','fonte','afronte'],
 papelada:['estrada','jornada','virada','madrugada']
};
const CHALLENGE_RIMAS_V76={
 letra:['caderno','inferno','governo','eterno'],
 'sem eu':['meu','céu','chapéu','troféu'],
 segredo:['medo','enredo','cedo','degredo'],
 dobro:['tempero','acelero','espero','exagero'],
 'câmera lenta':['aguenta','enfrenta','experimenta','aumenta'],
 'mesma rima':['coração','paixão','razão','canção'],
 objeto:['mão','chão','visão','direção'],
 detetive:['pista','conquista','entrevista','lista'],
 vilão:['maldade','verdade','crueldade','liberdade'],
 notícia:['manchete','bilhete','foguete','confete'],
 pergunta:['resposta','aposta','proposta','encosta'],
 cores:['cor','amor','calor','valor'],
 números:['seis','talvez','vocês','freguês'],
 cidade:['cidade','verdade','saudade','liberdade'],
 emoção:['coração','paixão','razão','sensação'],
 elogio:['beleza','grandeza','firmeza','destreza'],
 contrário:['cenário','necessário','diário','imaginário'],
 pausa:['caminho','sozinho','vizinho','destino'],
 viagem:['caminho','destino','vizinho','itinerário'],
 ditado:['verdade','cidade','saudade','liberdade'],
 'aqui e agora':['agora','demora','hora','melhora'],
 'letra proibida':['ideia','poesia','energia','sintonia'],
 contagem:['seis','talvez','vocês','freguês'],
 sinônimos:['expressão','definição','tradução','intenção'],
 narrador:['gol','farol','futebol','placar'],
 sussurro:['segredo','medo','enredo','cedo'],
 'desenho animado':['animação','diversão','imaginação','televisão'],
 'pergunta e resposta':['pergunta','resposta','afronta','aponta'],
 comparação:['comparação','precisão','dimensão','direção'],
 'áudio de zap':['mensagem','viagem','coragem','linguagem'],
 propaganda:['venda','renda','encomenda','lenda'],
 horóscopo:['destino','signo','divino','caminho'],
 reclamação:['protocolo','consolo','rolo','controle'],
 biografia:['história','memória','vitória','trajetória'],
 receita:['panela','canela','tigela','tabela'],
 'previsão do tempo':['vento','momento','talento','pensamento'],
 'versos curtos':['ação','pressão','visão','precisão'],
 'versos longos':['caminhada','jornada','madrugada','estrada'],
 acelerando:['velocidade','intensidade','verdade','realidade'],
 'rima interna':['rima','clima','estima','cima'],
 metáfora:['poesia','fantasia','ousadia','sincronia'],
 'sem parar':['respiração','conexão','sequência','pressão'],
 'mudando a voz':['voz','feroz','veloz','após'],
 'rival imaginário':['adversário','cenário','imaginário','necessário'],
 agradecimento:['gratidão','coração','união','evolução'],
 slogan:['promoção','solução','inovação','missão'],
 conselho:['espelho','conselho','vermelho','joelho'],
 'final inesperado':['surpresa','defesa','certeza','beleza'],
 'três sílabas':['caminhada','virada','jogada','chegada'],
 'sem o não':['razão','decisão','missão','solução'],
 'cena de filme':['explosão','ação','emoção','visão'],
 'elogio venenoso':['beleza','firmeza','destreza','esperteza'],
 'dois sentidos':['sentido','ouvido','vivido','querido'],
 'contra o beat':['contratempo','movimento','momento','talento'],
 'só substantivos':['coração','portão','avião','violão'],
 eco:['eco','beco','boneco','caneco'],
 'cinco palavras':['frase','base','fase','quase'],
 'verso longo':['caminhada','jornada','estrada','madrugada'],
 alfabeto:['letra','caneta','meta','reta'],
 'rival famoso':['cenário','adversário','necessário','imaginário'],
 futuro:['futuro','seguro','apuro','escuro'],
 inventário:['armário','salário','cenário','necessário'],
 'mesmo som':['som','tom','dom','batom'],
 'lado b':['rua','lua','sua','continua'],
 'resposta rápida':['imediato','resultado','afiado','marcado'],
 silêncio:['presença','sentença','diferença','consciência'],
 'pé no chão':['chão','mão','direção','visão'],
 exagero:['exagero','inteiro','verdadeiro','dinheiro'],
 troca:['troca','provoca','desloca','coloca'],
 'tempo certo':['compasso','espaço','passo','abraço'],
 'mini-história':['memória','história','vitória','trajetória'],
 'esquema aabb':['coração','paixão','verdade','saudade'],
 'esquema abab':['razão','canção','cidade','verdade'],
 'multissilábica':['extraordinário','imaginário','necessário','adversário'],
 'pergunta retórica':['resposta','proposta','aposta','encosta'],
 'anti-herói':['herói','rei','lei','sobrevivi']
};
const rimaKeyV76=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim().replace(/\s+/g,' ');
const TROCA_RIMAS_NORM_V76=Object.fromEntries(Object.entries(TROCA_RIMAS_V76).map(([k,v])=>[rimaKeyV76(k),v]));
const CHALLENGE_RIMAS_NORM_V76=Object.fromEntries(Object.entries(CHALLENGE_RIMAS_V76).map(([k,v])=>[rimaKeyV76(k),v]));
const rimaListV76=s=>String(s||'').split(',').map(x=>x.trim()).filter(Boolean);
function challengeHintsV76(label,big){
 const k=rimaKeyV76(label),direct=CHALLENGE_RIMAS_NORM_V76[k];
 if(direct)return direct.slice(0,5);
 if(k==='tema e estilo'){const target=String(big||'').trim(),family=target&&rimasDe(target);if(family){const words=rimaListV76(family);if(words.length>=2)return words.slice(0,5)}}
 const text=String(big||'').trim(),word=text.split(/\s+/).filter(x=>/[A-Za-zÀ-ÿ]{4,}/.test(x)).pop();
 const byWord=word&&rimasDe(word);
 if(byWord){const list=rimaListV76(byWord);if(list.length>=2)return list.slice(0,5)}
 const category=cat(text.split(/\s+/)[0]||'');
 const byCategory={
  Dinheiro:['dinheiro','roteiro','parceiro','desespero'],
  Cidade:['cidade','verdade','saudade','liberdade'],
  Guerra:['combate','debate','empate','destaque'],
  Briga:['confronto','pronto','ponto','afronta'],
  Música:['batida','vida','saída','avenida'],
  Viagem:['caminho','destino','vizinho','sozinho'],
  Festa:['festa','manifesta','orquestra','resposta'],
  Escola:['lição','pressão','conclusão','atenção'],
  Trabalho:['trabalho','atalho','baralho','detalhe'],
  Mente:['ideia','poesia','energia','sintonia']
 };
 return (byCategory[category]||['ideia','criação','intenção','expressão']).slice(0,5);
}
function rhymeHintsV76(word){
 const key=rimaKeyV76(word),exact=TROCA_RIMAS_NORM_V76[key];
 if(exact)return exact.slice(0,5);
 const family=rimasDe(word);
 if(family){const list=rimaListV76(family);if(list.length>=2)return list.slice(0,5)}
 return ['razão','canção','visão','criação'];
}
function mk(m){
 if(m=='pal'){
  let w=nW(),r=rimasDe(w),tries=0;
  while(!r&&tries++<24){w=nW();r=rimasDe(w)}
  if(!r){w='coração';r='razão, paixão, canção, ilusão'}
  return{k:'Palavra de '+cat(w).toLowerCase(),big:w,sub:'',hintWords:rimaHintsV76(w)};
 }
 if(m=='lig'){
  let a=nW(),b=nW(),n=0;while(cat(a)==cat(b)&&n++<9)b=nW();
  const words=[...rimaHintsV76(a),...rimaHintsV76(b)];
  return{k:'Ligue as duas palavras',big:a+' + '+b,sub:'',hintWords:[...new Set(words)].slice(0,5)};
 }
 if(m=='troc'){
  const[w,x,y]=nTR();
  return{k:'Palavra com dois sentidos',big:w,sub:x+' ou '+y+'. Use os dois sentidos no mesmo verso.',hintWords:rhymeHintsV76(w)};
 }
 if(m=='des'){
  if(Math.random()<.35){
   const t=nT();
   return{k:'Tema e estilo',big:t,sub:'Fale disso '+nE()+'.',hintWords:challengeHintsV76('Tema e estilo',t)};
  }
  const[t,x]=nD(),L=pick(LT.split('')),big=String(x.replace('{L}',L)).replace(/[.!?…]+$/u,'').trim();
  return{k:'Desafio: '+t,big,sub:'Vale até o card trocar.',hintWords:challengeHintsV76(t,big)};
 }
 const[f,l]=nRG();
 return{k:'Faça rimas com este som',big:f,sub:'',hintWords:shuf(l).slice(0,5)};
}'''
h = h[:a] + new_mk + h[b:]

# 3) Keep the current exercise's actual hint list in sync with every word card.
a = h.find('function wWord(){')
b = h.find('\nfunction wLoop()', a)
if a < 0 or b < 0:
    raise SystemExit('V76_FAIL: função wWord não encontrada')
new_word = r'''function wWord(){
 const c=mk(mode),L=String(c.big||'').length,w=$('#cb'),stage=$('#stg');
 stage.className='card stage'+(mode==='des'?' rima-challenge-mode':'');
 $('#ck').textContent=c.k;
 window.__rimaExerciseHintsV76=Array.isArray(c.hintWords)?c.hintWords.slice(0,5):rhymeHintsV76(c.big);
 if(mode==='des'){
  const safe=esc(c.big);
  w.innerHTML='<span class="rima-challenge-copy">'+safe+'</span>';
  w.style.fontSize=L>78?'21px':L>60?'23px':L>44?'27px':L>32?'32px':L>24?'38px':'44px';
 }else{
  w.textContent=c.big;
  w.style.fontSize=L>40?'26px':L>18?'34px':'56px';
 }
 $('#cs').textContent=(B&&B.mode==='pal')?'':(c.sub||'');
 WD.nw++;WD.cs=-1;
 if(WD.nw==1)$('#sg').innerHTML='<div style="flex:1;height:10px;border-radius:5px;background:rgba(255,255,255,.15);overflow:hidden"><div id="wb" style="height:100%;width:0;background:var(--ac)"></div></div>';
}'''
h = h[:a] + new_word + h[b:]

# 4) The shared hint toggle renders the current exercise suggestions.
old = "function show(){rm.textContent='';if(!on)return;const t=($('#cb').textContent||'').trim();if(!t||/[\s+]/.test(t)||t.includes('...'))return;const family=rimasDe(t);if(!family)return;const l=[...new Set(family.split(',').map(x=>x.trim()).filter(Boolean))];if(l.length<2)return;l.slice(0,4).forEach(w=>{const e=document.createElement('span');e.textContent=w;rm.appendChild(e)})}"
new_show = r'''function show(){
 rm.textContent='';
 if(!on)return;
 const list=Array.isArray(window.__rimaExerciseHintsV76)?window.__rimaExerciseHintsV76:[];
 [...new Set(list.map(x=>String(x||'').trim()).filter(Boolean))].slice(0,5).forEach(word=>{
  const e=document.createElement('span');e.textContent=word;rm.appendChild(e);
 });
}'''
if h.count(old) != 1:
    raise SystemExit('V76_FAIL: renderizador antigo da dica não encontrado unicamente')
h = h.replace(old, new_show, 1)

# 5) Retire the V72 title animator which always duplicates the title, then use
# one layout-aware title renderer: marquee only in portrait when actually needed.
pattern = r'<script id="rimalab-player-title-rebuild-v72">.*?</script>'
matches = re.findall(pattern, h, flags=re.S)
if len(matches) != 1:
    raise SystemExit('V76_FAIL: script duplicador do player V72 não encontrado unicamente')
replacement = '<script id="rimalab-player-title-rebuild-v72">window.rimaPlayerTitleRefreshV72=function(){if(window.rimaPlayerTitleRefreshV76)window.rimaPlayerTitleRefreshV76()};</script>'
h = re.sub(pattern, lambda m: replacement, h, count=1, flags=re.S)

css = r'''<style id="rimalab-final-stage-hints-player-style-v76">
/* A smaller, deliberate gap between the category chips and the Favorites action. */
#bp>.rima-v50-category-row,#bq>.rima-v50-category-row,#bbq>.rima-v50-category-row{
 margin-bottom:6px!important
}
#bp>.rima-v43-tools,#bq>.rima-v43-tools,#bbq>.rima-v43-tools{
 margin-top:0!important;margin-bottom:6px!important
}
#bp>.rima-v43-tools button,#bq>.rima-v43-tools button,#bbq>.rima-v43-tools button{
 min-height:42px!important
}

/* The hint chips stay between the exercise text and its progress indicator. */
#lv:not([hidden]) #stg.stage #rm{
 display:flex!important;position:relative!important;flex:0 0 auto!important;
 align-items:center!important;justify-content:center!important;flex-wrap:wrap!important;
 width:100%!important;min-width:0!important;min-height:0!important;
 gap:6px!important;margin:4px auto 3px!important;padding:0 4px!important;
 box-sizing:border-box!important;overflow:visible!important
}
#lv:not([hidden]) #stg.stage #rm:empty{display:none!important;margin:0!important;padding:0!important}
#lv:not([hidden]) #stg.stage #rm span{
 display:inline-flex!important;align-items:center!important;justify-content:center!important;
 max-width:48%!important;min-width:0!important;padding:5px 11px!important;
 font-size:clamp(11px,1.55vw,16px)!important;line-height:1.15!important;
 white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important
}
#lv:not([hidden]) #stg.stage #sg{margin-top:3px!important}

/* Long challenge cards can wrap, but never escape the stage frame. */
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb{
 display:flex!important;align-items:center!important;justify-content:center!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 min-height:clamp(88px,17vh,132px)!important;height:clamp(88px,17vh,132px)!important;
 max-height:clamp(88px,17vh,132px)!important;flex:0 0 clamp(88px,17vh,132px)!important;
 padding:4px 8px!important;overflow:hidden!important;white-space:normal!important;
 line-height:1.08!important;text-align:center!important;contain:layout paint!important
}
#lv:not([hidden]) #stg.stage.rima-challenge-mode #cb .rima-challenge-copy{
 display:-webkit-box!important;-webkit-box-orient:vertical!important;-webkit-line-clamp:2!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 max-height:2.22em!important;overflow:hidden!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:normal!important;text-align:center!important;
 line-height:1.08!important;text-wrap:balance!important
}

/* Player information is always stacked: title on top, beat category below. */
#pbar .pwi{
 display:flex!important;flex:1 1 auto!important;flex-direction:column!important;
 align-items:flex-start!important;justify-content:center!important;gap:2px!important;
 min-width:0!important;max-width:100%!important;overflow:hidden!important;padding:0 2px!important
}
#pbar #pwn{
 display:block!important;position:relative!important;flex:0 0 auto!important;
 width:100%!important;min-width:0!important;max-width:100%!important;height:1.18em!important;
 margin:0!important;padding:0!important;overflow:hidden!important;white-space:nowrap!important;
 text-overflow:clip!important;text-align:left!important;line-height:1.15!important
}
#pbar #pws{
 display:block!important;position:relative!important;flex:0 0 auto!important;
 width:100%!important;min-width:0!important;max-width:100%!important;height:1.1em!important;
 margin:0!important;padding:0!important;overflow:hidden!important;white-space:nowrap!important;
 text-overflow:ellipsis!important;text-align:left!important;font-size:10px!important;line-height:1.1!important
}
#pbar #pwn .rima-v76-title-track{
 display:inline-flex!important;flex-wrap:nowrap!important;align-items:center!important;
 width:max-content!important;max-width:none!important;white-space:nowrap!important;
 will-change:transform!important;animation:rima-v76-title-scroll linear infinite!important
}
#pbar #pwn .rima-v76-title-track>span{
 display:inline-block!important;flex:0 0 auto!important;width:max-content!important;
 max-width:none!important;white-space:nowrap!important
}
#pbar #pwn .rima-v76-title-gap{display:block!important;flex:0 0 48px!important;width:48px!important;height:1px!important}
@keyframes rima-v76-title-scroll{
 from{transform:translateX(0)}
 to{transform:translateX(var(--rima-v76-distance))}
}
@media(orientation:landscape){
 #pbar .pwrow{gap:8px!important}
 #pbar .pwi{flex:1 1 auto!important;min-width:0!important}
 #pbar #pwn{font-size:clamp(12px,1.05vw,16px)!important;overflow:hidden!important;text-overflow:clip!important}
 #pbar #pws{font-size:10px!important}
 #pbar #pwn .rima-v76-title-track{animation:none!important;transform:none!important}
}
@media(orientation:portrait){
 #pbar .pwi{flex:1 1 0!important;min-width:0!important}
 #pbar #pwn{font-size:clamp(11px,3vw,14px)!important}
 #pbar #pws{font-size:10px!important}
}
</style>
'''
runtime = r'''<script id="rimalab-final-stage-hints-player-v76">
(function(){
 'use strict';
 const bar=document.getElementById('pbar'),titleEl=document.getElementById('pwn'),subtitleEl=document.getElementById('pws');
 if(!bar||!titleEl||!subtitleEl)return;
 const landscape=()=>window.matchMedia?window.matchMedia('(orientation:landscape)').matches:window.innerWidth>window.innerHeight;
 let pending=false;
 const plainText=()=>{
  const state=window.ZS;
  const name=state&&state.name?String(state.name).trim():'';
  if(name&&name!=='Beat')return name;
  const visible=String(titleEl.textContent||'').trim();
  return visible.replace(/\s+/g,' ')||'Beat';
 };
 function render(){
  pending=false;
  const name=plainText(),wide=landscape(),mode=wide?'landscape':'portrait';
  if(titleEl.dataset.rimaV76Title===name&&titleEl.dataset.rimaV76Mode===mode){
   const first=titleEl.querySelector('.rima-v76-title-track>span');
   if(first&&!wide){
    const needsScroll=first.getBoundingClientRect().width>titleEl.clientWidth+3;
    const track=titleEl.querySelector('.rima-v76-title-track');
    if(track)track.style.animationPlayState=needsScroll?'running':'paused';
   }
   return;
  }
  titleEl.dataset.rimaV76Title=name;
  titleEl.dataset.rimaV76Mode=mode;
  titleEl.setAttribute('aria-label',name);
  titleEl.textContent='';
  if(wide){
   // Landscape has enough horizontal room: one complete, static title, never a duplicate.
   titleEl.textContent=name;
   return;
  }
  const first=document.createElement('span');first.textContent=name;
  titleEl.appendChild(first);
  requestAnimationFrame(()=>{
   if(titleEl.dataset.rimaV76Title!==name||landscape())return;
   const width=Math.max(first.scrollWidth,first.getBoundingClientRect().width);
   const available=titleEl.clientWidth;
   if(width<=available+3)return;
   titleEl.textContent='';
   const track=document.createElement('span');track.className='rima-v76-title-track';
   const one=document.createElement('span');one.textContent=name;
   const gap=document.createElement('i');gap.className='rima-v76-title-gap';gap.setAttribute('aria-hidden','true');
   const two=document.createElement('span');two.textContent=name;two.setAttribute('aria-hidden','true');
   track.append(one,gap,two);track.style.setProperty('--rima-v76-distance',(-1*(width+48))+'px');
   track.style.animationDuration=Math.max(8,Math.min(24,(width+48)/34))+'s';
   titleEl.appendChild(track);
  });
 }
 function schedule(){
  if(pending)return;
  pending=true;
  requestAnimationFrame(()=>requestAnimationFrame(render));
 }
 const oldBar=window.zBarUI;
 if(typeof oldBar==='function'&&!oldBar.__rimaV76){
  const wrapped=function(){const result=oldBar.apply(this,arguments);schedule();return result};
  wrapped.__rimaV76=true;window.zBarUI=wrapped;
 }
 const oldLP=window.zLP;
 if(typeof oldLP==='function'&&!oldLP.__rimaV76){
  const wrapped=function(){const result=oldLP.apply(this,arguments);schedule();setTimeout(schedule,80);return result};
  wrapped.__rimaV76=true;window.zLP=wrapped;
 }
 if(window.MutationObserver)new MutationObserver(schedule).observe(titleEl,{childList:true,subtree:true,characterData:true});
 window.addEventListener('resize',schedule,{passive:true});
 window.addEventListener('orientationchange',schedule,{passive:true});
 if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule,{passive:true});
 if(document.fonts&&document.fonts.ready)document.fonts.ready.then(schedule).catch(()=>{});
 window.rimaPlayerTitleRefreshV76=schedule;
 window.rimaPlayerTitleRefreshV72=schedule;
 schedule();
})();
</script>
'''
# The V75 title observer called zBarUI after every DOM update, which would
# continuously overwrite the custom single/marquee rendering in V76.
obsA = h.find(" const pwn=document.getElementById('pwn');")
obsB = h.find("\n window.addEventListener('resize',()=>{if(window.rimaPlayerTitleRefreshV72)", obsA)
if obsA < 0 or obsB < 0:
    raise SystemExit('V76_FAIL: observador antigo do player V75 não encontrado')
h = h[:obsA] + " // V76 owns player title mutations; disable the recursive V75 observer.\n" + h[obsB:]
pos = h.lower().rfind('</body>')
if pos < 0:
    raise SystemExit('V76_FAIL: </body> ausente')
h = h[:pos] + css + '\n' + runtime + '\n' + h[pos:]

m = re.search(r'\bversionCode\s*(?:=\s*)?(\d+)', g)
if not m or m.group(1) != '95':
    raise SystemExit('V76_FAIL: versionCode base não é 95')
g = g[:m.start(1)] + '96' + g[m.end(1):]
m = re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']', g)
if not m or m.group(1) != '3.5.3':
    raise SystemExit('V76_FAIL: versionName base não é 3.5.3')
g = g[:m.start(1)] + '3.5.4' + g[m.end(1):]

hp.write_text(h, encoding='utf-8')
gp.write_text(g, encoding='utf-8')
print('V76_OK: compact selector spacing; exercise-specific rhyme hints for trocadilhos/chain/challenges; challenge copy wraps to 2 lines without final punctuation; portrait-only marquee and full static landscape player title; player category under title; 3.5.4/code96')
