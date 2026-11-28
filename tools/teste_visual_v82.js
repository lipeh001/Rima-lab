const fs=require('fs'),path=require('path'),root=process.argv[2]||process.cwd();
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gradlePath=['app/build.gradle','app/build.gradle.kts'].map(x=>path.join(root,x)).find(fs.existsSync);
if(!gradlePath)throw Error('V82: Gradle ausente');
const gradle=fs.readFileSync(gradlePath,'utf8');
const checks=[
 ['V82 runtime presente',html.includes('rimalab-final-landscape-stack-and-clean-stage-runtime-v82')],
 ['V82 CSS presente',html.includes('rimalab-final-landscape-stack-and-clean-stage-v82')],
 ['placeholder verde removido',!html.includes('As sugestões aparecem com a próxima palavra')],
 ['área de dica vazia oculta',html.includes('#lv:not([hidden]) #stg.stage #rm:empty{display:none!important')],
 ['contagem sem pop/rotação',html.includes("if(big){cb.classList.remove('pop');cb.style.transform='none'}")],
 ['Palavras permanece como modo inicial',html.includes("pk();setMode('pal');")],
 ['seleção automática do primeiro beat preservada',html.includes("zLP(0,0,'Boom bap')")],
 ['layout horizontal de uma coluna',html.includes('grid-template-columns:minmax(0,1fr)!important;')],
 ['palco em faixa própria acima do seletor',html.includes('grid-row:2!important;display:flex!important;position:relative!important;flex-direction:column!important;')],
 ['seletor abaixo do palco',html.includes('grid-row:3!important;display:flex!important;position:relative!important;flex-direction:column!important;')],
 ['lista com rolagem vertical',html.includes("set('overflow-y','auto')")&&html.includes("set('flex-direction','column')")],
 ['cards dos beats sem largura fixa 320px',html.includes("cs('width','100%')")&&html.includes("cs('height','auto')")],
 ['versionCode 102',/\bversionCode\s*(?:=\s*)?102/.test(gradle)],
 ['versionName 3.6.0',/\bversionName\s*(?:=\s*)?["']3\.6\.0["']/.test(gradle)]
];
for(const [label,ok] of checks){console.log((ok?'PASS ':'FAIL ')+label);if(!ok)process.exitCode=1}
if(!process.exitCode)console.log('V82_TEST_OK');

