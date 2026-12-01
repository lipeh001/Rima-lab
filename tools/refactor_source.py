#!/usr/bin/env python3
from pathlib import Path
import re
import shutil
import sys

repo = Path(sys.argv[1]).resolve()
source = Path(sys.argv[2]).resolve()
persona_source = Path(sys.argv[3]).resolve()
assets = source / "app/src/main/assets"
html_path = assets / "rima-lab.html"
html = html_path.read_text(encoding="utf-8")

styles = re.findall(r"<style\b[^>]*>(.*?)</style\s*>", html, flags=re.I | re.S)
scripts = re.findall(r"<script\b[^>]*>(.*?)</script\s*>", html, flags=re.I | re.S)
if len(styles) != 78 or len(scripts) != 43:
    raise SystemExit(f"Base inesperada: {len(styles)} estilos e {len(scripts)} scripts")

scripts = [script for script in scripts if script.strip() != "window.__rimaWordRenderV78=true;"]
if len(scripts) != 42:
    raise SystemExit(f"Quantidade inesperada de scripts ativos: {len(scripts)}")

css = "\n\n".join(style.strip() for style in styles if style.strip())
core_js = scripts[0].strip() + "\n"
features_js = "\n;\n".join(script.strip() for script in scripts[1:]) + "\n"

html = re.sub(r"<style\b[^>]*>.*?</style\s*>", "", html, flags=re.I | re.S)
html = re.sub(r"<script\b[^>]*>.*?</script\s*>", "", html, flags=re.I | re.S)
html = html.replace("</head>", '<link rel="stylesheet" href="rima-lab.css">\n</head>', 1)
html = html.replace(
    "</body>",
    '<script src="rima-lab.js"></script>\n<script src="rima-lab-features.js"></script>\n</body>',
    1,
)
if "</head>" not in html or "</body>" not in html:
    raise SystemExit("HTML principal inválido")

(assets / "rima-lab.css").write_text(css + "\n", encoding="utf-8")
(assets / "rima-lab.js").write_text(core_js, encoding="utf-8")
(assets / "rima-lab-features.js").write_text(features_js, encoding="utf-8")
html_path.write_text(html, encoding="utf-8")

activity = source / "app/src/main/java/app/rimalab/MainActivity.java"
java = activity.read_text(encoding="utf-8")
anchor = "                Uri u = r.getUrl();\n"
if "rima-lab-features.js" not in java:
    block = """                Uri u = r.getUrl();
                if (u != null && "appassets.androidplatform.net".equals(u.getHost()) && u.getPath() != null) {
                    String asset = u.getPath().substring(1);
                    String mime = null;
                    if ("rima-lab.css".equals(asset)) mime = "text/css";
                    else if ("rima-lab.js".equals(asset) || "rima-lab-features.js".equals(asset)) mime = "application/javascript";
                    if (mime != null) {
                        try {
                            return new WebResourceResponse(mime, "UTF-8", getAssets().open(asset));
                        } catch (Exception e) {
                            return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found",
                                    new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
                        }
                    }
                }
"""
    if java.count(anchor) != 1:
        raise SystemExit("Não encontrei o ponto único de carregamento de assets no WebView")
    java = java.replace(anchor, block, 1)
    activity.write_text(java, encoding="utf-8")

gradle = source / "app/build.gradle"
build = gradle.read_text(encoding="utf-8")
build = re.sub(r"\bversionCode\s+\d+", "versionCode 107", build, count=1)
build = re.sub(r"\bversionName\s+['\"][^'\"]+['\"]", "versionName '3.6.5'", build, count=1)
build = re.sub(r"\s*signingConfigs\s*\{\s*debug\s*\{.*?\}\s*\}\s*", "\n", build, count=1, flags=re.S)
if "versionCode 107" not in build or "versionName '3.6.5'" not in build or "signingConfigs" in build:
    raise SystemExit("Configuração Gradle não corresponde à 3.6.5 ou ainda contém chave local")
gradle.write_text(build, encoding="utf-8")

(repo / "tests").mkdir(exist_ok=True)
shutil.copy2(persona_source, repo / "tests" / "ux-personas.js")
test_path = repo / "tests" / "ux-personas.js"
test = test_path.read_text(encoding="utf-8")
test = test.replace(
    "const html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');",
    """let html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const assets=path.join(root,'app/src/main/assets');
const css=fs.readFileSync(path.join(assets,'rima-lab.css'),'utf8');
const core=fs.readFileSync(path.join(assets,'rima-lab.js'),'utf8');
const features=fs.readFileSync(path.join(assets,'rima-lab-features.js'),'utf8');
const cssStart=html.indexOf('<link rel="stylesheet" href="rima-lab.css"');
if(cssStart<0)throw new Error('CSS externo ausente no HTML');
const cssEnd=html.indexOf('>',cssStart);
html=html.slice(0,cssStart)+html.slice(cssEnd+1);
for(const [name,source] of [['rima-lab.js',core],['rima-lab-features.js',features]]){
 const marker='<script src="'+name+'">';
 const scriptStart=html.indexOf(marker);
 if(scriptStart<0)throw new Error('Script externo ausente: '+name);
 const scriptEnd=html.indexOf('</script>',scriptStart);
 if(scriptEnd<0)throw new Error('Script externo sem fechamento: '+name);
 html=html.slice(0,scriptStart)+'<script>'+source+'</script>'+html.slice(scriptEnd+9);
}
"""
)
if "const assets=" not in test:
    raise SystemExit("Não consegui adaptar o teste de jornadas para os novos assets")
test_path.write_text(test, encoding="utf-8")

