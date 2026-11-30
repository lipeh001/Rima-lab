#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve()
p=root/'app/src/main/assets/rima-lab.html'
if not p.is_file(): raise SystemExit('V96_FAIL: HTML ausente')
h=p.read_text(encoding='utf-8')
marker='rimalab-v96-stable-word-fit'
css=r'''<style id="rimalab-v96-stable-word-fit">
/* Keep the impact type, but reserve enough horizontal room for long generated phrases.
   The final font size is applied in the same render as the word: no grow/shrink flash. */
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v95-word-content>.rima-challenge-copy{
 font-size:clamp(20px,5.5vh,46px)!important;
 line-height:1.08!important;letter-spacing:-.035em!important;
 width:100%!important;max-width:100%!important;min-width:0!important;
 box-sizing:border-box!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:normal!important;
 text-wrap:balance!important;max-height:3.25em!important;overflow:hidden!important
}
@media(orientation:landscape) and (min-width:560px){
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content>.rima-v79-stage-copy,
 html body.pl:not(.pv).rima-live-landscape #ao>#su>#lv:not([hidden])>#stg.stage #cb.rima-v95-word-content>.rima-challenge-copy{
  font-size:clamp(22px,6vh,26px)!important;line-height:1.08!important;
  letter-spacing:-.035em!important;max-width:100%!important;overflow-wrap:anywhere!important
 }
}
</style>'''
if marker not in h:
    if '</body>' not in h: raise SystemExit('V96_FAIL: </body> ausente')
    h=h.replace('</body>',css+'\n</body>',1)
p.write_text(h,encoding='utf-8')
print('V96_OK: tamanho final estável para frases longas em retrato e paisagem.')
