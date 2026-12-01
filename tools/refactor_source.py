#!/usr/bin/env python3
from pathlib import Path
import re
import shutil
import sys

repo = Path(sys.argv[1]).resolve()
source = Path(sys.argv[2]).resolve()
persona_source = Path(sys.argv[3]).resolve()
html_path = source / "app/src/main/assets/rima-lab.html"
html = html_path.read_text(encoding="utf-8")

styles = re.findall(r"<style\b[^>]*>.*?</style\s*>", html, flags=re.I | re.S)
scripts = re.findall(r"<script\b[^>]*>.*?</script\s*>", html, flags=re.I | re.S)

if len(styles) != 82 or len(scripts) != 41:
    raise SystemExit(f"Fonte base inesperada: {len(styles)} blocos CSS e {len(scripts)} blocos JS")
if "rimalab-v96-stable-word-fit" not in html:
    raise SystemExit("A fonte V96 aprovada não foi encontrada")
if "rimalab-stage-wrap-responsive-fit-v97" in html:
    raise SystemExit("A fonte contém V97; a refatoração deve partir do estado pré-V97")
if "rimaV91RefreshLiveLandscape" not in html:
    raise SystemExit("O runtime de rotação V91 não está presente")
if "RIMA_CATALOG_SEED_V8=" not in html:
    raise SystemExit("O catálogo validado não está integrado ao HTML")
if "catalog-seed.json" in html:
    raise SystemExit("O HTML ainda depende do arquivo externo duplicado de catálogo")
if "boom-bap-extra.json" not in html:
    raise SystemExit("O catálogo extra de Boom bap não está referenciado")

if repo.exists():
    for child in list(repo.iterdir()):
        if child.name in {".git", ".github", "tools"}:
            continue
        if child.is_symlink() or child.is_file():
            child.unlink()
        elif child.is_dir():
            shutil.rmtree(child)

for child in list(source.iterdir()):
    if child.name in {
        ".github", "tools", "app", "LEIA-ME.txt", "NOTAS-2.8.3.txt",
        "NOTAS-CALIBRADOR.txt", "TESTAR-2.8.2.txt",
        "VALIDACAO-VISUAL-E-TECNICA.txt",
        "CATALOGO-2.8.8-VALIDADO.txt", "CATALOGO-2.9.0-VALIDADO.txt",
        ".gitignore"
    }:
        continue
    dest = repo / child.name
    if child.is_dir():
        shutil.copytree(child, dest, dirs_exist_ok=True)
    else:
        shutil.copy2(child, dest)

shutil.copytree(source / "app", repo / "app", dirs_exist_ok=True)
(repo / "app/rimalab.jks").unlink(missing_ok=True)
(repo / "app/src/main/assets/beats/catalog-seed.json").unlink(missing_ok=True)
shutil.rmtree(repo / "app/tools", ignore_errors=True)

gradle = repo / "app/build.gradle"
build = gradle.read_text(encoding="utf-8")
build = re.sub(r"\bversionCode\s+\d+", "versionCode 107", build, count=1)
build = re.sub(r"\bversionName\s+['\"][^'\"]+['\"]", "versionName '3.6.5'", build, count=1)
build = re.sub(
    r"\s*signingConfigs\s*\{\s*debug\s*\{.*?\}\s*\}",
    "\n",
    build,
    count=1,
    flags=re.S,
)
if "versionCode 107" not in build or "versionName '3.6.5'" not in build:
    raise SystemExit("A versão Gradle final não corresponde a 3.6.5/code107")
if "signingConfigs" in build:
    raise SystemExit("A chave de assinatura local ainda está referenciada")
gradle.write_text(build, encoding="utf-8")

activity = (repo / "app/src/main/java/app/rimalab/MainActivity.java").read_text(encoding="utf-8")
service = (repo / "app/src/main/java/app/rimalab/MusicService.java").read_text(encoding="utf-8")
if "mediaState(int st, String title, double duration, double position)" not in activity:
    raise SystemExit("A ponte nativa do player não contém posição/duração")
