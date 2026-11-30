'use strict';
const fs = require('fs');
const path = require('path');
const root = process.argv[2] || process.cwd();
const htmlPath = path.join(root, 'app', 'src', 'main', 'assets', 'rima-lab.html');
if (!fs.existsSync(htmlPath)) throw new Error('V94_FAIL: HTML do app ausente.');
const html = fs.readFileSync(htmlPath, 'utf8');
function assert(condition, message) {
  if (!condition) throw new Error('V94_FAIL: ' + message);
}
assert((html.match(/rimalab-v94-interaction-visibility-word-wrap/g) || []).length === 1, 'marcador V94 deve existir exatamente uma vez.');
assert(html.includes("const selectedTrack=!!(window.ZS&&window.ZS.k==='lib'&&String(window.ZS.key||'').trim());"), 'player live não considera beat selecionado durante loading/pausa.');
assert(html.includes("const audio=body.classList.contains('rima-player-visible')||(live&&selectedTrack);"), 'gate V51 não preserva a elegibilidade do player no palco.');
assert(html.includes('html body.rima-live-landscape #bq>.bsl[hidden]'), 'lista de catálogo oculta ainda pode interceptar Favoritos em landscape.');
assert(html.includes('pointer-events:none!important'), 'listas ocultas ainda recebem eventos de ponteiro.');
assert(html.includes('#cb.rima-v79-word-wrap>.rima-v79-stage-copy'), 'wrapper de palavras longas não recebe regra responsiva.');
assert(html.includes('overflow-wrap:anywhere!important') && html.includes('word-break:break-word!important'), 'texto longo não tem quebra de linha garantida.');
assert(html.includes('font-size:clamp(20px,5.4vh,44px)!important'), 'tamanho tipográfico responsivo para texto longo ausente.');
console.log('V94_TEST_OK: hit-testing de Favoritos, persistência do player em troca de beat e quebra de textos longos protegidos.');
