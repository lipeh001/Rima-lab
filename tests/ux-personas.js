#!/usr/bin/env node
"use strict";
// 50 simulated MC personas: seeded-random, exploratory UI journeys across modes, favorites, beats and orientation.
// These are browser simulations using fixtures, not physical devices or live Jamendo audio.
const fs = require("fs"),
  path = require("path"),
  { chromium } = require("playwright"),
  assert = require("assert");
function personaPassed(localErrors) {
  return localErrors.length === 0;
}
function usableControl(visible, enabled) {
  return visible && enabled;
}
assert.strictEqual(personaPassed([]), true);
assert.strictEqual(personaPassed(["simulated pageerror"]), false);
assert.strictEqual(usableControl(true, true), true);
assert.strictEqual(usableControl(false, true), false);
assert.strictEqual(usableControl(true, false), false);
const root = path.resolve(process.argv[2] || ".");
const failDir = path.join(root, "mc-persona-screenshots");
fs.rmSync(failDir, { recursive: true, force: true });
fs.mkdirSync(failDir, { recursive: true });
async function saveFailure(page, bot) {
  const file = path.join(
    failDir,
    "persona-" + String(bot).padStart(2, "0") + "-failure.png",
  );
  try {
    await page.screenshot({ path: file, fullPage: true });
    return file;
  } catch (e) {
    return null;
  }
}
const html = fs.readFileSync(
  path.join(root, "app/src/main/assets/rima-lab.html"),
  "utf8",
);
const errors = [],
  results = [],
  seed = 0x51a7c0de;
