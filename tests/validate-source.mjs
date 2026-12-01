import fs from "node:fs";

const htmlPath = "app/src/main/assets/rima-lab.html";
const html = fs.readFileSync(htmlPath, "utf8");
const gradle = fs.readFileSync("app/build.gradle", "utf8");
const manifest = fs.readFileSync("app/src/main/AndroidManifest.xml", "utf8");
const checks = [
  [html.includes("rimalab-v96-stable-word-fit"), "HTML contém a base V96"],
  [
    !html.includes("rimalab-stage-wrap-responsive-fit-v97"),
    "HTML não contém o patch V97",
  ],
  [html.includes("rimaV91RefreshLiveLandscape"), "Rotação V91 preservada"],
  [
    html.includes("RIMA_CATALOG_SEED_V8"),
    "Catálogo principal integrado no HTML",
  ],
  [
    html.includes("boom-bap-extra.json"),
    "Catálogo extra continua referenciado",
  ],
  [!html.includes("catalog-seed.json"), "Não há dependência do seed duplicado"],
  [gradle.includes("versionCode 107"), "versionCode 107"],
  [gradle.includes("versionName '3.6.5'"), "versionName 3.6.5"],
  [
    !gradle.includes("signingConfigs"),
    "Sem chave de assinatura local no Gradle",
  ],
  [
    manifest.includes('android:name=".MainActivity"') &&
      manifest.includes('android:name=".MusicService"'),
    "Manifest preserva Activity e serviço de mídia",
  ],
  [
    fs.existsSync("app/src/main/assets/beats/boom-bap-extra.json"),
    "Arquivo de beats extras presente",
  ],
  [
    !fs.existsSync("app/src/main/assets/beats/catalog-seed.json"),
    "Seed duplicado removido do APK",
  ],
  [!fs.existsSync("app/rimalab.jks"), "Keystore local removida do projeto"],
];

for (const [passed, label] of checks) {
  console.log((passed ? "OK: " : "FAIL: ") + label);
  if (!passed) process.exitCode = 1;
}
