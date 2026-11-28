const fs=require('fs'),path=require('path');
const root=process.argv[2]||process.cwd();
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gp=['app/build.gradle','app/build.gradle.kts'].map(x=>path.join(root,x)).find(fs.existsSync);
if(!gp)throw Error('V86: Gradle ausente');
const gradle=fs.readFileSync(gp,'utf8');
const checks=[
 ['CSS V86 presente',html.includes('rimalab-landscape-stage-and-vertical-beat-list-v86')],
 ['runtime V86 presente',html.includes('rimalab-landscape-stage-and-list-runtime-v86')],
 ['container da etapa vira viewport integral',html.includes('#ao {')&&html.includes('width:100vw!important;height:100vh!important')],
 ['rótulo redundante de troca de beat não ocupa espaço do seletor',html.includes('> .card:not(.stage) > p.mut {')&&html.includes('display:none!important')],
 ['conteúdo de configuração some durante palco ativo',html.includes('#ao > #su > .home-hero')&&html.includes('#train-step-2')&&html.includes('display:none!important')],
 ['palco e seletor usam uma única coluna',html.includes('grid-template-columns:minmax(0,1fr)!important')&&html.includes('position:absolute!important;inset:4px 8px')],
 ['palco fica antes do seletor',html.includes('grid-row:2!important')&&html.includes('grid-row:3!important')],
 ['lista vertical e com gesto pan-y',html.includes("flex-direction','column'")&&html.includes("overflow-y','auto'")&&html.includes("overflow-x','hidden'")],
 ['lista tem altura suficiente para card inteiro',html.includes("min-height','88px'")&&html.includes("min-height','76px'")],
 ['lista centralizada com margens',html.includes("width','calc(100% - 40px)")&&html.includes("margin','6px auto 10px")],
 ['função antiga não força faixa horizontal de 112px',!html.includes("height','112px','important'")&&!html.includes("flex','0 0 112px','important'")],
 ['observer V82 não zera a altura da lista',html.includes("set('height','auto');set('min-height','128px');set('max-height','min(34vh,190px)')")],
 ['observer V82 mantém a lista centralizada',html.includes("set('width','calc(100% - 40px)');set('max-width','none');set('margin','6px auto 10px')" )],
 ['player não foi alterado pelo patch V86',!html.includes('rimalab-landscape-stage-and-vertical-beat-list-v86')||!html.slice(html.indexOf('rimalab-landscape-stage-and-vertical-beat-list-v86')).includes('#pbar')],
 ['motor de BPM não foi alterado pelo patch V86',!html.slice(html.indexOf('rimalab-landscape-stage-and-vertical-beat-list-v86')).includes('analysisVersion')],
 ['versionCode 106',/\bversionCode\s*(?:=\s*)?106/.test(gradle)],
 ['versionName 3.6.4',/\bversionName\s*(?:=\s*)?["']3\.6\.4["']/.test(gradle)]
];
for(const [name,ok] of checks){console.log((ok?'PASS ':'FAIL ')+name);if(!ok)process.exitCode=1}
if(process.exitCode)process.exit(1);
console.log('V86_TEST_OK');
