#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
html_path = root / 'app/src/main/assets/rima-lab.html'
if not html_path.exists():
    raise SystemExit(f'HTML não encontrado: {html_path}')
html = html_path.read_text(encoding='utf-8')
marker = 'rimalab-hints-single-owner-v92'
if marker in html:
    raise SystemExit('V92 já aplicado; não duplicando o patch.')
old = "function show(){\n rm.textContent='';"
new = "function show(){\n if(typeof window.rimaSetExerciseHintsV79==='function'){window.rimaSetExerciseHintsV79(window.__rimaExerciseHintsV76);return;}\n rm.textContent='';"
if html.count(old) != 1:
    raise SystemExit(f'V92: esperava uma função show() legada; encontrei {html.count(old)}')
html = html.replace(old, new, 1)
style = '<style id="rimalab-hints-single-owner-v92">/* V92: o runtime V79 é a única fonte de estado/renderização das dicas; o observer legado apenas delega. */</style>'
if '</body>' not in html:
    raise SystemExit('V92: </body> ausente')
html = html.replace('</body>', style + '\n</body>', 1)
html_path.write_text(html, encoding='utf-8')
print('V92_APPLIED: MutationObserver legado agora delega ao runtime V79 sem apagar os chips de rima.')
