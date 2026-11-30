#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve()
hp=root/'app/src/main/assets/rima-lab.html'
gp=next((p for p in (root/'app/build.gradle',root/'app/build.gradle.kts') if p.exists()),None)
if not hp.is_file() or gp is None: raise SystemExit('V81_FAIL: HTML/Gradle ausente')
h=hp.read_text(encoding='utf-8');g=gp.read_text(encoding='utf-8')
if 'rimalab-landscape-fit-and-tempo-v81' in h: raise SystemExit('V81_FAIL: patch já aplicado')
if 'rimalab-stage-copy-curvature-v80' not in h: raise SystemExit('V81_FAIL: base V80 ausente')
# Extend both audio-analysis searches. Keep the existing onset/phase analysis intact.
for old in ('bp<=150.001','bp<=150.001'):
 if old not in h: raise SystemExit('V81_FAIL: faixa de busca BPM não encontrada')
 h=h.replace(old,'bp<=200.001',1)
# Allow high-tempo detections through the existing validation gate.
old='an.bpm<=170'
if old not in h: raise SystemExit('V81_FAIL: limite de validação BPM não encontrado')
h=h.replace(old,'an.bpm<=200',1)
# SoundCloud title hints above 150 are real tempos, not automatically half-time.
old='if(b>150)b=Math.round(b/2);if(b>=60&&b<=150)'
if old not in h: raise SystemExit('V81_FAIL: normalização SoundCloud não encontrada')
h=h.replace(old,'if(b>=50&&b<=200)',1)
# Replace only the existing live-landscape grid sizing; preserve the stage-above-selector structure.
old='grid-template-rows:34px minmax(140px,1.2fr) minmax(138px,.95fr) 38px!important;'
new='grid-template-rows:30px minmax(102px,.9fr) minmax(118px,1.1fr) 34px!important;'
if old not in h: raise SystemExit('V81_FAIL: grade horizontal principal não encontrada')
h=h.replace(old,new,1)
old='inset:6px 10px calc(94px + env(safe-area-inset-bottom,0px)) 10px!important;'
new='inset:4px 8px calc(86px + env(safe-area-inset-bottom,0px)) 8px!important;'
if old not in h: raise SystemExit('V81_FAIL: área útil horizontal não encontrada')
h=h.replace(old,new,1)
old='@media(orientation:landscape) and (min-width:560px) and (max-height:440px){'
if old not in h: raise SystemExit('V81_FAIL: media query de tela baixa não encontrada')
# Add a final scoped override so flex children can shrink and the beat list remains the sole scroll surface.
css=r'''<style id="rimalab-landscape-fit-and-tempo-style-v81">
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]){
  grid-template-rows:30px minmax(102px,.9fr) minmax(118px,1.1fr) 34px!important;
  gap:3px 0!important;align-content:stretch!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>#stg.stage{min-height:0!important;min-width:0!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.card:not(.stage){min-height:0!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq{min-height:0!important;overflow:hidden!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.bsl:not([hidden]),
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]) #bq>.rima-v43-favlist:not([hidden]){
  min-height:0!important;flex:1 1 0!important;overflow-x:hidden!important;overflow-y:auto!important;
  touch-action:pan-y!important;-webkit-overflow-scrolling:touch!important;overscroll-behavior-y:contain!important
 }
}
@media(orientation:landscape) and (min-width:560px) and (max-height:440px){
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden]){
  grid-template-rows:28px minmax(96px,.85fr) minmax(112px,1.15fr) 32px!important;
  gap:2px 0!important
 }
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.bk{height:28px!important;min-height:28px!important;max-height:28px!important}
 html body.pl:not(.pv).rima-live-landscape #lv:not([hidden])>.btn.w{height:32px!important;min-height:32px!important;max-height:32px!important}
}
</style>'''
h=h.replace('</body>',css+'\n</body>',1)
# Version bump from 3.5.8 / 100 only.
m=re.search(r'\bversionCode\s*(?:=\s*)?(\d+)',g)
if not m or m.group(1)!='100': raise SystemExit('V81_FAIL: versionCode base não é 100')
g=g[:m.start(1)]+'101'+g[m.end(1):]
m=re.search(r'\bversionName\s*(?:=\s*)?["\']([^"\']+)["\']',g)
if not m or m.group(1)!='3.5.8': raise SystemExit('V81_FAIL: versionName base não é 3.5.8')
g=g[:m.start(1)]+'3.5.9'+g[m.end(1):]
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('V81_OK: landscape stage/list fit and touch scrolling; beat analysis search 60-200 BPM; SoundCloud high-tempo hints preserved; 3.5.9/code101')
