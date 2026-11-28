const fs=require('fs'),path=require('path'),root=process.argv[2]||process.cwd();
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gradlePath=['app/build.gradle','app/build.gradle.kts'].map(x=>path.join(root,x)).find(fs.existsSync);
if(!gradlePath)throw Error('V81: Gradle ausente');
const gradle=fs.readFileSync(gradlePath,'utf8');
const checks=[
 ['patch V81 aplicado',html.includes('rimalab-landscape-fit-and-tempo-style-v81')],
 ['busca principal até 200 BPM',(html.match(/bp<=200\.001/g)||[]).length>=2],
 ['validação aceita BPM alto',html.includes('an.bpm<=200')],
 ['SoundCloud preserva BPM acima de 150',html.includes('if(b>=50&&b<=200)')],
 ['palco e seletor em linhas verticais',html.includes('grid-template-rows:30px minmax(102px,.9fr) minmax(118px,1.1fr) 34px!important')],
 ['rolagem vertical interna do seletor',html.includes('overflow-y:auto!important;')&&html.includes('touch-action:pan-y!important')],
 ['versionCode 101',/versionCode\s*(?:=\s*)?101/.test(gradle)],
 ['versionName 3.5.9',/versionName\s*(?:=\s*)?["']3\.5\.9["']/.test(gradle)]
];
for(const [label,ok] of checks){console.log((ok?'PASS ':'FAIL ')+label);if(!ok)process.exitCode=1}
if(!process.exitCode)console.log('V81_TEST_OK');

