'use strict';
const fs = require('fs');
const path = require('path');
const root = process.argv[2] || process.cwd();
const htmlPath = path.join(root, 'app', 'src', 'main', 'assets', 'rima-lab.html');
if (!fs.existsSync(htmlPath)) throw new Error('V93_FAIL: HTML do app ausente.');
const html = fs.readFileSync(htmlPath, 'utf8');
function assert(condition, message) {
  if (!condition) throw new Error('V93_FAIL: ' + message);
}
assert(html.includes('rimalab-live-stage-player-persistent-v93'), 'marcador V93 ausente.');
assert(html.includes('body.rima-v93-live-stage-player #pbar'), 'seletor de persistência do player ausente.');
assert(html.includes('display:flex!important') && html.includes('pointer-events:auto!important'), 'player não recebe visibilidade e área de toque explícitas.');
assert(html.includes("return state.k==='lib'&&!!String(state.key||'').trim();"), 'elegibilidade não exige beat real selecionado.');
assert(html.includes("const live=!lv.hidden&&(!setup||setup.hidden)&&!body.classList.contains('pv')&&!body.classList.contains('sy');"), 'player pode escapar do palco ou aparecer no setup.');
assert(html.includes("['zLP','zBarUI','zSetPL','rimaV41StartFavorites','rimaV51SyncPlayer'].forEach(wrap);"), 'transições de faixa/player não atualizam o estado V93.');
assert(html.includes("bar.style.removeProperty('display');"), 'o V93 não remove o display inline de ocultação aplicado durante carregamento.');
assert(html.includes('window.rimaV93SyncPlayer=apply;'), 'diagnóstico V93 não foi exposto.');
console.log('V93_OK: player condicionado ao palco e beat selecionado; persistência durante loading/pausa coberta pelo UX V2.');