let rngState = seed;
const rnd = () => {
  rngState = (rngState * 1664525 + 1013904223) >>> 0;
  return rngState / 4294967296;
};
const shim = String.raw`<script>(()=> {
 const store=new Map();
 Object.defineProperty(window,'localStorage',{configurable:true,value:{
  getItem:k=>store.has(String(k))?store.get(String(k)):null,
  setItem:(k,v)=>store.set(String(k),String(v)),
  removeItem:k=>store.delete(String(k)),
  clear:()=>store.clear()
 }});
 const styleName={'Boom bap':'Boom bap','Trap':'Trap','Drill':'UK Drill'};
 const fixtures=style=>Array.from({length:55},(_,i)=>({
  id:'rima-test-'+style.toLowerCase().replace(/[^a-z]+/g,'-')+'-'+String(i+1).padStart(2,'0'),
  name:styleName[style]+' instrumental beat '+String(i+1).padStart(2,'0'),
  artist_name:'Rima Lab Test Artist '+style+' '+(i+1),
  artist_id:'artist-'+style+'-'+(i+1),
  audio:'https://fixture.invalid/'+encodeURIComponent(style)+'/'+(i+1)+'.mp3',
  shareurl:'https://fixture.invalid/track/'+encodeURIComponent(style)+'/'+(i+1),
  duration:180,
  musicinfo:{vocalinstrumental:'instrumental',tags:{
   genres:['hip hop','rap'],vartags:[style.toLowerCase(),'instrumental','beat'],
   instruments:['drums'],moods:['underground']
  }}
 }));
 function wav(){
  const samples=44100,buffer=new ArrayBuffer(44+samples*2),v=new DataView(buffer);
  const str=(o,s)=>{for(let i=0;i<s.length;i++)v.setUint8(o+i,s.charCodeAt(i))};
  str(0,'RIFF');v.setUint32(4,36+samples*2,true);str(8,'WAVE');str(12,'fmt ');
  v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);
  v.setUint32(24,44100,true);v.setUint32(28,88200,true);v.setUint16(32,2,true);
  v.setUint16(34,16,true);str(36,'data');v.setUint32(40,samples*2,true);
  return buffer;
 }
 const audio=wav(),nativeFetch=window.fetch.bind(window);
 window.fetch=(input,init)=>{
  const url=typeof input==='string'?input:(input&&input.url)||'';
  if(url.startsWith('dl/'))return Promise.resolve(new Response(audio.slice(0),{status:200,headers:{'Content-Type':'audio/wav'}}));
  return nativeFetch(input,init);
 };
 window.RimaNative={
  baixar:(key,source,perm)=>setTimeout(()=>{if(window.__dl)window.__dl(key,'ok',perm)},5),
  apagar:()=>{},lista:()=>'[]',mediaState:()=>{},pedirNotif:()=>{},
  chave:()=>'rima-lab-playwright-fixture-key',
  buscar:(style,url)=>setTimeout(()=>{
   if(window.__jm)window.__jm(style,JSON.stringify({results:fixtures(style)}));
  },0)
 };
})();</script>`;
(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ["--no-sandbox"],
  });
  try {
    for (let bot = 1; bot <= 50; bot++) {
      const wide = rnd() < 0.38,
        viewport = wide
          ? { width: 852, height: 393 }
          : { width: 393, height: 852 };
      const page = await browser.newPage({
        viewport,
        isMobile: !wide,
        hasTouch: true,
      });
      const localErrors = [];
      page.on("pageerror", (e) => localErrors.push(String(e)));
      page.on("console", (msg) => {
        if (
          msg.type() === "error" &&
          !/Failed to load resource|net::ERR_|ERR_INTERNET_DISCONNECTED/i.test(
            msg.text(),
          )
        )
          localErrors.push("console: " + msg.text().slice(0, 400));
      });
      let category = "";
      let modeName = "";
      const personaActions = [];
      try {
        const source = html.replace(
          /<head([^>]*)>/i,
          (_, attrs) => "<head" + attrs + ">" + shim,
        );
        await page.setContent(source, {
          waitUntil: "domcontentloaded",
          timeout: 30000,
        });
        await page.waitForFunction(
          () => {
            const s = document.querySelector("#rima-splash");
            return !s || s.classList.contains("done");
          },
          null,
          { timeout: 15000 },
        );
        const click = async (sel) => {
          const el = page.locator(sel).first();
          await el.waitFor({ state: "visible", timeout: 10000 });
          await el.scrollIntoViewIfNeeded();
          await el.click({ timeout: 10000 });
          await page.waitForTimeout(100);
        };
        await page.waitForSelector("#train-step-1 .go", { timeout: 12000 });
        const modeCards = page.locator("#md .mc");
        const modeCount = await modeCards.count();
        const modeIndex =
          bot <= modeCount
            ? bot - 1
            : Math.floor(rnd() * Math.max(1, modeCount));
        modeName = (await modeCards.nth(modeIndex).innerText())
          .replace(/\\s+/g, " ")
          .trim()
          .slice(0, 90);
        await modeCards.nth(modeIndex).click({ timeout: 10000 });
        await page.waitForTimeout(80);
        personaActions.push("mode:" + modeName);
        await click("#train-step-1 .go");
        await page.waitForFunction(
          () => !document.querySelector("#train-step-2").hidden,
          null,
          { timeout: 8000 },
        );

        // Load and select a deterministic instrumental in one of the three categories.
        category = ["Boom bap", "Trap", "Drill"][Math.floor(rnd() * 3)];
        const chip = page
          .locator("#bp .row .tag.chip")
          .filter({ hasText: category })
          .first();
        await chip.waitFor({ state: "visible", timeout: 10000 });
        await chip.click({ timeout: 10000 });
        await page.waitForFunction(
          () => document.querySelectorAll("#bp .bsl .bi .mc").length > 0,
          null,
          { timeout: 10000 },
        );
        const beatCount = await page.locator("#bp .bsl .bi .mc").count();
        const firstBeat = page
          .locator("#bp .bsl .bi .mc")
          .nth(Math.floor(rnd() * Math.max(1, beatCount)));
        await firstBeat.click({ timeout: 10000 });
        personaActions.push("beat:selected");
        await page.waitForFunction(
          () => !!document.querySelector("#bp .bsl .bi .mc.on"),
          null,
          { timeout: 5000 },
        );
        {
          const fav = page.locator("#bp .rima-v43-toggle").first();
          if (await fav.count()) {
            await fav.click({ timeout: 10000 });
            personaActions.push("favorite:toggle-setup");
          }
        }

        // Start the stage only after a real list selection; verify that it opens.
        await click("#train-step-2 .training-footer .go");
        await page.waitForFunction(
          () => !document.querySelector("#lv").hidden,
          null,
          { timeout: 12000 },
        );
        await page.waitForSelector("#lv #stg", {
          state: "visible",
          timeout: 5000,
        });

        // Change category and beat while the stage is open; verify the selected row.
        const liveCategories = Array.from(
          { length: 1 + Math.floor(rnd() * 4) },
          () => ["Boom bap", "Trap", "Drill"][Math.floor(rnd() * 3)],
        );
        for (const nextCategory of liveCategories) {
          const liveChip = page
            .locator("#bq .row .tag.chip")
            .filter({ hasText: nextCategory })
            .first();
          await liveChip.waitFor({ state: "visible", timeout: 8000 });
          await liveChip.click({ timeout: 10000 });
          await page.waitForFunction(
            () => document.querySelectorAll("#bq .bsl .bi .mc").length > 0,
            null,
            { timeout: 10000 },
          );
          const liveCount = await page.locator("#bq .bsl .bi .mc").count();
          const liveBeat = page
            .locator("#bq .bsl .bi .mc")
            .nth(Math.floor(rnd() * Math.max(1, liveCount)));
          await liveBeat.click({ timeout: 10000 });
          await page.waitForFunction(
            () => !!document.querySelector("#bq .bsl .bi .mc.on"),
            null,
            { timeout: 5000 },
          );
        }
        if (rnd() < 0.45) {
          const fav = page.locator("#bq .rima-v43-toggle").first();
          if (await fav.count()) {
            await fav.click({ timeout: 10000 });
            personaActions.push("favorite:toggle-stage");
          }
        }
        // Rhyme hint, BPM buttons and persistent-player controls are part of the normal workflow.
        const hintToggle = page.locator("#rmt").first();
        if (
          (await hintToggle.count()) &&
          (await hintToggle.isVisible().catch(() => false)) &&
          rnd() < 0.75
        ) {
          await hintToggle.click({ timeout: 5000 });
          personaActions.push("hint:toggle");
        }
        const bpmButtons = page.locator("#lv .card .row.nw .bpa");
        const bpmCount = await bpmButtons.count(),
          usableBpm = [];
        for (let i = 0; i < bpmCount; i++) {
          const button = bpmButtons.nth(i);
          const visible = await button.isVisible().catch(() => false),
            enabled = await button.isEnabled().catch(() => false);
          if (usableControl(visible, enabled)) usableBpm.push(i);
        }
        if (usableBpm.length) {
          const bpmIndex = usableBpm[Math.floor(rnd() * usableBpm.length)];
          await bpmButtons.nth(bpmIndex).click({ timeout: 5000 });
          personaActions.push("bpm:click:" + bpmIndex);
        } else personaActions.push("bpm:unavailable-in-this-mode-or-viewport");
        const playerActions = [
          "#pbar .pw-controls button:nth-child(1)",
          "#pwb",
          "#pbar .pw-controls button:nth-child(3)",
          "#pwsh",
          "#pwrp",
        ];
        for (const selector of playerActions) {
          const control = page.locator(selector).first();
          if (
            (await control.count()) &&
            (await control.isVisible().catch(() => false)) &&
            rnd() < 0.5
          ) {
            await control.click({ timeout: 5000 });
            await page.waitForTimeout(60);
            personaActions.push("player:" + selector);
          }
        }
        // Every persona must complete a real portrait/landscape round trip while the stage is active.
        for (const next of [
          wide ? { width: 393, height: 852 } : { width: 852, height: 393 },
          viewport,
        ]) {
          await page.setViewportSize(next);
          await page.evaluate(() => {
            if (typeof window.rimaV91RefreshLiveLandscape === "function")
              window.rimaV91RefreshLiveLandscape();
          });
          await page.waitForTimeout(650);
          await page.evaluate(
            () =>
              new Promise((resolve) =>
                requestAnimationFrame(() => requestAnimationFrame(resolve)),
              ),
          );
          const geometry = await page.evaluate(() => {
            const stage = document.querySelector("#lv #stg"),
              selector = document.querySelector("#lv>.card:not(.stage)");
            const rect = (el) => {
              if (!el) return null;
              const r = el.getBoundingClientRect();
              return {
                x: r.x,
                y: r.y,
                width: r.width,
                height: r.height,
                right: r.right,
                bottom: r.bottom,
              };
            };
            const a = rect(stage),
              b = rect(selector);
            const overlap = !!(
              a &&
              b &&
              Math.min(a.right, b.right) > Math.max(a.x, b.x) + 2 &&
              Math.min(a.bottom, b.bottom) > Math.max(a.y, b.y) + 2
            );
            return {
              viewport: { width: innerWidth, height: innerHeight },
              stage: a,
              selector: b,
              overlap: overlap,
              bodyClass: document.body.className,
            };
          });
          const stage = page.locator("#lv #stg");
          if (!(await stage.isVisible()))
            throw new Error(
              "APP_DEFECT: Palco ficou invisível após mudança de orientação/viewport. " +
                JSON.stringify(geometry),
            );
          if (
            !geometry.stage ||
            geometry.stage.width < 180 ||
            geometry.stage.height < 120
          )
            throw new Error(
              "APP_DEFECT: Palco perdeu dimensões após mudança de viewport. " +
                JSON.stringify(geometry),
            );
          if (next.width > next.height && geometry.overlap)
            throw new Error(
              "APP_DEFECT: Palco e seletor se sobrepõem em paisagem. " +
                JSON.stringify(geometry),
            );
        }
        personaActions.push("orientation:portrait-landscape-roundtrip");
        // If the Favorites tab exists and contains saved beats, open it and select one as well.
        const favoriteChip = page
          .locator("#bq .row .tag.chip")
          .filter({ hasText: /Favoritos|Favorites/ })
          .first();
        if (
          (await favoriteChip.count()) &&
          (await favoriteChip.isVisible().catch(() => false))
        ) {
          await favoriteChip.click({ timeout: 5000 });
          await page.waitForTimeout(150);
          const favoriteRows = page.locator("#bq .bsl .bi .mc");
          const favoriteCount = await favoriteRows.count();
          if (favoriteCount) {
            await favoriteRows.first().click({ timeout: 5000 });
            await page.waitForFunction(
              () => !!document.querySelector("#bq .bsl .bi .mc.on"),
              null,
              { timeout: 5000 },
            );
          }
        }

        // Exit the live stage and require a visible setup screen immediately,
        // including when the persona is still in landscape and no resize follows Back.
        await click("#lv .bk");
        await page.waitForFunction(
          () => document.querySelector("#lv").hidden,
          null,
          { timeout: 10000 },
        );
        await page.waitForFunction(
          () => {
            const s = document.querySelector("#train-step-2");
            return (
              !!s &&
              !s.hidden &&
              s.getBoundingClientRect().width > 0 &&
              getComputedStyle(s).display !== "none"
            );
          },
          null,
          { timeout: 8000 },
        );
        personaActions.push("navigation:stage-back-restored-step2");
        if (rnd() < 0.6) {
          await click("#train-step-2 .bk");
          await page.waitForFunction(
            () => !document.querySelector("#train-step-1").hidden,
            null,
            { timeout: 8000 },
          );
          personaActions.push("navigation:step2-back-step1");
          await click("#train-step-1 .go");
          await page.waitForFunction(
            () => !document.querySelector("#train-step-2").hidden,
            null,
            { timeout: 8000 },
          );
          personaActions.push("navigation:step1-forward-step2");
        }
        // Explore the other top-level destinations as a real user would.
        // Every tenth persona opens an Aulas lesson and starts the lesson's linked live drill.
        if (bot % 10 === 1) {
          await click('nav button[data-i="1"]');
          await page.waitForFunction(
            () =>
              document.querySelector("#al") &&
              document.querySelector("#al").getBoundingClientRect().width > 0,
            null,
            { timeout: 8000 },
          );
          const lessons = page.locator("#al details");
          const lessonCount = await lessons.count();
          if (!lessonCount) throw new Error("Aulas: lista de aulas vazia.");
          const lessonIndex = Math.floor(rnd() * lessonCount);
          const lesson = lessons.nth(lessonIndex);
          const lessonTitle = (await lesson.locator("summary").innerText())
            .replace(/\\s+/g, " ")
            .trim();
          await lesson.locator("summary").click({ timeout: 5000 });
          await lesson.locator("button").first().click({ timeout: 8000 });
          await page.waitForFunction(
            () => !document.querySelector("#lv").hidden,
            null,
            { timeout: 10000 },
          );
          personaActions.push("lesson:open:" + lessonTitle);
          await click("#lv .bk");
          await page.waitForFunction(
            () =>
              document.querySelector("#lv").hidden &&
              document
                .querySelector('nav button[data-i="1"]')
                .classList.contains("on"),
            null,
            { timeout: 8000 },
          );
          personaActions.push("lesson:drill-returned-to-aulas");
          await click('nav button[data-i="0"]');
          await page.waitForFunction(
            () => !document.querySelector("#train-step-2").hidden,
            null,
            { timeout: 8000 },
          );
        }
        // Other personas enter both battle setup paths and exercise the start/back cycle.
        if (bot % 10 === 2 || bot % 10 === 3) {
          await click('nav button[data-i="2"]');
          await page.waitForFunction(
            () =>
              document.querySelector("#bt") &&
              document.querySelector("#bt").textContent.includes("Batalha"),
            null,
            { timeout: 8000 },
          );
          const battleOptions = page.locator("#bt .mc");
          if ((await battleOptions.count()) < 2)
            throw new Error(
              "Batalha: opções Contra o app/Com um amigo ausentes.",
            );
          const battleKind = bot % 10 === 2 ? "solo" : "friend";
          await battleOptions
            .nth(battleKind === "solo" ? 0 : 1)
            .click({ timeout: 8000 });
          await page.waitForTimeout(100);
          if (battleKind === "solo") {
            await click("#bt .go");
            await page.waitForSelector("#bt .stage", {
              state: "visible",
              timeout: 8000,
            });
            personaActions.push("battle:solo-started");
            await click("#bt .bk");
            await page.waitForSelector("#bt .go", {
              state: "visible",
              timeout: 8000,
            });
            personaActions.push("battle:solo-back-to-setup");
            await click("#bt .bk");
          } else {
            await page.locator("#n1").fill("MC Aurora");
            await page.locator("#n2").fill("MC Rima");
            await click("#bt .go");
            await page.waitForSelector("#bt .stage", {
              state: "visible",
              timeout: 8000,
            });
            personaActions.push("battle:friend-stage-opened");
            const valendo = page
              .locator("#bt .stage button")
              .filter({ hasText: "Valendo" })
              .first();
            if (await valendo.count()) {
              await valendo.click({ timeout: 5000 });
              personaActions.push("battle:round-started");
            }
            await click("#bt .bk");
            await page.waitForSelector("#n1", {
              state: "visible",
              timeout: 8000,
            });
            personaActions.push("battle:friend-back-to-setup");
            await click("#bt .bk");
          }
          await click('nav button[data-i="0"]');
          await page.waitForFunction(
            () => !document.querySelector("#train-step-2").hidden,
            null,
            { timeout: 8000 },
          );
          personaActions.push("navigation:return-to-treino");
        }
        const personaOk = personaPassed(localErrors);
        let screenshot = null;
        if (!personaOk) {
          screenshot = await saveFailure(page, bot);
          errors.push({
            bot,
            errors: localErrors,
            stack: null,
            lastAction: personaActions[personaActions.length - 1] || null,
            screenshot,
            failureType: "app-javascript",
          });
        }
        results.push({
          bot,
          viewport: wide ? "landscape" : "portrait",
          category,
          mode: modeName,
          actions: personaActions,
          selected: true,
          stageOpened: true,
          errors: localErrors.length,
          ok: personaOk,
          screenshot,
        });
        if (personaOk)
          console.log(
            "PERSONA_OK " +
              bot +
              "/50 " +
              JSON.stringify({
                viewport: wide ? "landscape" : "portrait",
                mode: modeName,
                category,
                actions: personaActions,
              }),
          );
        else
          console.error(
            "PERSONA_FAIL " +
              JSON.stringify({
                bot,
                viewport: wide ? "landscape" : "portrait",
                category,
                error: localErrors,
                lastAction: personaActions[personaActions.length - 1] || null,
                screenshot,
                actions: personaActions,
              }),
          );
      } catch (e) {
        const message = String((e && e.message) || e);
        const stack = String((e && e.stack) || e);
        const lastAction = personaActions[personaActions.length - 1] || null;
        const screenshot = await saveFailure(page, bot);
        const failureType = message.startsWith("APP_DEFECT:")
          ? "app-defect"
          : "test-harness";
        errors.push({
          bot,
          viewport: wide ? "landscape" : "portrait",
          category,
          mode: modeName,
          error: message,
          stack,
          lastAction,
          screenshot,
          actions: personaActions,
          failureType,
        });
        results.push({
          bot,
          viewport: wide ? "landscape" : "portrait",
          category,
          mode: modeName,
          actions: personaActions,
          error: message,
          stack,
          lastAction,
          screenshot,
          failureType,
          ok: false,
        });
        console.error(
          "PERSONA_FAIL " +
            JSON.stringify({
              bot,
              viewport: wide ? "landscape" : "portrait",
              category,
              mode: modeName,
              error: message,
              stack,
              lastAction,
              screenshot,
              actions: personaActions,
            }),
        );
      } finally {
        await page.close().catch(() => {});
      }
    }
  } finally {
    await browser.close();
  }
  if (results.length !== 50)
    errors.push({
      run: "coverage",
      message: "Não foram concluídas as 50 personas.",
    });
  const report = {
    seed,
    createdAt: new Date().toISOString(),
    attempted: results.length,
    passed: results.filter((x) => x.ok === true).length,
    failed: results.filter((x) => x.ok === false).length,
    appFailureCount: errors.filter(
      (x) =>
        x.failureType === "app-defect" || x.failureType === "app-javascript",
    ).length,
    testHarnessFailureCount: errors.filter(
      (x) => x.failureType === "test-harness",
    ).length,
    coverage: {
      orientationRoundTrip: results.filter((x) =>
        x.actions.includes("orientation:portrait-landscape-roundtrip"),
      ).length,
    },
    errors,
    personas: results,
  };
  fs.writeFileSync(
    path.join(root, "mc-persona-report.json"),
    JSON.stringify(report, null, 2),
  );
  console.log(
    "MC_PERSONA_REPORT_WRITTEN " + path.join(root, "mc-persona-report.json"),
  );
  console.log(
    "50 MC SIMULATION RESULTS seed=" + seed + " : " + JSON.stringify(results),
  );
  if (
    report.attempted !== 50 ||
    report.passed !== 50 ||
    report.failed !== 0 ||
    report.coverage.orientationRoundTrip !== 50
  ) {
    console.error(
      "MC_PERSONA_COVERAGE_FAILED: " +
        JSON.stringify({
          attempted: report.attempted,
          passed: report.passed,
          failed: report.failed,
          coverage: report.coverage,
        }),
    );
    process.exit(1);
  }
  if (errors.length) {
    console.error("BOT FAILURES: " + JSON.stringify(errors));
    process.exit(1);
  }
  console.log(
    "50 persona sessions executed with per-persona error isolation; report distinguishes passing and failing journeys across modes, selection, favorites, hints, BPM, player, orientation transitions and navigation.",
  );
})().catch((e) => {
  const message = String((e && e.stack) || e);
  errors.push({ run: "fatal", message });
  if (results.length !== 50 && !errors.some((x) => x.run === "coverage"))
    errors.push({
      run: "coverage",
      message: "Não foram concluídas as 50 personas.",
    });
  const report = {
    seed,
    createdAt: new Date().toISOString(),
    attempted: results.length,
    passed: results.filter((x) => x.ok === true).length,
    failed: results.filter((x) => x.ok === false).length,
    appFailureCount: errors.filter(
      (x) =>
        x.failureType === "app-defect" || x.failureType === "app-javascript",
    ).length,
    testHarnessFailureCount: errors.filter(
      (x) => x.failureType === "test-harness",
    ).length,
    coverage: {
      orientationRoundTrip: results.filter((x) =>
        x.actions.includes("orientation:portrait-landscape-roundtrip"),
      ).length,
    },
    errors,
    personas: results,
  };
  try {
    fs.writeFileSync(
      path.join(root, "mc-persona-report.json"),
      JSON.stringify(report, null, 2),
    );
    console.log(
      "MC_PERSONA_REPORT_WRITTEN " + path.join(root, "mc-persona-report.json"),
    );
  } catch (writeError) {
    console.error("REPORT_WRITE_FAILED", String(writeError));
  }
  console.error("50 MC SIMULATION ABORTED:", message);
  process.exit(1);
});
