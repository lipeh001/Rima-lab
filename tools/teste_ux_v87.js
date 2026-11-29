'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm');
const root=path.resolve(process.argv[2]||'.');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gradlePath=['app/build.gradle','app/build.gradle.kts'].map(p=>path.join(root,p)).find(fs.existsSync);
if(!gradlePath)throw new Error('V87_TEST: Gradle não encontrado');
const gradle=fs.readFileSync(gradlePath,'utf8');
function assert(ok,msg){if(!ok)throw new Error('V87_TEST_FAIL: '+msg)}
const runtimeStart=html.indexOf('<script id="rimalab-interaction-transition-cache-v87">');
const runtimeEnd=html.indexOf('</script>',runtimeStart);
assert(runtimeStart>=0&&runtimeEnd>runtimeStart,'runtime de transição ausente');
const runtime=html.slice(runtimeStart,runtimeEnd);
assert(!runtime.includes('<style')&&!runtime.includes('createElement(\'style\')'),'correção alterou CSS/visual');
assert(html.includes('window.__rimaDecodedPutV87(ck,buf)'),'zLocLoad não armazena AudioBuffer decodificado');
assert(html.includes('const hot=ck&&window.__rimaDecodedGetV87?window.__rimaDecodedGetV87(ck):null;'),'zLocLoad não consulta cache decodificado');
assert(!runtime.includes('eval(')&&!runtime.includes('loadSource=String(zLocLoad)'),'loader original não pode ser recompilado via eval');
assert(runtime.includes('Preparando o próximo beat. O palco inicia automaticamente assim que carregar.'),'estado de espera do próximo beat ausente');
assert(runtime.includes('window.__rimaQueueNextV87'),'prefetch não lê a fila ativa');
assert(runtime.includes('window.__rimaInteractionDiagnosticsV87'),'diagnóstico de transições/cache ausente');
assert(html.includes("const keepActive=!!(window.play&&ZS&&ZS.k==='lib'&&ZS.key&&queue&&queue.length);"),'navegação entre categorias apaga indevidamente a fila');
assert(html.includes('lastEndToken')&&html.includes('lastEndAt'),'fim duplicado não é deduplicado');
assert(!runtime.includes('analysisVersion=')&&!runtime.includes('an8_'),'motor/cache de BPM foi alterado indevidamente');
assert(!/\.innerHTML\s*=/.test(runtime),'runtime reescreve a interface inteira');
assert(/\bversionCode\s*(?:=\s*)?107\b/.test(gradle),'versionCode não avançou para 107');
assert(/\bversionName\s*(?:=\s*)?["']3\.6\.5["']/.test(gradle),'versionName não avançou para 3.6.5');

const m=html.match(/<script id="rimalab-playlist-player-landscape-v41">([\s\S]*?)<\/script>/);
assert(m,'gerenciador V41 não encontrado');
const rows={
 'Boom bap':[
  ['a.mp3','A',0,0,'11'],['b.mp3','B',0,0,'12'],['c.mp3','C',0,0,'13']
 ],
 'Trap':[
  ['d.mp3','D',0,0,'21'],['e.mp3','E',0,0,'22']
 ],
 'Drill':[
  ['f.mp3','F',0,0,'31'],['g.mp3','G',0,0,'32']
 ]
};
let now=10000,baseCalls=[],baseEnd=0,baseShuffle=0,baseStep=0,baseRepeat=0,savedAuto=0;
const listeners={};
const sandbox={
 console,Math,Number,String,Array,Object,Set,Map,JSON,Date,
 performance:{now:()=>now},
 setTimeout:()=>1,clearTimeout:()=>{},
 document:{
  readyState:'complete',
  querySelector:()=>null,
  addEventListener:(type,fn)=>{(listeners[type]??=[]).push(fn)}
 },
 localStorage:{getItem:key=>key==='rimalab_favorites_v29'?JSON.stringify(['jm-11','jm-22','jm-22']):null,setItem:()=>{}},
 ZLIB:Object.fromEntries(Object.entries(rows).map(([k,v])=>[k,[k==='Boom bap'?92:k==='Trap'?140:142,v]])),
 ZS:{s:'Boom bap',i:0,k:'lib',key:'jm-11',rep:'off',shuf:0,tab:'lib'},
 zTok:1,play:true,
 zLP:function(i,a,cat){const s=cat||this.ZS.s;this.ZS.s=s;this.ZS.i=i;this.ZS.k='lib';this.ZS.tab='lib';this.ZS.key='jm-'+this.ZLIB[s][1][i][4];this.zTok++;baseCalls.push({category:s,index:i,key:this.ZS.key});return true},
 zLS:function(s){this.ZS.s=s;return true},
 zStep:function(){baseStep++},
 zShuf:function(){baseShuffle++},
 zRep:function(){baseRepeat++;this.ZS.rep=this.ZS.rep==='one'?'all':this.ZS.rep==='all'?'off':'one'},
 zEnd:function(){baseEnd++},
 zSetPL:function(){},zUI:function(){},zBarUI:function(){},
 zAutoSaveFinishedBeatV8:function(){savedAuto++}
};
sandbox.window=sandbox;
vm.runInNewContext(m[1],sandbox,{timeout:1000});
const snap=()=>sandbox.__rimaQueueSnapshotV87();
const keys=()=>snap().items.map(x=>x.key);
function test(name,fn){fn();console.log('PASS '+name)}
test('seleção manual inicial cria fila sem carregar duas vezes',()=>{
 const before=baseCalls.length;
 sandbox.zLP(0,0,'Boom bap');
 assert(baseCalls.length-before===1,'seleção manual chamou zLP '+(baseCalls.length-before)+' vezes');
 assert(snap().kind==='category'&&snap().index===0,'fila/cursor inicial incorreto');
 assert(keys().join(',')==='jm-11,jm-12,jm-13','fila inicial incorreta');
});
test('fim de faixa avança automaticamente para o próximo ID',()=>{
 const old=sandbox.zTok;sandbox.zEnd(old);
 assert(sandbox.ZS.key==='jm-12','próximo beat não foi selecionado');
 assert(snap().index===1,'cursor não avançou');
 assert(savedAuto===1,'conclusão da faixa não foi salva antes do avanço');
});
test('evento de fim antigo não repete faixa após a troca',()=>{
 const before=baseCalls.length,old=sandbox.zTok-1;
 sandbox.zEnd(old);
 assert(baseCalls.length===before,'evento antigo disparou uma segunda troca');
 assert(sandbox.ZS.key==='jm-12','faixa mudou com evento obsoleto');
});
test('troca de categoria durante reprodução preserva fila atual',()=>{
 sandbox.zLS('Trap');
 assert(snap().kind==='category'&&keys().join(',')==='jm-11,jm-12,jm-13','navegar para Trap destruiu a fila Boom bap');
 const old=sandbox.zTok;sandbox.zEnd(old);
 assert(sandbox.ZS.key==='jm-13'&&sandbox.ZS.s==='Boom bap','fila ativa não retomou categoria/beat correto');
});
test('seleção manual em Trap substitui a fila pela categoria nova',()=>{
 sandbox.zLP(1,0,'Trap');
 assert(snap().kind==='category'&&keys().join(',')==='jm-21,jm-22','fila Trap não foi reconstruída');
 assert(snap().index===1&&sandbox.ZS.key==='jm-22','índice manual Trap foi perdido');
});
test('favoritos deduplicam IDs e iniciam no favorito escolhido',()=>{
 sandbox.rimaV41StartFavorites('jm-11');
 assert(snap().kind==='favorites','fila de favoritos não iniciou');
 assert(keys().join(',')==='jm-11,jm-22','favoritos têm duplicatas ou itens errados');
 assert(sandbox.ZS.key==='jm-11','não iniciou no favorito pedido');
 const old=sandbox.zTok;sandbox.zEnd(old);
 assert(sandbox.ZS.key==='jm-22','próximo favorito não abriu');
});
test('repetir uma faixa delega ao player original sem recarregar faixa',()=>{
 sandbox.rimaV41StartFavorites('jm-11');
 sandbox.ZS.rep='one';
 const before=baseCalls.length,ends=baseEnd;
 sandbox.zEnd(sandbox.zTok);
 assert(baseCalls.length===before,'repetir uma faixa reabriu/recarregou o beat');
 assert(baseEnd===ends+1,'repetição não foi delegada ao comportamento original');
});
test('repetir playlist volta ao primeiro item no fim',()=>{
 sandbox.ZS.rep='off';sandbox.zLP(1,0,'Trap');sandbox.ZS.rep='all';
 sandbox.zEnd(sandbox.zTok);
 assert(sandbox.ZS.key==='jm-21','repeat all não voltou ao primeiro beat');
});
test('fila permanece por ID quando o catálogo muda de ordem',()=>{
 sandbox.ZS.rep='off';sandbox.zLP(0,0,'Boom bap');
 sandbox.ZLIB['Boom bap'][1].reverse();
 sandbox.zStep(1);
 assert(sandbox.ZS.key==='jm-12','índice obsoleto abriu o beat errado após reordenação');
 assert(snap().index===1,'cursor de fila não permaneceu por chave estável');
});
test('shuffle mantém beat atual e não duplica faixas',()=>{
 sandbox.zLP(0,0,'Drill');
 sandbox.zShuf();
 const s=snap(),k=s.items.map(x=>x.key);
 assert(s.kind==='category'&&k[0]===sandbox.ZS.key,'shuffle removeu/moveu o beat atual');
 assert(new Set(k).size===k.length,'shuffle criou faixa duplicada');
});
assert(savedAuto>=2,'não houve chamadas de salvamento automático');
console.log('V87_QUEUE_TEST_OK: 10/10 cenários de fila, repetição, favoritos, navegação e transição.');
