'use strict';
const fs = require('fs');
const path = require('path');
const root = path.resolve(process.argv[2] || '.');
const htmlPath = path.join(root, 'app/src/main/assets/rima-lab.html');
const html = fs.readFileSync(htmlPath, 'utf8');
function ok(value, message) {
  if (!value) throw new Error('RIMALAB_STABILITY_TEST_FAIL: ' + message);
}
const id = 'rimalab-stability-queue-and-word-layout';
ok((html.match(new RegExp(id, 'g')) || []).length === 1, 'CSS consolidado deve existir exatamente uma vez');
ok(html.includes('window.rimaV41AdvanceFailedTrack(ck)'), 'falha de áudio deve encaminhar a chave local correta');
ok(!html.includes('window.rimaV41AdvanceFailedTrack(key)'), 'referência indefinida key não pode permanecer');
ok(html.includes("const saved=new Set(readFav());"), 'fila de favoritos deve ser atualizada a partir dos favoritos atuais');
ok(html.includes('queue=tracks().filter(t=>saved.has(t.key));'), 'fila de favoritos deve excluir faixas que não são favoritas');
ok(html.includes('failedQueueKeys.add(failedKey);'), 'faixas com falha devem ser marcadas para evitar loops');
ok(html.includes('qIndex=failedIndex>=0?failedIndex:-1;'), 'recuperação deve localizar a faixa que falhou antes de avançar');
ok(html.includes("setTimeout(()=>rej(new Error('tempo de carregamento excedido')),7500)"), 'timeout geral de áudio deve ser limitado a 7,5s');
ok(html.includes("rej(new Error('tempo excedido'))}},6000);ZWAIT[k]"), 'timeout de download nativo deve ser limitado a 6s');
ok(html.includes("finish(reject,new Error('tempo excedido ao recuperar beat salvo')),4000);"), 'segunda tentativa deve ser limitada a 4s');
ok(html.includes('.rima-v95-word-content .rima-curve-char{\n display:inline!important;'), 'caracteres devem deixar de ser inline-block para permitir quebra');
ok(html.includes('transform:none!important;animation:none!important;'), 'animação/tamanho transitório de glifos deve ser neutralizado');
ok(html.includes('overflow-wrap:anywhere!important;word-break:break-word!important;'), 'palavras longas devem poder quebrar sem transbordar');
console.log('RIMALAB_STABILITY_TEST_OK: fila de favoritos/categoria, recuperação rápida e palavra sem transbordamento/pulo de escala.');
