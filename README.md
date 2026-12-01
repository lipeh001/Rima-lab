# Rima Lab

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
