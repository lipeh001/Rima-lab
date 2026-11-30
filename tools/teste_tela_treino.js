const fs = require('fs');
const p = process.argv[2] || 'app/src/main/assets/rima-lab.html';
const h = fs.readFileSync(p, 'utf8');
const lv = h.indexOf('<div id="lv" hidden>');
const stage = h.indexOf('<div class="card stage" id="stg"', lv);
const checks = [
  ['lvStart não oculta o contêiner #su que contém a tela #lv', !h.includes("$('#su').hidden=true")],
  ['tela de treino contém o palco depois do início da tela', lv >= 0 && stage > lv],
  ['calibração antiga é zerada uma única vez após atualização', h.includes("rimalab_lat_reset_v1") && h.includes("localStorage.removeItem('lat')")],
  ['calibração manual continua salvando o ajuste escolhido', h.includes("function setLat(v){v=Math.max(0,Math.min(300,+v||0));LAT=v;LATSET=true;try{localStorage.setItem('lat',v)")],
  ['etapa de treino continua com botão de voltar e parar', h.includes('onclick="lvStop()"')],
  ['modo Ligar duas palavras mostra somente o par, sem instrução', h.includes("big:a+' + '+b,sub:''") && h.includes("else if(m==='lig'){op.innerHTML=''}")],
  ['moldura do palco tem pulso luminoso sincronizado', h.includes('v2.8 — luz de palco') && h.includes('rl-frame-pulse') && h.includes('#stg.stage.hit::after')],
  ['catálogo mantém construção da lista e limite configurado, com seed embutido opcional', h.includes('function zBuild(st){') && h.includes('ZLIB[st][1]=') && (h.includes('RIMA_CATALOG_SEED_V8=') || h.includes('function zJm(st)'))],
  ['15 novas buscas de boom bap voltadas a batalha foram adicionadas', h.includes('rap de batalha instrumental brasileiro') && h.includes('hardcore east coast rap instrumental')],
  ['Jamendo percorre todas as buscas da categoria', h.includes('ZSG[st]+1<ZQ[st].length)')],
  ['início do treino exige beat realmente presente na lista selecionada e exibe aviso', h.includes("function lvStart(){ZNR=1;const selected=ZS.k==='lib'&&!!ZS.key&&Array.isArray(ZLIB[ZS.s])&&ZLIB[ZS.s][1].some(x=>zKey(x)===ZS.key);if(!selected){zFlash('Selecione um beat da lista antes de começar o treino.');") && h.includes("bp.scrollIntoView({behavior:'smooth',block:'center'})")],
];
let bad=0;
for(const [name,ok] of checks){console.log((ok?'OK  ':'FAIL ')+name);if(!ok)bad++;}
console.log(`${checks.length-bad}/${checks.length} verificações da tela de treino passaram`);
process.exit(bad?1:0);
