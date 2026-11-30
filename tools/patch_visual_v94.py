from pathlib import Path
import sys

root = Path(sys.argv[1])
html_path = root / "app" / "src" / "main" / "assets" / "rima-lab.html"
if not html_path.is_file():
    raise SystemExit(f"V94_FAIL: HTML do app ausente: {html_path}")

html = html_path.read_text(encoding="utf-8")
marker = "rimalab-v94-interaction-visibility-word-wrap"
if marker in html:
    raise SystemExit("V94_FAIL: patch V94 já aplicado; não duplicar runtime.")

required = [
    "rimalab-player-stage-gate-runtime-v51",
    "rimalab-live-stage-player-persistent-v93",
    "rimalab-unified-live-landscape-v91",
    "rima-v79-word-wrap",
]
missing = [item for item in required if item not in html]
if missing:
    raise SystemExit("V94_FAIL: pré-requisitos ausentes: " + ", ".join(missing))

old_gate = (
    "  const audio=body.classList.contains('rima-player-visible');\n"
    "  const eligible=(live||setupPreview)&&audio;"
)
new_gate = (
    "  const selectedTrack=!!(window.ZS&&window.ZS.k==='lib'&&String(window.ZS.key||'').trim());\n"
    "  const audio=body.classList.contains('rima-player-visible')||(live&&selectedTrack);\n"
    "  const eligible=(live||setupPreview)&&audio;"
)
if html.count(old_gate) != 1:
    raise SystemExit(f"V94_FAIL: gate V51 esperado uma vez, encontrado {html.count(old_gate)}.")
html = html.replace(old_gate, new_gate, 1)

css = r'''<style id="rimalab-v94-interaction-visibility-word-wrap">
/* V94: hidden catalog lists must never remain hit-testable above Favorites. */
html body.rima-live-landscape #bp>.bsl[hidden],
html body.rima-live-landscape #bq>.bsl[hidden],
html body.rima-live-landscape #bbq>.bsl[hidden],
html body.rima-live-landscape #bp>.catalog-attribution[hidden],
html body.rima-live-landscape #bq>.catalog-attribution[hidden],
html body.rima-live-landscape #bbq>.catalog-attribution[hidden],
html body #bp>.bsl[hidden],
html body #bq>.bsl[hidden],
html body #bbq>.bsl[hidden],
html body #bp>.catalog-attribution[hidden],
html body #bq>.catalog-attribution[hidden],
html body #bbq>.catalog-attribution[hidden]{
 display:none!important;visibility:hidden!important;pointer-events:none!important
}

/* The persistent player is eligible whenever a real beat is selected in the live stage.
   V51's audio-playing gate remains in place for setup preview, but no longer hides the
   live player during track changes, loading, pause, or a queued category selection. */
body.rima-v51-player-eligible #pbar,
body.rima-v93-live-stage-player #pbar{
 display:flex!important;visibility:visible!important;opacity:1!important;
 pointer-events:auto!important
}

/* Long exercise/challenge copy wraps inside the stage instead of overflowing one line. */
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap{
 display:flex!important;align-items:center!important;justify-content:center!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 white-space:normal!important;overflow:hidden!important;overflow-wrap:anywhere!important;
 word-break:break-word!important;text-align:center!important;line-height:1.08!important;
 font-size:clamp(20px,5.4vh,44px)!important;letter-spacing:-.025em!important;
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap>.rima-challenge-copy,
#lv:not([hidden]) #stg.stage #cb>.rima-v79-stage-copy,
#lv:not([hidden]) #stg.stage #cb>.rima-challenge-copy{
 display:block!important;position:relative!important;box-sizing:border-box!important;
 width:100%!important;max-width:100%!important;min-width:0!important;
 max-height:3.3em!important;overflow:hidden!important;white-space:normal!important;
 overflow-wrap:anywhere!important;word-break:break-word!important;text-wrap:balance!important;
 font-size:clamp(20px,5.4vh,44px)!important;line-height:1.08!important;
 letter-spacing:-.025em!important;text-align:center!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-v79-word-token{
 display:inline!important;white-space:normal!important;overflow-wrap:anywhere!important;
 word-break:break-word!important
}
#lv:not([hidden]) #stg.stage #cb.rima-v79-word-wrap .rima-curve-char{
 display:inline!important;position:static!important;transform:none!important;
 white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important
}
</style>'''

addition = "\n" + css + "\n"
if "</body>" in html:
    html = html.replace("</body>", addition + "</body>", 1)
else:
    html += addition

html_path.write_text(html, encoding="utf-8")
print("V94_OK: listas ocultas sem interceptar favoritos; player persistente durante troca/loading; textos longos do palco com quebra responsiva.")
