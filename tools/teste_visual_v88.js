#!/usr/bin/env node
'use strict';
const fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const assert=(ok,msg)=>{if(!ok)throw new Error('V88_TEST_FAIL: '+msg)};
const id='rimalab-landscape-hints-and-long-challenge-wrap-v88';
const start=html.indexOf('<style id="'+id+'">'),end=html.indexOf('</style>',start);
const css=html.slice(start,end);
assert(start>0&&end>start,'CSS V88 ausente');
assert(css.includes('#rm:not(:empty)')&&css.includes('flex:0 0 auto!important')&&css.includes('min-height:26px!important'),'área de dicas não tem altura mínima nem proteção contra flex shrink');
assert(css.includes('#ao > #su > #lv:not([hidden]) > #stg.stage'),'seletor de estágio não supera as regras de layout V86');
assert(css.includes('minmax(210px,auto)'),'linha do estágio não reserva altura para as dicas');
assert(css.includes('overflow-wrap:anywhere!important')&&css.includes('word-break:break-word!important'),'quebra de texto longo ausente');
assert(css.includes('font-size:clamp(18px,4.8vw,25px)!important'),'escala tipográfica de desafio longo não está limitada');
assert(html.includes('rimalab-landscape-hints-and-long-challenge-wrap-v88-runtime'),'runtime de reflow V88 ausente');
assert(html.includes('window.rimaV88RefreshStageLayout=schedule'),'função de atualização de layout V88 ausente');
console.log('V88_TEST_OK: landscape hint row, live-stage height, long challenge wrapping and orientation refresh');