if "MediaSession" not in service:
    raise SystemExit("A sessão nativa do player não foi integrada")

(repo / ".gitignore").write_text(
    ".gradle/\n**/build/\nlocal.properties\n*.hprof\n*.apk\n*.aab\n*.jks\n*.iml\n.idea/\n.DS_Store\nThumbs.db\nnode_modules/\nout/\n",
    encoding="utf-8",
)

(repo / "tests").mkdir(exist_ok=True)
shutil.copy2(persona_source, repo / "tests/ux-personas.js")

validate = """import fs from 'node:fs';

const htmlPath = 'app/src/main/assets/rima-lab.html';
const html = fs.readFileSync(htmlPath, 'utf8');
const gradle = fs.readFileSync('app/build.gradle', 'utf8');
const manifest = fs.readFileSync('app/src/main/AndroidManifest.xml', 'utf8');
const checks = [
  [html.includes('rimalab-v96-stable-word-fit'), 'HTML contém a base V96'],
  [!html.includes('rimalab-stage-wrap-responsive-fit-v97'), 'HTML não contém o patch V97'],
  [html.includes('rimaV91RefreshLiveLandscape'), 'Rotação V91 preservada'],
  [html.includes('RIMA_CATALOG_SEED_V8='), 'Catálogo principal integrado no HTML'],
  [html.includes('boom-bap-extra.json'), 'Catálogo extra continua referenciado'],
  [!html.includes('catalog-seed.json'), 'Não há dependência do seed duplicado'],
  [gradle.includes('versionCode 107'), 'versionCode 107'],
  [gradle.includes("versionName '3.6.5'"), 'versionName 3.6.5'],
  [!gradle.includes('signingConfigs'), 'Sem chave de assinatura local no Gradle'],
  [manifest.includes('android:name=".MainActivity"') && manifest.includes('android:name=".MusicService"'), 'Manifest preserva Activity e serviço de mídia'],
  [fs.existsSync('app/src/main/assets/beats/boom-bap-extra.json'), 'Arquivo de beats extras presente'],
  [!fs.existsSync('app/src/main/assets/beats/catalog-seed.json'), 'Seed duplicado removido do APK'],
  [!fs.existsSync('app/rimalab.jks'), 'Keystore local removida do projeto'],
];

for (const [passed, label] of checks) {
  console.log((passed ? 'OK: ' : 'FAIL: ') + label);
  if (!passed) process.exitCode = 1;
}
"""
(repo / "tests/validate-source.mjs").write_text(validate, encoding="utf-8")

readme = """# Rima Lab

Aplicativo Android para treino de freestyle, com biblioteca de instrumentais, favoritos, player persistente, calibração de áudio e palco responsivo.

## Projeto

O aplicativo Android fica em app/. A interface e a lógica web do WebView permanecem no asset app/src/main/assets/rima-lab.html, mantendo a ordem original de estilos e scripts. O código nativo Android fica em app/src/main/java/app/rimalab/.

Os ajustes que antes eram aplicados por uma longa sequência de scripts de build já estão incorporados na fonte. O projeto mantém a versão 3.6.5, versionCode 107, e o catálogo principal fica integrado ao HTML. Os instrumentais adicionais continuam em app/src/main/assets/beats/.

## Compilar

Requer JDK 17, Android SDK e Gradle 8.7.

    ./gradlew assembleDebug

## Testes

Validação de estrutura e versão:

    node tests/validate-source.mjs

Simulação de 50 jornadas com Playwright:

    npm install --no-save playwright
    npx playwright install chromium
    NODE_PATH=./node_modules node tests/ux-personas.js

A assinatura de produção deve ser configurada no ambiente de compilação. O repositório não contém keystore ou senha de assinatura.
"""
(repo / "README.md").write_text(readme, encoding="utf-8")

print(
    f"Fonte consolidada: {len(styles)} blocos de estilo e {len(scripts)} scripts preservados no HTML; "
    "patches V96 integrados, sem V97."
)