validate = """import fs from 'node:fs';
import { spawnSync } from 'node:child_process';

const assets = 'app/src/main/assets';
const html = fs.readFileSync(assets + '/rima-lab.html', 'utf8');
const gradle = fs.readFileSync('app/build.gradle', 'utf8');
const seed = JSON.parse(fs.readFileSync(assets + '/beats/catalog-seed.json', 'utf8'));
const extra = JSON.parse(fs.readFileSync(assets + '/beats/boom-bap-extra.json', 'utf8'));

const checks = [
  [html.includes('href="rima-lab.css"'), 'HTML aponta para o CSS'],
  [html.includes('src="rima-lab.js"'), 'HTML aponta para o núcleo JavaScript'],
  [html.includes('src="rima-lab-features.js"'), 'HTML aponta para os recursos JavaScript'],
  [gradle.includes('versionCode 107'), 'versionCode 107'],
  [gradle.includes("versionName '3.6.5'"), 'versionName 3.6.5'],
  [Array.isArray(seed.catalogs && seed.catalogs['Boom bap']) && seed.catalogs['Boom bap'].length === 88, '88 beats Boom bap'],
  [Array.isArray(seed.catalogs && seed.catalogs.Trap) && seed.catalogs.Trap.length === 77, '77 beats Trap'],
  [Array.isArray(seed.catalogs && seed.catalogs.Drill) && seed.catalogs.Drill.length === 74, '74 beats Drill'],
  [Array.isArray(extra.tracks) && extra.tracks.length === 30, '30 beats extras'],
];

for (const file of [assets + '/rima-lab.js', assets + '/rima-lab-features.js', 'tests/ux-personas.js']) {
  const result = spawnSync(process.execPath, ['--check', file], { encoding: 'utf8' });
  checks.push([result.status === 0, 'Sintaxe ' + file + (result.stderr ? ': ' + result.stderr.trim() : '')]);
}

for (const [passed, label] of checks) {
  if (!passed) {
    console.error('FAIL: ' + label);
    process.exitCode = 1;
  } else {
    console.log('OK: ' + label);
  }
}
"""
(repo / "tests" / "validate-source.mjs").write_text(validate, encoding="utf-8")

readme = """# Rima Lab

Aplicativo Android de treino de freestyle, com biblioteca de instrumentais, favoritos, player persistente, calibração de áudio e palco responsivo.

## Estrutura

- app/: aplicativo Android nativo e assets do WebView.
- app/src/main/assets/rima-lab.html: estrutura da interface.
- app/src/main/assets/rima-lab.css: estilos em ordem de aplicação.
- app/src/main/assets/rima-lab.js: núcleo do aplicativo.
- app/src/main/assets/rima-lab-features.js: recursos integrados do player, palco, favoritos, rotação e treino.
- app/src/main/assets/beats/: catálogo embarcado e instrumentais adicionais.
- tests/: validação de integridade e jornadas automatizadas.

## Build

Requer JDK 17, Android SDK e Gradle 8.7.

Para validar a estrutura e gerar o APK debug:

    node tests/validate-source.mjs
    gradle assembleDebug

A bateria de jornadas usa Playwright e Chromium:

    npm install --no-save playwright
    npx playwright install chromium
    NODE_PATH=./node_modules node tests/ux-personas.js

A compilação de release é assinada no CI com os segredos de assinatura configurados no repositório. Nenhuma chave de assinatura é armazenada no código-fonte.
"""
(repo / "README.md").write_text(readme, encoding="utf-8")

gitignore = """.gradle/
**/build/
local.properties
*.hprof
*.apk
*.aab
*.jks
*.iml
.idea/
.DS_Store
Thumbs.db
node_modules/
"""
(repo / ".gitignore").write_text(gitignore, encoding="utf-8")

for child in list(repo.iterdir()):
    if child.name in {".git", ".github", ".gitignore", "README.md", "tests"}:
        continue
    if child.is_dir():
        shutil.rmtree(child)
    else:
        child.unlink()

for child in list(source.iterdir()):
    if child.name in {"tools", ".github", "LEIA-ME.txt", "NOTAS-2.8.3.txt", "NOTAS-CALIBRADOR.txt",
                      "TESTAR-2.8.2.txt", "VALIDACAO-VISUAL-E-TECNICA.txt", "app",
                      "logo-rimalab.png", "logo-rimalab.svg", "CATALOGO-2.8.8-VALIDADO.txt"}:
        continue
    dest = repo / child.name
    if child.is_dir():
        shutil.copytree(child, dest, dirs_exist_ok=True)
    else:
        shutil.copy2(child, dest)
shutil.copytree(source / "app", repo / "app", dirs_exist_ok=True)

(repo / "app/src/main/res/drawable/ic_stat_beat.xml").write_text(
    '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" '
    'android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">'
    '<path android:fillColor="#FFFFFF" android:pathData="M4,10h2v8H4zM8,6h2v12H8zM12,3h2v15h-2zM16,8h2v10h-2zM20,11h2v7h-2z"/>'
    '</vector>',
    encoding="utf-8",
)


shutil.rmtree(repo / "app" / "tools", ignore_errors=True)
(repo / "app" / "rimalab.jks").unlink(missing_ok=True)

workflow_dir = repo / ".github" / "workflows"
workflow_dir.mkdir(parents=True, exist_ok=True)
for file in list(workflow_dir.iterdir()):
    if file.name != "build.yml":
        file.unlink()
(repo / "tools").mkdir(exist_ok=True)
(repo / "tools" / "refactor_source.py").unlink(missing_ok=True)

print(f"Refatoração estrutural concluída: {len(styles)} blocos CSS consolidados, "
      f"{len(scripts)} scripts integrados em 2 arquivos, {len(list(repo.rglob('*')))} entradas no projeto.")
