#!/usr/bin/env node
'use strict';
const fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const assert=(ok,msg)=>{if(!ok)throw new Error('V89_TEST_FAIL: '+msg)};
const id='rimalab-landscape-stage-hit-targets-v89';
const a=html.indexOf('<style id="'+id+'">'),b=html.indexOf('</style>',a),css=html.slice(a,b);
assert(a>0&&b>a,'CSS V89 ausente');
assert(css.includes('grid-template-rows:34px minmax(270px,auto) minmax(230px,auto) 38px!important'),'linha do palco não reserva altura para as dicas');
assert(css.includes('#stg.stage')&&css.includes('z-index:82!important')&&css.includes('isolation:isolate!important'),'palco não cria contexto acima do cartão');
assert(css.includes('#stg.stage #rmt')&&css.includes('z-index:12!important')&&css.includes('pointer-events:auto!important'),'botão de dicas sem hit target prioritário');
assert(css.includes('> .card:not(.stage)')&&css.includes('z-index:1!important'),'cartão de beats não foi colocado abaixo do palco');
assert(html.includes('rimalab-landscape-stage-hit-targets-v89-runtime'),'runtime responsivo V89 ausente');
assert(html.includes('window.rimaV89RefreshStageHitTargets=schedule'),'refresh V89 não exposto');
console.log('V89_TEST_OK: landscape stage and rhyme hint button remain the top hit target');
