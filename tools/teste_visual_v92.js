#!/usr/bin/env node
'use strict';
const fs = require('fs');
const path = require('path');
const root = path.resolve(process.argv[2] || '.');
const html = fs.readFileSync(path.join(root, 'app/src/main/assets/rima-lab.html'), 'utf8');
const marker = '<style id="rimalab-hints-single-owner-v92">';
const delegated = "function show(){\n if(typeof window.rimaSetExerciseHintsV79==='function'){window.rimaSetExerciseHintsV79(window.__rimaExerciseHintsV76);return;}\n rm.textContent='';";
if (!html.includes(marker)) throw new Error('V92: marcador do runtime de dicas não encontrado.');
if (!html.includes(delegated)) throw new Error('V92: o observer legado ainda pode apagar os chips renderizados pelo V79.');
if (!html.includes('window.rimaSetExerciseHintsV79=renderHints')) throw new Error('V92: runtime V79 de dicas ausente.');
if (!html.includes('renderHints(window.__rimaExerciseHintsV76)')) throw new Error('V92: não há renderização inicial/atualizada das dicas.');
console.log('V92_TEST_OK: renderização de dicas com proprietário único; a bateria Chromium V2 verifica os chips visíveis e o conteúdo real.');
