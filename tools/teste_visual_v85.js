const fs=require('fs'),path=require('path');
const root=process.argv[2]||process.cwd();
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gp=['app/build.gradle','app/build.gradle.kts'].map(x=>path.join(root,x)).find(fs.existsSync);
if(!gp)throw Error('V85: Gradle ausente');
const gradle=fs.readFileSync(gp,'utf8');
const id='rimalab-horizontal-page-scroll-and-touch-gutter-v85';
const i=html.indexOf('<style id="'+id+'">'),j=html.indexOf('</style>',i);
if(i<0||j<0)throw Error('V85: CSS ausente');
const css=html.slice(i,j);
const checks=[
 ['runtime de rolagem horizontal presente',html.includes('rimalab-horizontal-page-scroll-runtime-v85')],
 ['main horizontal permanece no viewport e rola verticalmente',css.includes('overflow-y:auto!important')&&css.includes('touch-action:pan-y!important')&&css.includes('overscroll-behavior-y:contain!important')],
 ['palco sai do posicionamento fixo e entra no fluxo da página',css.includes('#lv:not([hidden])')&&css.includes('position:relative!important;inset:auto!important')&&css.includes('overflow:visible!important')],
 ['palco ocupa toda a largura disponível',css.includes('#stg.stage')&&css.includes('width:100%!important;min-width:0!important;max-width:none!important')],
 ['altura do palco permite exibir cronômetro e conteúdo',css.includes('min-height:clamp(210px,62vh,290px)!important')&&css.includes('#stg.stage #cs')],
 ['seletor tem área interna mais estreita e centralizada',css.includes('width:calc(100% - 48px)!important')&&css.includes('margin:2px auto 8px!important')],
 ['lista aceita gesto vertical e rolagem independente',css.includes('overflow-y:auto!important')&&css.includes('touch-action:pan-y!important')&&css.includes('overscroll-behavior-y:contain!important')],
 ['cards dos beats continuam em largura integral da lista',css.includes('min-height:56px!important')&&css.includes('width:100%!important')],
 ['player não foi alterado pelo patch',!css.includes('#pbar')&&!css.includes('audio{')&&!css.includes('audio ')],
 ['motor de BPM não foi alterado pelo patch',!css.includes('bpm')&&!css.includes('analyze')],
 ['versionCode 105',/\bversionCode\s*(?:=\s*)?105/.test(gradle)],
 ['versionName 3.6.3',/\bversionName\s*(?:=\s*)?["']3\.6\.3["']/.test(gradle)]
];
for(const [name,ok] of checks){console.log((ok?'PASS ':'FAIL ')+name);if(!ok)process.exitCode=1}
if(process.exitCode)process.exit(1);
console.log('V85_TEST_OK');
