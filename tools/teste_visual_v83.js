const fs=require('fs'),path=require('path');
const root=process.argv[2]||process.cwd();
const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const gradlePath=['app/build.gradle','app/build.gradle.kts'].map(x=>path.join(root,x)).find(fs.existsSync);
if(!gradlePath)throw Error('V83: Gradle ausente');
const gradle=fs.readFileSync(gradlePath,'utf8');
const checks=[
 ['V83 CSS/runtime presente',html.includes('rimalab-landscape-viewport-and-catalog-tempo-v83')&&html.includes('rimalab-landscape-viewport-runtime-v83')],
 ['breakpoint horizontal compatível com WebView 360 CSS px',html.includes('(orientation:landscape) and (min-width:360px)')&&!/\(orientation:landscape\)\s+and\s+\(min-width:560px\)/.test(html)],
 ['stage em largura total e sem max-width 640 herdado',html.includes('html body.pl:not(.pv) #lv:not([hidden])>#stg.stage')&&html.includes('width:100%!important;max-width:none!important')],
 ['seletor tem rolagem vertical e gesto pan-y',html.includes('overflow-y:auto!important;overscroll-behavior-y:contain!important')&&html.includes('touch-action:pan-y!important')],
 ['layout reserva espaço real do player',html.includes('getBoundingClientRect().top+5')],
 ['tempo individual index 11 preservado no catálogo normalizado',html.includes('Number(x[11])>=50&&Number(x[11])<=200')],
 ['seleção usa BPM específico antes do BPM genérico',html.includes('ZS.catalogTempoHint=catalogTempo;ZS.bpm=ZS.b0=catalogTempo||ZLIB[ZS.s][0]')],
 ['SoundCloud não sobrescreve BPM válido do catálogo',html.includes('!(ZS.catalogTempoHint>=50&&ZS.catalogTempoHint<=200)')],
 ['cache antigo an7 invalidado',!html.includes("'an7_'+")&&html.includes("'an8_'+")],
 ['cache exige versão 8',html.includes('a.analysisVersion===8')],
 ['versionCode 103',/\bversionCode\s*(?:=\s*)?103/.test(gradle)],
 ['versionName 3.6.1',/\bversionName\s*(?:=\s*)?["']3\.6\.1["']/.test(gradle)]
];
for(const [label,ok] of checks){console.log((ok?'PASS ':'FAIL ')+label);if(!ok)process.exitCode=1}
if(process.exitCode)process.exit(1);

/* Synthetic audio regression: boom bap at 92 and 184, fast trap and drill.
   The 184 BPM case deliberately carries the 187 BPM catalog hint. */
const start=html.indexOf('function rimaAnalyze0('),end=html.indexOf('\nfunction rimaWave',start);
if(start<0||end<0)throw Error('V83: analyzer source not found');
const analyze=new Function(html.slice(start,end)+';return rimaAnalyze0')();
function synth(bpm,style){
 const sr=22050,dur=38,n=sr*dur,x=new Float32Array(n),P=60/bpm;
 function hit(t,low,amp){
  const c=Math.round(t*sr),len=Math.round(sr*.16);
  for(let i=0;i<len&&c+i<n;i++){
   const tt=i/sr,f=low?65*Math.exp(-tt*22)+38:180*Math.exp(-tt*12)+90;
   x[c+i]+=amp*Math.exp(-tt*(low?25:17))*Math.sin(2*Math.PI*f*tt);
  }
 }
 for(let t=1.2;t<dur;t+=P){
  const beat=Math.round((t-1.2)/P)%4;
  if(style==='boom'){if(beat===0||beat===2)hit(t,1,.9);if(beat===1||beat===3)hit(t,0,.45)}
  if(style==='trap'){if(beat===0||beat===2)hit(t,1,.85);if(beat===2)hit(t,0,.5);for(let j=1;j<4;j++)hit(t+j*P/4,0,.16)}
  if(style==='drill'){if(beat===0||beat===3)hit(t,1,.85);if(beat===2)hit(t,0,.55);if(beat===1)hit(t+P/2,1,.2)}
 }
 return x;
}
const cases=[['boom bap 92',92,'boom',92],['boom bap double-time 184',184,'boom',187],['trap 140',140,'trap',140],['drill 142',142,'drill',142]];
for(const [label,expected,style,hint] of cases){
 const a=analyze(synth(expected,style),22050,{hint});
 const bpmOK=!!a&&Math.abs(a.bpm-expected)<=2;
 const phaseOK=!!a&&Math.abs(a.g0-1.2)<=.045;
 console.log((bpmOK?'PASS ':'FAIL ')+label+' BPM='+((a&&a.bpm)||'null'));
 console.log((phaseOK?'PASS ':'FAIL ')+label+' fase='+((a&&a.g0)||'null')+'s');
 if(!bpmOK||!phaseOK)process.exitCode=1;
}
if(!process.exitCode)console.log('V83_TEST_OK');

