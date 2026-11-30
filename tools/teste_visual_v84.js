const fs=require('fs'),path=require('path');
const root=process.argv[2]||process.cwd();
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gp=['app/build.gradle','app/build.gradle.kts'].map(x=>path.join(root,x)).find(fs.existsSync);
const gradle=fs.readFileSync(gp,'utf8');
const checks=[
 ['V83 viewport/player overrides removed',!html.includes('rimalab-landscape-viewport-and-catalog-tempo-v83')&&!html.includes('rimalab-landscape-viewport-runtime-v83')],
 ['V82 detector cache restored',html.includes("'an7_'+")&&!html.includes("'an8_'+")&&!html.includes('analysisVersion===8')],
 ['V82 per-track BPM experiment reverted',!html.includes('catalogTempoHint')&&!html.includes('Number(x[11])>=50')],
 ['original SoundCloud BPM fallback restored',html.includes('if(b>=50&&b<=200){ZS.bpm=ZS.b0=b;')],
 ['V84 stage-only layout present',html.includes('rimalab-horizontal-stage-width-only-v84')],
 ['stage spans complete grid width',html.includes('#lv:not([hidden])>#stg.stage')&&html.includes('grid-column:1/-1!important')&&html.includes('width:100%!important')],
 ['stage has no inherited narrow transform or float',html.includes('transform:none!important;float:none!important')],
 ['selector remains vertically scrollable',html.includes('overflow-y:auto!important')&&html.includes('touch-action:pan-y!important')],
 ['player has no V83 fixed 48px override',!html.includes('html body.pl:not(.pv) #pbar{   left:8px!important;right:8px!important;bottom:calc(4px + env(safe-area-inset-bottom,0px))!important;   width:auto!important;max-width:none!important;height:48px!important')],
 ['versionCode 104',/\bversionCode\s*(?:=\s*)?104/.test(gradle)],
 ['versionName 3.6.2',/\bversionName\s*(?:=\s*)?["']3\.6\.2["']/.test(gradle)]
];
for(const [label,ok] of checks){console.log((ok?'PASS ':'FAIL ')+label);if(!ok)process.exitCode=1}
if(process.exitCode)process.exit(1);
console.log('V84_TEST_OK: engine and player restored; only horizontal stage layout changed');

