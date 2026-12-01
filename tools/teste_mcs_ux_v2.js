#!/usr/bin/env node
'use strict';

// Rima Lab UX Audit V2: 50 isolated, deterministic browser personas.
// Every persona exercises training, catalog selection, favorites, downloads,
// offline playback, category/favorites queues, shuffle/repeat, player controls,
// rhyme hints, viewport changes, Aulas, and both Batalha flows.
// Browser bridge/audio are fixtures: this is not a physical Android-device test.

const fs = require('fs');
const path = require('path');
const assert = require('assert');
const { chromium } = require('playwright');

const root = path.resolve(process.argv[2] || '.');
const htmlPath = path.join(root, 'app/src/main/assets/rima-lab.html');
const seedPath = path.join(root, 'app/src/main/assets/beats/catalog-seed.json');
const screenshotDir = path.join(root, 'mc-ux-v2-screenshots');
const reportPath = path.join(root, 'mc-ux-v2-report.json');
const SEED = 0x2a7f19c3;
const CATEGORIES = ['Boom bap', 'Trap', 'Drill'];
const FAV_KEY = 'rimalab_favorites_v29';

if (!fs.existsSync(htmlPath)) throw new Error('UX V2: HTML gerado não encontrado: ' + htmlPath);
if (!fs.existsSync(seedPath)) throw new Error('UX V2: catálogo validado não encontrado: ' + seedPath);

const html = fs.readFileSync(htmlPath, 'utf8');
const catalogFile = JSON.parse(fs.readFileSync(seedPath, 'utf8'));
const catalogs = catalogFile.catalogs || catalogFile;
for (const category of CATEGORIES) {
  if (!Array.isArray(catalogs[category]) || catalogs[category].length < 3) {
    throw new Error('UX V2: catálogo insuficiente para ' + category);
  }
}

fs.rmSync(screenshotDir, { recursive: true, force: true });
fs.mkdirSync(screenshotDir, { recursive: true });

let rngState = SEED >>> 0;
function rnd() {
  rngState = (Math.imul(rngState, 1664525) + 1013904223) >>> 0;
  return rngState / 4294967296;
}
function cleanText(v) {
  return String(v || '').replace(/\s+/g, ' ').trim();
}
function normalizeTitle(v) {
  return String(v || '').normalize('NFKC').replace(/\s+/g, ' ').trim().toLocaleLowerCase('pt-BR');
}
function visualFailure(message, snapshot) {
  const error = new Error('APP_DEFECT:VISUAL: ' + message);
  error.auditCategory = 'visual';
  error.visualSnapshot = snapshot || null;
  error.visualDefects = [message];
  return error;
}
function safeName(v) {
  return String(v || 'persona').replace(/[^a-z0-9_-]+/gi, '-').toLowerCase();
}
function assertOk(condition, message) {
  if (!condition) throw new Error(message);
}
async function waitVisible(page, selector, label, timeout) {
  const loc = page.locator(selector).first();
  await loc.waitFor({ state: 'visible', timeout: timeout || 9000 });
  return loc;
}
async function click(page, selector, actions, label, timeout) {
  const loc = await waitVisible(page, selector, label || selector, timeout);
  await loc.scrollIntoViewIfNeeded();
  await loc.click({ timeout: timeout || 9000 });
  if (actions) actions.push({ action: label || selector, result: 'clicked' });
  await page.waitForTimeout(70);
  return loc;
}
async function waitFor(page, fn, arg, label, timeout) {
  await page.waitForFunction(fn, arg, { timeout: timeout || 9000 });
  return label || 'condition';
}
async function settleLayout(page) {
  await page.evaluate(() => {
    if (typeof window.rimaV91RefreshLiveLandscape === 'function') window.rimaV91RefreshLiveLandscape();
  });
  await page.waitForTimeout(650);
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}
function makeWave() {
  // Keep the fixture long enough for the app's two-beat pre-roll and player seeks.
  const samples = 44100 * 120;
  const buffer = new ArrayBuffer(44 + samples * 2);
  const view = new DataView(buffer);
  const str = (offset, value) => {
    for (let i = 0; i < value.length; i++) view.setUint8(offset + i, value.charCodeAt(i));
  };
  str(0, 'RIFF');
  view.setUint32(4, 36 + samples * 2, true);
  str(8, 'WAVE');
  str(12, 'fmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, 44100, true);
  view.setUint32(28, 88200, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  str(36, 'data');
  view.setUint32(40, samples * 2, true);
  return Buffer.from(buffer);
}
const wave = makeWave();
const fixtureBootstrap = [
  '(function(){',
  'const store = new Map();',
  'const catalog = ' + JSON.stringify(catalogs) + ';',
  'store.set("jmraw7", JSON.stringify(catalog));',
  '["Boom bap","Trap","Drill"].forEach(function(s){store.set("jmraw7_at_"+s,String(Date.now()));});',
  'Object.defineProperty(window,"localStorage",{configurable:true,value:{',
  'getItem:function(k){return store.has(String(k))?store.get(String(k)):null;},',
  'setItem:function(k,v){store.set(String(k),String(v));},',
  'removeItem:function(k){store.delete(String(k));},',
  'clear:function(){store.clear();},',
  'key:function(i){return Array.from(store.keys())[i]||null;},',
  'get length(){return store.size;}',
  '}});',
  'window.__auditNative={downloads:[],localReads:[],mediaStates:[],searchCalls:[],failAudioKeys:[]};',
  'function makeWav(){const n=44100*120,b=new ArrayBuffer(44+n*2),v=new DataView(b),s=(o,t)=>{for(let i=0;i<t.length;i++)v.setUint8(o+i,t.charCodeAt(i));};s(0,"RIFF");v.setUint32(4,36+n*2,true);s(8,"WAVE");s(12,"fmt ");v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,44100,true);v.setUint32(28,88200,true);v.setUint16(32,2,true);v.setUint16(34,16,true);s(36,"data");v.setUint32(40,n*2,true);return b;}',
  'const audio=makeWav();',
  'const originalFetch=window.fetch.bind(window);',
  'window.fetch=function(input,init){const url=typeof input==="string"?input:(input&&input.url)||"";if(url.indexOf("dl/")===0||url.indexOf("/dl/")>=0){window.__auditNative.localReads.push({url:url,at:performance.now()});const part=url.split("/").pop().split("?")[0],raw=part.endsWith(".mp3")?decodeURIComponent(part.slice(0,-4)):"",key=raw?(raw.startsWith("jm-")?raw:"jm-"+raw):"";const broken=window.__auditNative.failAudioKeys.includes(key);return Promise.resolve(new Response(broken?new ArrayBuffer(64):audio.slice(0),{status:200,headers:{"Content-Type":"audio/wav"}}));}if(navigator.onLine===false)return Promise.reject(new TypeError("offline fixture: request de rede bloqueada"));return originalFetch(input,init);};',
  'window.RimaNative={',
  'chave:function(){return "rimalab-ux-v2-fixture-key";},',
  'buscar:function(style,url){window.__auditNative.searchCalls.push({style:style,url:url});setTimeout(function(){if(window.__jm)window.__jm(style,JSON.stringify({results:[]}));},0);},',
  'baixar:function(key,source,permission){const started=performance.now();window.__auditNative.downloads.push({key:String(key),source:String(source||""),permission:permission,startedAt:started});setTimeout(function(){if(window.__dl)window.__dl(String(key),window.__auditNative.failAudioKeys.includes(String(key))?"erro":"ok",permission);const item=window.__auditNative.downloads[window.__auditNative.downloads.length-1];if(item&&item.key===String(key))item.completedAt=performance.now();},180);},',
  'apagar:function(key){window.__auditNative.deleted=window.__auditNative.deleted||[];window.__auditNative.deleted.push(String(key));},',
  'lista:function(){return "[]";},',
  'mediaState:function(state,title,duration,current){window.__auditNative.mediaStates.push({state:state,title:title,duration:duration,current:current,at:performance.now()});},',
  'pedirNotif:function(){}',
  '};',
  '})();'
].join('\n');
const shim = '<script>' + fixtureBootstrap + '</script>';
const source = html.replace(/<head([^>]*)>/i, function(match, attrs) {
  return '<head' + attrs + '>' + shim;
});

async function inspectVisual(page, label) {
  const result = await page.evaluate((name) => {
    const visible = (el) => {
      if (!el) return false;
      const s = getComputedStyle(el), r = el.getBoundingClientRect();
      return s.display !== 'none' && s.visibility !== 'hidden' && Number(s.opacity) !== 0 && r.width > 0 && r.height > 0;
    };
    const rect = (el) => {
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: Math.round(r.x * 10) / 10, y: Math.round(r.y * 10) / 10, width: Math.round(r.width * 10) / 10, height: Math.round(r.height * 10) / 10, right: Math.round(r.right * 10) / 10, bottom: Math.round(r.bottom * 10) / 10 };
    };
    const stage = document.querySelector('#lv:not([hidden]) #stg') || document.querySelector('#bt .stage');
    const player = document.querySelector('#pbar');
    const playerVisible = visible(player);
    const controls = player ? Array.from(player.querySelectorAll('button')).filter(visible) : [];
    const outsidePlayer = controls.map(rect).filter(r => r && (r.x < -1 || r.right > innerWidth + 1 || r.y < -1 || r.bottom > innerHeight + 1));
    const controlOverlaps = [];
    for (let i = 0; i < controls.length; i++) {
      for (let j = i + 1; j < controls.length; j++) {
        const a = controls[i].getBoundingClientRect(), b = controls[j].getBoundingClientRect();
        const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (w > 2 && h > 2) controlOverlaps.push({ a: controls[i].getAttribute('aria-label') || controls[i].id || controls[i].textContent, b: controls[j].getAttribute('aria-label') || controls[j].id || controls[j].textContent, overlap: Math.round(w * h) });
      }
    }
    const favorites = Array.from(document.querySelectorAll('.rima-v43-fav-row')).filter(visible);
    const favoriteOverflow = favorites.map(rect).filter(r => r && (r.x < -1 || r.right > innerWidth + 1));
    const catalogRows = Array.from(document.querySelectorAll('#bp .bsl .bi')).filter(visible);
    const catalogRowsOutsideViewport = catalogRows.map(rect).filter(r => r && (r.x < -1 || r.right > innerWidth + 1));
    const catalogRowsTooNarrow = catalogRows.map(rect).filter(r => r && r.width < Math.min(280, innerWidth - 16));
    const word = stage && stage.querySelector('#cb');
    const hints = stage && stage.querySelector('#rm');
    const hintsStyle = hints ? getComputedStyle(hints) : null;
    const hintChildren = hints ? Array.from(hints.children) : [];
    const hintChildRects = hintChildren.map(rect);
    const hintVisible = visible(hints);
    const playerTitle = player && player.querySelector('#pwn');
    const titleStyle = playerTitle ? getComputedStyle(playerTitle) : null;
    const nav = document.querySelector('nav');
    const navRect = visible(nav) ? rect(nav) : null;
    const stageRect = visible(stage) ? rect(stage) : null;
    const selector = document.querySelector('#lv:not([hidden]) > .card:not(.stage)');
    const selectorRect = visible(selector) ? rect(selector) : null;
    const stageSelectorOverlap = !!(stageRect && selectorRect && Math.min(stageRect.right, selectorRect.right) > Math.max(stageRect.x, selectorRect.x) + 2 && Math.min(stageRect.bottom, selectorRect.bottom) > Math.max(stageRect.y, selectorRect.y) + 2);
    const wordRect = visible(word) ? rect(word) : null;
    const wordContent = word && word.firstElementChild;
    const wordContentStyle = wordContent ? getComputedStyle(wordContent) : null;
    const wordContentDiagnostics = wordContent ? {
      tag: wordContent.tagName,
      className: String(wordContent.className || ''),
      rect: visible(wordContent) ? rect(wordContent) : null,
      clientWidth: wordContent.clientWidth,
      scrollWidth: wordContent.scrollWidth,
      fontSize: wordContentStyle ? wordContentStyle.fontSize : '',
      whiteSpace: wordContentStyle ? wordContentStyle.whiteSpace : '',
      overflowWrap: wordContentStyle ? wordContentStyle.overflowWrap : '',
      wordBreak: wordContentStyle ? wordContentStyle.wordBreak : '',
      display: wordContentStyle ? wordContentStyle.display : '',
      text: String(wordContent.innerText || wordContent.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 240)
    } : null;
    const wordText = word ? String(word.innerText || word.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 240) : '';
    const playerRect = playerVisible ? rect(player) : null;
    const wordOverflow = !!(visible(word) && word.scrollWidth > word.clientWidth + 2);
    const stagePlayerOverlap = !!(stageRect && playerRect && stageRect.bottom > playerRect.y + 2);
    const playerNavOverlap = !!(playerRect && navRect && playerRect.bottom > navRect.y + 2);
    return {
      label: name,
      viewport: { width: innerWidth, height: innerHeight },
      document: { clientWidth: document.documentElement.clientWidth, scrollWidth: document.documentElement.scrollWidth, bodyScrollWidth: document.body.scrollWidth },
      horizontalOverflow: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth,
      stage: stageRect,
      selector: selectorRect,
      stageSelectorOverlap: stageSelectorOverlap,
      word: wordRect,
      wordText: wordText,
      wordContent: wordContentDiagnostics,
      hints: hints ? rect(hints) : null,
      hintsVisible: hintVisible,
      hintChildCount: hintChildren.length,
      hintChildRects: hintChildRects,
      hintDisplay: hintsStyle ? hintsStyle.display : '',
      hintVisibility: hintsStyle ? hintsStyle.visibility : '',
      hintOpacity: hintsStyle ? hintsStyle.opacity : '',
      player: playerRect,
      nav: navRect,
      playerVisible: playerVisible,
      wordOverflow: wordOverflow,
      wordScrollWidth: word ? word.scrollWidth : null,
      wordClientWidth: word ? word.clientWidth : null,
      wordWrapClass: word ? String(word.className || '') : '',
      wordFontSize: word ? getComputedStyle(word).fontSize : '',
      wordWhiteSpace: word ? getComputedStyle(word).whiteSpace : '',
      stagePlayerOverlap: stagePlayerOverlap,
      playerNavOverlap: playerNavOverlap,
      playerTitle: playerTitle ? String(playerTitle.textContent || '').replace(/\s+/g, ' ').trim() : '',
      playerTitleClipped: !!(playerTitle && playerTitle.scrollWidth > playerTitle.clientWidth + 2),
      playerTitleTextOverflow: titleStyle ? titleStyle.textOverflow : '',
      playerControls: controls.length,
      playerControlsOutsideViewport: outsidePlayer,
      playerControlOverlaps: controlOverlaps,
      visibleFavoriteRows: favorites.length,
      favoriteRowsOutsideViewport: favoriteOverflow,
      visibleCatalogRows: catalogRows.length,
      catalogRowsOutsideViewport: catalogRowsOutsideViewport,
      catalogRowsTooNarrow: catalogRowsTooNarrow,
      visibleButtons: Array.from(document.querySelectorAll('button')).filter(visible).length
    };
  }, label);
  const defects = [];
  if (result.horizontalOverflow > 2) defects.push('overflow horizontal de ' + result.horizontalOverflow + 'px');
  if (result.stage && (result.stage.width < 180 || result.stage.height < 120)) defects.push('palco com dimensões insuficientes');
  if (result.stage && (result.stage.x < -1 || result.stage.right > result.viewport.width + 2)) defects.push('palco cortado horizontalmente');
  if (result.word && result.wordOverflow) defects.push('palavra principal transbordando sua área');
  if (result.stageSelectorOverlap) defects.push('palco sobrepondo selector de beats');
  if (result.playerVisible) {
    if (result.player.width < Math.min(250, result.viewport.width - 16)) defects.push('player estreito demais');
    if (result.player.x < -1 || result.player.right > result.viewport.width + 2) defects.push('player fora da viewport');
    if (result.playerControlsOutsideViewport.length) defects.push('controles do player fora da viewport');
    if (result.playerControlOverlaps.length) defects.push('controles do player sobrepostos');
    if (result.stagePlayerOverlap) defects.push('player sobrepondo a área do palco');
    if (result.playerNavOverlap) defects.push('player sobrepondo a navegação inferior');
  }
  if (result.favoriteRowsOutsideViewport.length) defects.push('linhas de Favoritos cortadas');
  if (result.catalogRowsOutsideViewport.length) defects.push('linhas do catálogo cortadas horizontalmente');
  if (result.catalogRowsTooNarrow.length) defects.push('cartões do catálogo estreitos demais para leitura');
  result.visualDefects = defects;
  if (defects.length) throw visualFailure(label + ': ' + defects.join('; '), result);
  return result;
}
async function capture(page, bot, suffix, result) {
  const file = path.join(screenshotDir, 'persona-' + String(bot).padStart(2, '0') + '-' + suffix + '.png');
  await page.screenshot({ path: file, animations: 'disabled', fullPage: false });
  result.screenshots.push(path.basename(file));
}
async function checkFavoriteStore(page, key, shouldExist, label) {
  await page.waitForFunction(({ key, shouldExist }) => {
    let items = [];
    try { items = JSON.parse(localStorage.getItem('rimalab_favorites_v29') || '[]'); } catch (_) {}
    return Array.isArray(items) && items.includes(key) === shouldExist;
  }, { key: key, shouldExist: shouldExist }, { timeout: 6000 });
  return label;
}
async function selectTrack(page, rootSelector, index, actions, label, visual, errors, screenshots, bot, expectedCategory) {
  const row = page.locator(rootSelector + ' .bsl .bi').nth(index);
  await row.waitFor({ state: 'visible', timeout: 8000 });
  const button = row.locator('.mc').first();
  const title = cleanText(await button.locator('b').textContent());
  await button.scrollIntoViewIfNeeded();
  await button.click({ timeout: 8000 });
  try {
    await page.waitForFunction(({ root, index, expected, category }) => {
      const rows = Array.from(document.querySelectorAll(root + ' .bsl .bi'));
      const selectedRow = rows[index];
      const button = selectedRow && selectedRow.querySelector('.mc');
      const state = window.ZS;
      const normalize = value => String(value || '').replace(/\s+/g, ' ').trim();
      return !!button && !!state && state.k === 'lib' && state.i === index &&
        state.s === category && normalize(state.name) === expected;
    }, { root: rootSelector, index: index, expected: title, category: expectedCategory }, { timeout: 8000 });
  } catch (stateError) {
    const diagnostic = await page.evaluate(({ root, index }) => {
      const rows = Array.from(document.querySelectorAll(root + ' .bsl .bi'));
      const button = rows[index] && rows[index].querySelector('.mc');
      const state = window.ZS || {};
      return {
        rowCount: rows.length, targetIndex: index,
        targetText: button ? String(button.querySelector('b')?.textContent || button.textContent || '').replace(/\\s+/g, ' ').trim() : null,
        targetClasses: button ? button.className : null,
        selectedState: { k: state.k, i: state.i, s: state.s, name: state.name, key: state.key }
      };
    }, { root: rootSelector, index: index });
    throw new Error(label + ': o estado interno de seleção não confirmou a faixa. Diagnóstico: ' + JSON.stringify(diagnostic) + '; ' + String(stateError.message || stateError));
  }
  const visualSelected = await page.waitForFunction(({ root, index }) => {
    const rows = Array.from(document.querySelectorAll(root + ' .bsl .bi'));
    return !!(rows[index] && rows[index].querySelector('.mc') && rows[index].querySelector('.mc').classList.contains('on'));
  }, { root: rootSelector, index: index }, { timeout: 1200 }).catch(() => false);
  if (!visualSelected) {
    const diagnostic = await page.evaluate(({ root, index }) => {
      const rows = Array.from(document.querySelectorAll(root + ' .bsl .bi'));
      const button = rows[index] && rows[index].querySelector('.mc');
      const state = window.ZS || {};
      return {
        rowCount: rows.length, targetIndex: index,
        targetText: button ? String(button.querySelector('b')?.textContent || button.textContent || '').replace(/\\s+/g, ' ').trim() : null,
        targetClasses: button ? button.className : null,
        selectedState: { k: state.k, i: state.i, s: state.s, name: state.name, key: state.key }
      };
    }, { root: rootSelector, index: index });
    const evidence = path.join(screenshotDir, 'persona-' + String(bot).padStart(2, '0') + '-selection-' + safeName(label) + '.png');
    await page.screenshot({ path: evidence, animations: 'disabled', fullPage: false }).catch(() => {});
    screenshots.push(path.basename(evidence));
    visual.push({ type: 'selection-highlight', label: label, beat: title, confirmed: false, diagnostic: diagnostic });
    errors.push({ type: 'visual-defect', message: label + ': estado interno confirmou a faixa, mas o destaque visual não apareceu. ' + JSON.stringify(diagnostic) });
  } else {
    visual.push({ type: 'selection-highlight', label: label, beat: title, confirmed: true });
  }
  actions.push({ action: label, result: 'selection-state-confirmed', beat: title, visualHighlight: visualSelected });
  return { row: row, title: title, visualSelected: visualSelected };
}
async function verifyLandscapeHitTargets(page, category, originalViewport, actions, visual, persona) {
  if (originalViewport.width <= originalViewport.height) await page.setViewportSize({ width: 852, height: 393 });
  await settleLayout(page);
  const snapshot = await page.evaluate(categoryName => {
    const rect = el => {
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.x, y: r.y, width: r.width, height: r.height, right: r.right, bottom: r.bottom };
    };
    const visible = el => {
      if (!el) return false;
      const s = getComputedStyle(el), r = el.getBoundingClientRect();
      return s.display !== 'none' && s.visibility !== 'hidden' && Number(s.opacity) !== 0 && r.width > 0 && r.height > 0;
    };
    const hit = el => {
      if (!el || !visible(el)) return { ok: false, target: null, hit: null };
      const r = el.getBoundingClientRect();
      const node = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return { ok: !!node && (node === el || el.contains(node)), target: el.id || el.className || el.textContent, hit: node ? node.id || node.className || node.tagName : null };
    };
    const stage = document.querySelector('#lv:not([hidden]) #stg');
    const selector = document.querySelector('#lv:not([hidden]) > .card:not(.stage)');
    const hint = document.querySelector('#rmt');
    const chips = Array.from(document.querySelectorAll('#bq .row .tag.chip'));
    const categoryChip = chips.find(el => String(el.textContent || '').includes(categoryName));
    const stageRect = rect(stage), selectorRect = rect(selector);
    const overlap = !!(stageRect && selectorRect && Math.min(stageRect.right, selectorRect.right) > Math.max(stageRect.x, selectorRect.x) + 2 && Math.min(stageRect.bottom, selectorRect.bottom) > Math.max(stageRect.y, selectorRect.y) + 2);
    const nav = document.querySelector('nav');
    return {
      viewport: { width: innerWidth, height: innerHeight },
      landscape: innerWidth > innerHeight,
      bodyHasV91: document.body.classList.contains('rima-live-landscape') && typeof window.rimaV91RefreshLiveLandscape === 'function',
      stage: stageRect,
      selector: selectorRect,
      stageSelectorOverlap: overlap,
      hintVisible: visible(hint),
      hintHit: hit(hint),
      categoryVisible: visible(categoryChip),
      categoryHit: hit(categoryChip),
      navVisible: visible(nav)
    };
  }, category);
  assertOk(snapshot.landscape && snapshot.bodyHasV91, 'V89/V90: runtime V91 não assumiu o layout horizontal. ' + JSON.stringify(snapshot));
  assertOk(snapshot.hintVisible && snapshot.hintHit.ok, 'V89: centro do botão de dica não recebe o toque real. ' + JSON.stringify(snapshot));
  assertOk(snapshot.categoryVisible && snapshot.categoryHit.ok, 'V90: centro do seletor de categoria não recebe o toque real. ' + JSON.stringify(snapshot));
  assertOk(!snapshot.stageSelectorOverlap, 'V90: palco e seletor ainda se sobrepõem. ' + JSON.stringify(snapshot));
  assertOk(!snapshot.navVisible, 'V91: navegação inferior ainda compete com o player no palco horizontal. ' + JSON.stringify(snapshot));
  const hint = page.locator('#rmt');
  await hint.click({ timeout: 7000 });
  await waitFor(page, () => !!document.querySelector('#rmt')?.classList.contains('on'), null, 'landscape-hint-hit-confirmed', 4000);
  await hint.click({ timeout: 7000 });
  await waitFor(page, () => !document.querySelector('#rmt')?.classList.contains('on'), null, 'landscape-hint-restored', 4000);
  const otherCategory = CATEGORIES[(CATEGORIES.indexOf(category) + 1) % CATEGORIES.length];
  await page.locator('#bq .row .tag.chip').filter({ hasText: otherCategory }).first().click({ timeout: 7000 });
  await waitFor(page, name => !!window.ZS && window.ZS.s === name && document.querySelectorAll('#bq .bsl .bi .mc').length >= 3, otherCategory, 'landscape-category-hit-confirmed', 8000);
  await page.locator('#bq .row .tag.chip').filter({ hasText: category }).first().click({ timeout: 7000 });
  await waitFor(page, name => !!window.ZS && window.ZS.s === name && document.querySelectorAll('#bq .bsl .bi .mc').length >= 3, category, 'landscape-category-restored', 8000);
  const landscapeList = page.locator('#bq .bsl:not([hidden])').first();
  await landscapeList.evaluate(el => { el.scrollTop=0; });
  const listBefore = await landscapeList.evaluate(el => ({top:el.scrollTop,max:el.scrollHeight-el.clientHeight,clientHeight:el.clientHeight,scrollHeight:el.scrollHeight}));
  const listBox = await landscapeList.boundingBox();
  assertOk(!!listBox && listBefore.max>8, 'Landscape: lista de beats não tem uma área rolável real. '+JSON.stringify({listBefore,listBox}));
  await page.mouse.move(listBox.x+listBox.width/2,listBox.y+listBox.height/2);
  await page.mouse.wheel(0,420);
  await page.waitForFunction(() => {
    const el=document.querySelector('#bq .bsl:not([hidden])');
    return !!el && el.scrollTop>0;
  }, null, { timeout: 2500 });
  const listScroll = await landscapeList.evaluate(el => ({before:0,after:el.scrollTop,max:el.scrollHeight-el.clientHeight,clientHeight:el.clientHeight,scrollHeight:el.scrollHeight}));
  assertOk(listScroll.after>0 && listScroll.max>8, 'Landscape: gesto de rolagem não moveu a lista de beats. '+JSON.stringify(listScroll));
  actions.push({ action: 'landscape:list-scroll', result: 'passed', geometry: listScroll });
  actions.push({ action: 'landscape:hit-targets-v89-v90', result: 'passed', hintHit: snapshot.hintHit, categoryHit: snapshot.categoryHit });
  actions.push({ action: 'landscape:selector-columns-isolated', result: 'passed', geometry: snapshot });
  visual.push(Object.assign({ label: 'landscape-v89-v90-hit-targets' }, snapshot));
  const file = path.join(screenshotDir, 'persona-' + String(persona.bot).padStart(2, '0') + '-landscape-hit-targets.png');
  await page.screenshot({ path: file, animations: 'disabled', fullPage: false });
  persona.screenshots.push(path.basename(file));
  if (originalViewport.width <= originalViewport.height) {
    await page.setViewportSize(originalViewport);
    await settleLayout(page);
  }
}

async function addFavorite(page, row, actions, label) {
  let heart = row.locator('[data-rima-fav]').first();
  if (!(await heart.count())) heart = row.locator('.rima-v29-fav').first();
  await heart.waitFor({ state: 'visible', timeout: 6000 });
  const key = await heart.getAttribute('data-rima-fav');
  assertOk(!!key, label + ': botão Favoritos sem chave do beat');
  await heart.click({ timeout: 6000 });
  await checkFavoriteStore(page, key, true, label);
  actions.push({ action: label, result: 'favorited', key: key });
  return key;
}
async function waitForSavedButton(page, rowIndex, rootSelector, startTime, label) {
  await page.waitForFunction(({ index, root }) => {
    const row = document.querySelectorAll(root + ' .bsl .bi')[index];
    const button = row && row.querySelector('.dlb');
    return !!button && button.classList.contains('busy');
  }, { index: rowIndex, root: rootSelector }, { timeout: 2000 });
  const busySeen = true;
  await page.waitForFunction(({ index, root }) => {
    const row = document.querySelectorAll(root + ' .bsl .bi')[index];
    const button = row && row.querySelector('.dlb');
    return !!button && button.classList.contains('ok') && /Salvo no celular/i.test(button.getAttribute('aria-label') || button.title || '');
  }, { index: rowIndex, root: rootSelector }, { timeout: 2000 });
  const latency = Date.now() - startTime;
  assertOk(latency <= 500, label + ': feedback de download offline levou ' + latency + 'ms (limite 500ms)');
  return { busySeen: busySeen, latencyMs: latency };
}

async function diagnoseInteractionFailure(page, error) {
  const message = String(error && error.message || error);
  if (!/locator\.click: Timeout|waiting for locator/.test(message)) return null;
  const selectors = Array.from(message.matchAll(/locator\('([^']+)'\)/g)).map(match => match[1]);
  if (!selectors.length) return null;
  let selector = selectors[selectors.length - 1];
  if (selectors.length > 1 && selectors[0] === '#pbar' && selector === '#pwsh') selector = '#pbar #pwsh';
  try {
    return await page.evaluate((targetSelector) => {
      let target = null;
      try { target = document.querySelector(targetSelector); } catch (_) {}
      const rect = (element) => {
        if (!element) return null;
        const r = element.getBoundingClientRect();
        return { x: r.x, y: r.y, width: r.width, height: r.height, right: r.right, bottom: r.bottom };
      };
      const visible = (element) => {
        if (!element) return false;
        const style = getComputedStyle(element), r = element.getBoundingClientRect();
        return style.display !== 'none' && style.visibility !== 'hidden' &&
          Number(style.opacity) !== 0 && r.width > 0 && r.height > 0;
      };
      const targetRect = rect(target);
      const hit = targetRect ? document.elementFromPoint(
        targetRect.x + targetRect.width / 2,
        targetRect.y + targetRect.height / 2
      ) : null;
      const hitHiddenList = hit && hit.closest ? hit.closest('.bsl[hidden]') : null;
      const setup = document.getElementById('train-step-2');
      const live = document.getElementById('lv');
      const state = window.ZS || {};
      const liveStage = !!(live && !live.hidden && (!setup || setup.hidden) &&
        !document.body.classList.contains('pv'));
      const selectedTrack = state.k === 'lib' && !!String(state.key || '').trim();
      const style = target ? getComputedStyle(target) : null;
      const player = document.getElementById('pbar');
      const playerStyle = player ? getComputedStyle(player) : null;
      const playerRect = rect(player);
      const targetVisible = visible(target);
      const targetHit = !!(target && hit && (hit === target || target.contains(hit)));
      const expectedPlayerButHidden = /#pwsh/.test(targetSelector) && liveStage && selectedTrack && !targetVisible;
      const targetObscured = !!(target && targetVisible && hit && !targetHit);
      return {
        selector: targetSelector,
        targetExists: !!target,
        targetVisible: targetVisible,
        targetRect: targetRect,
        targetDisplay: style ? style.display : '',
        targetVisibility: style ? style.visibility : '',
        targetOpacity: style ? style.opacity : '',
        targetPointerEvents: style ? style.pointerEvents : '',
        hitTarget: hit ? {
          tag: hit.tagName,
          id: hit.id || '',
          className: typeof hit.className === 'string' ? hit.className : '',
          hidden: !!hit.hidden
        } : null,
        targetHit: targetHit,
        hiddenListBlocker: hitHiddenList ? {
          tag: hitHiddenList.tagName,
          id: hitHiddenList.id || '',
          display: getComputedStyle(hitHiddenList).display,
          visibility: getComputedStyle(hitHiddenList).visibility,
          pointerEvents: getComputedStyle(hitHiddenList).pointerEvents
        } : null,
        bodyClass: document.body.className,
        liveStage: liveStage,
        selectedTrack: selectedTrack,
        selectedKey: String(state.key || ''),
        selectedCategory: String(state.s || ''),
        player: player ? {
          display: playerStyle.display,
          visibility: playerStyle.visibility,
          rect: playerRect
        } : null,
        expectedPlayerButHidden: expectedPlayerButHidden,
        targetObscured: targetObscured
      };
    }, selector);
  } catch (diagnosticError) {
    return { selector: selector, diagnosticError: String(diagnosticError && diagnosticError.message || diagnosticError) };
  }
}

async function runPersona(browser, bot, globalCounters) {
  const wide = bot % 2 === 0;
  const viewport = wide ? { width: 852, height: 393 } : { width: 393, height: 852 };
  const context = await browser.newContext({
    viewport: viewport,
    deviceScaleFactor: 1,
    isMobile: !wide,
    hasTouch: true,
    locale: 'pt-BR',
    timezoneId: 'America/Campo_Grande'
  });
  const page = await context.newPage();
  const errors = [];
  const visualDefects = [];
  const simulatorFailures = [];
  const appFailures = [];
  const testHarnessFailures = [];
  const actions = [];
  const screenshots = [];
  const visual = [];
  const metrics = { downloadLatenciesMs: [], localReadsBefore: 0, localReadsAfter: 0, favoritesAtEnd: 0 };
  const persona = {
    bot: bot,
    viewport: wide ? 'landscape' : 'portrait',
    mode: '',
    category: CATEGORIES[(bot - 1) % CATEGORIES.length],
    selectedBeats: [],
    actions: actions,
    screenshots: screenshots,
    visual: visual,
    metrics: metrics,
    errors: errors,
    visualDefects: visualDefects,
    simulatorFailures: simulatorFailures,
    appFailures: appFailures,
    testHarnessFailures: testHarnessFailures,
    interactionDiagnostics: null,
    ok: false
  };
  page.on('pageerror', error => errors.push({ type: 'pageerror', message: String(error) }));
  page.on('console', message => {
    if (message.type() === 'error') {
      const text = message.text();
      if (!/Failed to load resource|net::ERR_|ERR_INTERNET_DISCONNECTED/i.test(text)) {
        errors.push({ type: 'console', message: text.slice(0, 500) });
      }
    }
  });
  try {
    await context.route('https://fixture.invalid/**', route => route.fulfill({
      status: 200,
      contentType: 'audio/wav',
      body: wave
    }));
    await page.setContent(source, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForFunction(() => {
      const splash = document.querySelector('#rima-splash');
      return !splash || splash.classList.contains('done');
    }, null, { timeout: 15000 });

    // 1) Training mode and setup: every bot selects a mode and a catalog genre.
    await waitVisible(page, '#train-step-1 .go', 'Treino inicial');
    const modeCards = page.locator('#md .mc');
    const modeCount = await modeCards.count();
    assertOk(modeCount >= 5, 'Treino: esperava pelo menos cinco modos, encontrei ' + modeCount);
    const modeIndex = (bot - 1) % modeCount;
    persona.mode = cleanText(await modeCards.nth(modeIndex).innerText());
    await modeCards.nth(modeIndex).click({ timeout: 8000 });
    await page.waitForTimeout(60);
    assertOk((await modeCards.nth(modeIndex).getAttribute('class') || '').includes('on'), 'Modo selecionado não recebeu estado ativo.');
    actions.push({ action: 'training:select-mode', result: 'selected', mode: persona.mode });
    await click(page, '#train-step-1 .go', actions, 'training:open-step-2');
    await waitFor(page, () => {
      const step = document.querySelector('#train-step-2');
      return !!step && !step.hidden;
    }, null, 'step-2-visible', 9000);

    const category = persona.category;
    const categoryChip = page.locator('#bp .row .tag.chip').filter({ hasText: category }).first();
    await categoryChip.waitFor({ state: 'visible', timeout: 9000 });
    await categoryChip.click({ timeout: 8000 });
    await waitFor(page, () => document.querySelectorAll('#bp .bsl .bi .mc').length >= 3, null, 'category-beats-loaded', 10000);
    actions.push({ action: 'catalog:select-category', result: 'selected', category: category });
    const rowCount = await page.locator('#bp .bsl .bi').count();
    assertOk(rowCount >= 3, 'Catálogo ' + category + ': menos de três beats disponíveis.');

    // 2) Favorite behavior: add two independent beats and verify the persisted keys.
    const downloadableRows = await page.locator('#bp .bsl .bi').evaluateAll(rows =>
      rows.map((row, index) => ({ index, button: row.querySelector('.dlb') }))
        .filter(item => item.button && !item.button.disabled)
        .map(item => item.index)
    );
    assertOk(downloadableRows.length >= 2, 'Catálogo ' + category + ': não há dois beats com permissão de download para testar playlist offline.');
    const first = await selectTrack(page, '#bp', downloadableRows[0], actions, 'catalog:select-beat-1', visual, visualDefects, screenshots, bot, category);
    const favoriteKey1 = await addFavorite(page, first.row, actions, 'favorites:add-first');
    persona.selectedBeats.push(first.title);
    const second = await selectTrack(page, '#bp', downloadableRows[1], actions, 'catalog:select-beat-2', visual, visualDefects, screenshots, bot, category);
    const favoriteKey2 = await addFavorite(page, second.row, actions, 'favorites:add-second');
    persona.selectedBeats.push(second.title);
    assertOk(favoriteKey1 !== favoriteKey2, 'Favoritos: dois beats diferentes receberam a mesma chave.');
    await waitFor(page, () => {
      try { return JSON.parse(localStorage.getItem('rimalab_favorites_v29') || '[]').length === 2; } catch (_) { return false; }
    }, null, 'two-favorites-saved', 6000);

    // 3) Offline saving: exercise the category row and require busy -> saved feedback.
    const dlIndex = downloadableRows[0];
    assertOk(Number.isInteger(dlIndex) && dlIndex >= 0, 'Download: não há beat licenciado habilitado para baixar.');
    const dlRow = page.locator('#bp .bsl .bi').nth(dlIndex);
    const dlButton = dlRow.locator('.dlb').first();
    const dlLabel = await dlButton.getAttribute('aria-label');
    assertOk(/Salvar no celular/i.test(dlLabel || ''), 'Download: botão não apresenta ação de salvar.');
    const downloadStart = Date.now();
    await dlButton.click({ timeout: 7000 });
    const downloadResult = await waitForSavedButton(page, dlIndex, '#bp', downloadStart, 'download na lista');
    metrics.downloadLatenciesMs.push(downloadResult.latencyMs);
    actions.push({ action: 'download:category-row', result: 'saved', latencyMs: downloadResult.latencyMs, busyFeedback: downloadResult.busySeen });

    // 4) Favorites view: verify count, selected item, saved status and favorites download.
    await click(page, '#bp .rima-v43-toggle', actions, 'favorites:open-list');
    await waitFor(page, () => {
      const view = document.querySelector('#bp .rima-v43-favlist');
      return !!view && getComputedStyle(view).display !== 'none' && view.getBoundingClientRect().width > 0;
    }, null, 'favorites-view-visible', 6000);
    let favRows = page.locator('#bp .rima-v43-fav-row');
    assertOk(await favRows.count() === 2, 'Favoritos: a lista não contém exatamente os dois beats adicionados.');
    const savedStatusCount = await page.locator('#bp .rima-v43-fav-row .rima-v48-fav-status').count();
    assertOk(savedStatusCount >= 1, 'Favoritos: o beat baixado não exibe status de offline na lista.');
    const favVisual = await inspectVisual(page, 'favorites-list-portrait-or-landscape');
    visual.push(favVisual);
    await capture(page, bot, 'favorites', persona);

    const favDownloadButtons = page.locator('#bp .rima-v43-fav-row [data-rima-fav-download]');
    assertOk(await favDownloadButtons.count() === 2, 'Favoritos: os controles de download não aparecem em todas as linhas.');
    const secondFavoriteDownload = favDownloadButtons.nth(1);
    assertOk(await secondFavoriteDownload.isEnabled(), 'Favoritos: download do segundo favorito está desabilitado sem motivo.');
    const favDownloadStart = Date.now();
    await secondFavoriteDownload.click({ timeout: 7000 });
    const favoriteDownloadBusy = await page.waitForFunction((key) => {
      const row = document.querySelector('#bp .rima-v43-fav-row[data-key="' + key + '"]');
      const button = row && row.querySelector('[data-rima-fav-download]');
      const status = row && row.querySelector('.rima-v48-fav-status');
      return !!button && button.classList.contains('busy') && button.disabled &&
        !!status && /SALVANDO NO CELULAR/i.test(status.textContent || '');
    }, favoriteKey2, { timeout: 2000 }).then(() => true).catch(() => false);
    assertOk(favoriteDownloadBusy, 'Download nos Favoritos: botão e texto busy não foram sincronizados na lista.');
    const busyDownloadCount = await page.evaluate((key) => window.__auditNative.downloads.filter(d => d.key === key && d.permission === 1).length, favoriteKey2);
    assertOk(busyDownloadCount === 1, 'Download nos Favoritos: toque rápido no estado busy duplicou o pedido nativo.');
    const busyFavoriteButton = favDownloadButtons.nth(1);
    assertOk(await busyFavoriteButton.isDisabled(), 'Download nos Favoritos: botão busy não bloqueia toque repetido.');
    await page.waitForFunction((key) => {
      const row = document.querySelector('#bp .rima-v43-fav-row[data-key="' + key + '"]');
      const button = row && row.querySelector('[data-rima-fav-download]');
      const status = row && row.querySelector('.rima-v48-fav-status');
      return !!button && button.classList.contains('ok') && /Salvo no celular/i.test(button.getAttribute('aria-label') || '') &&
        !!status && /SALVO NO CELULAR/i.test(status.textContent || '');
    }, favoriteKey2, { timeout: 2000 });
    const favoriteDownloadLatency = Date.now() - favDownloadStart;
    assertOk(favoriteDownloadLatency <= 500, 'Download nos Favoritos levou ' + favoriteDownloadLatency + 'ms (limite 500ms).');
    metrics.downloadLatenciesMs.push(favoriteDownloadLatency);
    actions.push({ action: 'download:favorites-row', result: 'saved', latencyMs: favoriteDownloadLatency, busyFeedback: favoriteDownloadBusy, busyStatusText: true, duplicateTapBlocked: true });

    // 5) Favorites queue context in setup; V51 keeps player controls hidden until live stage.
    const favoriteTitles = await page.locator('#bp .rima-v43-fav-row [data-v43-play] b').allInnerTexts();
    assertOk(favoriteTitles.length === 2, 'Playlist de favoritos: títulos não correspondem à quantidade salva.');
    await page.locator('#bp .rima-v43-fav-row [data-v43-play]').first().click({ timeout: 7000 });
    await waitFor(page, key => {
      const state = window.ZS;
      return !!state && state.k === 'lib' && String(state.key) === String(key);
    }, favoriteKey1, 'favorites-queue-selection-confirmed-in-setup', 7000);
    const playerControlsVisibleInSetup = await page.locator('#pbar #pwsh').isVisible();
    assertOk(!playerControlsVisibleInSetup, 'Player V51: controles persistentes ficaram visíveis antes do palco ao vivo.');
    actions.push({ action: 'playlist:favorites-start', result: 'queue-selection-confirmed-player-gated-in-setup', selectedKey: favoriteKey1, playerControlsVisibleInSetup: playerControlsVisibleInSetup });

    // 6) Remove and re-add a favorite in setup.
    const secondHeart = page.locator('#bp .rima-v43-fav-row[data-key="' + favoriteKey2 + '"] [data-v43-heart]');
    await secondHeart.waitFor({ state: 'visible', timeout: 6000 });
    await secondHeart.click({ timeout: 6000 });
    await checkFavoriteStore(page, favoriteKey2, false, 'favorites:remove-second');
    await page.waitForFunction(() => document.querySelectorAll('#bp .rima-v43-fav-row').length === 1, null, { timeout: 6000 });
    actions.push({ action: 'favorites:remove-from-playlist', result: 'removed', key: favoriteKey2 });
    await click(page, '#bp .rima-v43-toggle', actions, 'favorites:close-after-remove');
    await waitFor(page, () => {
      const toggle = document.querySelector('#bp .rima-v43-toggle');
      const favoriteView = document.querySelector('#bp>.rima-v43-favlist');
      const catalog = document.querySelector('#bp>.bsl:not(.rima-v43-favlist)');
      return !!toggle && toggle.getAttribute('aria-pressed') === 'false' && !favoriteView &&
        !!catalog && !catalog.hidden;
    }, null, 'favorites-toggle-closed-and-catalog-visible', 6000);
    const restoredSecondHeart = page.locator('#bp .bsl .bi [data-rima-fav="' + favoriteKey2 + '"]').first();
    await restoredSecondHeart.waitFor({ state: 'visible', timeout: 6000 });
    await restoredSecondHeart.click({ timeout: 6000 });
    await checkFavoriteStore(page, favoriteKey2, true, 'favorites:re-add-second');
    actions.push({ action: 'favorites:re-add-to-queue', result: 'restored', key: favoriteKey2 });

    // 7) Category queue context is confirmed in setup; controls are exercised in live stage.
    const categoryAgain = page.locator('#bp .row .tag.chip').filter({ hasText: category }).first();
    await categoryAgain.click({ timeout: 7000 });
    await waitFor(page, () => document.querySelectorAll('#bp .bsl .bi .mc').length >= 3, null, 'category-restored', 8000);
    const categoryQueueTrack = await selectTrack(page, '#bp', Math.min(2, rowCount - 1), actions, 'catalog:select-category-queue-beat', visual, visualDefects, screenshots, bot, category);
    await waitFor(page, ({ category, expected }) => {
      const state = window.ZS;
      const norm = value => String(value || '').normalize('NFKC').replace(/\\s+/g, ' ').trim().toLocaleLowerCase('pt-BR');
      return !!state && state.k === 'lib' && state.s === category && norm(state.name) === norm(expected);
    }, { category: category, expected: categoryQueueTrack.title }, 'category-queue-selection-confirmed-in-setup', 7000);
    actions.push({ action: 'playlist:category-queue-start', result: 'queue-selection-confirmed-player-gated-in-setup', selectedBeat: categoryQueueTrack.title, playerControlsVisibleInSetup: playerControlsVisibleInSetup });

    // 8) Enter the live stage, validate BPM policy, rhyme hints and viewport stability.
    await click(page, '#train-step-2 .training-footer .go', actions, 'training:open-live-stage');
    await waitFor(page, () => {
      const live = document.querySelector('#lv');
      return !!live && !live.hidden;
    }, null, 'live-stage-visible', 12000);
    await waitVisible(page, '#lv #stg', 'palco ao vivo');
    const bpmLabel = cleanText(await page.locator('#bm').innerText());
    assertOk(/\d+(?:[.,]\d+)?\s*BPM/i.test(bpmLabel), 'BPM: o player não apresenta valor numérico para o beat selecionado: ' + bpmLabel);
    const bpmButtons = page.locator('#lv .card .row.nw .bpa');
    const bpmCount = await bpmButtons.count();
    if (bpmCount) {
      for (let i = 0; i < bpmCount; i++) {
        const button = bpmButtons.nth(i);
        assertOk(!(await button.isVisible()) || !(await button.isEnabled()), 'BPM: botão manual ficou acionável para beat real; o valor deve vir do áudio.');
      }
    }
    const bpmInput = page.locator('#bpm');
    if (await bpmInput.count()) assertOk(await bpmInput.isDisabled(), 'BPM: controle manual não foi bloqueado para beat externo.');
    actions.push({ action: 'bpm:real-audio-read-only-policy', result: 'passed', label: bpmLabel });

    // The word/hints are generated only when the beat's pre-roll reaches the first word.
    // The fixture is 20s long so playback does not end before that transition.
    await page.waitForFunction(() => {
      const word = document.querySelector('#lv #stg #cb');
      const text = String(word && word.textContent || '').replace(/\\s+/g, ' ').trim();
      const hints = window.__rimaExerciseHintsV76;
      return !!word && text.length > 0 && text !== '...' && text !== '🎧' &&
        Array.isArray(hints) && hints.length > 0;
    }, null, { timeout: 12000 }).catch(async error => {
      const diagnostic = await page.evaluate(() => {
        const word = document.querySelector('#lv #stg #cb');
        const status = document.querySelector('#lv #stg #cs');
        const hints = window.__rimaExerciseHintsV76;
        const state = typeof ZS !== 'undefined' ? ZS : {};
        return {
          word: String(word && word.textContent || '').trim(),
          status: String(status && status.textContent || '').trim(),
          hints: Array.isArray(hints) ? hints.slice(0, 5) : null,
          wordGenerationError: window.__rimaWordGenerationError || null,
          wordHintError: window.__rimaWordHintError || null,
          loadingAudio: !!state.loadingAudio,
          gridPending: !!state.dp,
          playing: typeof zPL !== 'undefined' ? !!zPL : null,
          duration: state.dt || null,
          bpm: state.bpm || null,
          localReads: window.__auditNative && window.__auditNative.localReads ? window.__auditNative.localReads.length : 0,
          mediaStates: window.__auditNative && window.__auditNative.mediaStates ? window.__auditNative.mediaStates.slice(-3) : []
        };
      });
      const prefix = diagnostic.wordGenerationError || diagnostic.wordHintError ? 'APP_DEFECT:' : 'SIMULATOR_FIXTURE:';
      throw new Error(prefix + ' stage did not generate word/hints before the assertion. Diagnostic: ' + JSON.stringify(diagnostic) + '; ' + String(error && error.message || error));
    });
    actions.push({ action: 'stage:word-generated-for-hints', result: 'ready' });
    const hintButton = page.locator('#rmt').first();
    await hintButton.waitFor({ state: 'visible', timeout: 7000 });
    await hintButton.click({ timeout: 7000 });
    await page.waitForFunction(() => {
      const b = document.querySelector('#rmt'), box = document.querySelector('#rm');
      return !!b && /ligada/i.test(b.textContent) && b.classList.contains('on') &&
        !!box && box.children.length > 0 && String(box.textContent || '').trim().length > 0;
    }, null, { timeout: 5000 });
    const hintContent = cleanText(await page.locator('#rm').innerText().catch(() => ''));
    assertOk(hintContent.length > 0, 'APP_DEFECT:HINTS: a chave ligou, mas nenhum conteúdo de rima foi exibido.');
    const hintSnapshot = await page.evaluate(() => {
      const box = document.querySelector('#rm'), stage = document.querySelector('#stg');
      const rect = element => { if (!element) return null; const r=element.getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height,right:r.right,bottom:r.bottom}; };
      const style = box ? getComputedStyle(box) : null;
      const children = box ? Array.from(box.children) : [];
      return {label:'rhyme-hints-visible',viewport:{width:innerWidth,height:innerHeight},stage:rect(stage),hints:rect(box),display:style?.display||'',visibility:style?.visibility||'',opacity:style?.opacity||'',flex:style?.flex||'',childCount:children.length,childRects:children.map(rect),text:String(box?.textContent||'').trim()};
    });
    visual.push(hintSnapshot);
    const hintsActuallyVisible = await page.locator('#rm').isVisible();
    if (!hintsActuallyVisible || !hintSnapshot.hints || hintSnapshot.hints.height < 14 || !hintSnapshot.childRects.some(r => r && r.width > 2 && r.height > 2)) {
      throw visualFailure('Dicas com conteúdo gerado, mas a área/chips não estão visíveis ou foram comprimidos. Diagnóstico: ' + JSON.stringify(hintSnapshot), hintSnapshot);
    }
    actions.push({ action: 'hints:enable', result: 'enabled', content: hintContent.slice(0, 120), geometry: hintSnapshot });
    await capture(page, bot, 'hints', persona);
    await hintButton.click({ timeout: 7000 });
    await page.waitForFunction(() => {
      const b = document.querySelector('#rmt');
      return !!b && /desligada/i.test(b.textContent) && !b.classList.contains('on');
    }, null, { timeout: 5000 });
    actions.push({ action: 'hints:disable', result: 'disabled' });

    await settleLayout(page);
    const stageVisual = await inspectVisual(page, 'live-stage-before-rotation');
    visual.push(stageVisual);
    await waitFor(page, () => {
      const el=document.querySelector('#cb'),t=String(el?.textContent||'').trim();
      return !!el && el.classList.contains('rima-v95-word-content') && t.length>0;
    }, null, 'first-exercise-word-visible', 12000);
    const wordScale = await page.evaluate(async () => {
      const el=document.querySelector('#cb');const sizes=[];
      for(let i=0;i<8;i++){await new Promise(requestAnimationFrame);sizes.push(parseFloat(getComputedStyle(el).fontSize)||0)}
      return {sizes,min:Math.min(...sizes),max:Math.max(...sizes),inline:el.style.fontSize,stable:Math.max(...sizes)-Math.min(...sizes)<=1.5};
    });
    assertOk(wordScale.stable, 'APP_DEFECT: palavra muda de escala após a troca: '+JSON.stringify(wordScale));
    actions.push({ action: 'stage:word-scale-stable', result: 'passed', geometry: wordScale });
    await capture(page, bot, 'stage', persona);
    const nextViewport = wide ? { width: 393, height: 852 } : { width: 852, height: 393 };
    await page.setViewportSize(nextViewport);
    await settleLayout(page);
    assertOk(await page.locator('#lv #stg').isVisible(), 'Orientação: palco desapareceu ao girar a tela.');
    const rotatedVisual = await inspectVisual(page, 'live-stage-after-rotation');
    visual.push(rotatedVisual);
    await page.screenshot({ path: path.join(screenshotDir, 'persona-' + String(bot).padStart(2, '0') + '-rotated.png'), animations: 'disabled', fullPage: false });
    screenshots.push('persona-' + String(bot).padStart(2, '0') + '-rotated.png');
    await page.setViewportSize(viewport);
    await settleLayout(page);
    assertOk(await page.locator('#lv #stg').isVisible(), 'Orientação: palco não retornou ao viewport original.');
    actions.push({ action: 'orientation:portrait-landscape-roundtrip', result: 'passed' });
    await verifyLandscapeHitTargets(page, category, viewport, actions, visual, persona);

    // Favorites list in the live selector must synchronize with setup.
    const stageFavoriteToggle = page.locator('#bq .rima-v43-toggle').first();
    await stageFavoriteToggle.waitFor({ state: 'visible', timeout: 7000 });
    await stageFavoriteToggle.click({ timeout: 7000 });
    await waitFor(page, () => !!document.querySelector('#bq .rima-v43-favlist') && getComputedStyle(document.querySelector('#bq .rima-v43-favlist')).display !== 'none', null, 'stage-favorites-visible', 6000);
    assertOk(await page.locator('#bq .rima-v43-fav-row').count() === 2, 'Favoritos: lista não sincronizou entre configuração e palco.');
    visual.push(await inspectVisual(page, 'stage-favorites-list'));
    actions.push({ action: 'favorites:sync-setup-to-stage', result: 'passed' });

    // 9) Offline playback: play the downloaded favorite while network is disabled.
    const offlinePlay = page.locator('#bq .rima-v43-fav-row[data-key="' + favoriteKey1 + '"] [data-v43-play]').first();
    await offlinePlay.waitFor({ state: 'visible', timeout: 7000 });
    const localReadsBefore = await page.evaluate(() => window.__auditNative.localReads.length);
    const audioStartupStarted = Date.now();
    await context.setOffline(true);
    await offlinePlay.click({ timeout: 7000 });
    await page.waitForFunction(before => window.__auditNative.localReads.length > before, localReadsBefore, { timeout: 8000 });
    const localReadsAfter = await page.evaluate(() => window.__auditNative.localReads.length);
    await page.waitForFunction(() => typeof zPL !== 'undefined' && !!zPL, null, { timeout: 2500 });
    const audioStartupLatencyMs = Date.now() - audioStartupStarted;
    metrics.localReadsBefore = localReadsBefore; metrics.localReadsAfter = localReadsAfter;
    metrics.audioStartupLatencyMs = audioStartupLatencyMs;
    assertOk(audioStartupLatencyMs <= 2000, 'Offline: o beat salvo demorou ' + audioStartupLatencyMs + 'ms para começar.');
    assertOk(localReadsAfter > localReadsBefore, 'Offline: o player não leu o arquivo local depois de salvar o beat.');
    await context.setOffline(false);
    assertOk(localReadsAfter - localReadsBefore === 1, 'Offline: era esperada exatamente uma leitura local por reprodução.');
    actions.push({ action: 'offline:play-saved-track-without-network', result: 'local-file-read-and-playing', localReads: localReadsAfter - localReadsBefore, latencyMs: audioStartupLatencyMs });

    // V93 keeps the selected beat's player visible through offline loading and while paused.
    const player = page.locator('#pbar');
    await settleLayout(page);
    await waitVisible(page, '#pbar #pwb', 'player play/pause after live-stage offline playback');
    assertOk(await player.locator('#pwsh').isVisible() && await player.locator('#pwrp').isVisible(), 'APP_DEFECT: Player shuffle/repeat não estão visíveis no palco ao vivo.');
    await page.waitForFunction(() => {
      const bar = document.querySelector('#pbar');
      return document.body.classList.contains('rima-v93-live-stage-player') &&
        !!bar && getComputedStyle(bar).display !== 'none' &&
        getComputedStyle(bar).visibility !== 'hidden' &&
        bar.getBoundingClientRect().width > 0;
    }, null, { timeout: 7000 });
    await page.waitForTimeout(500);
    assertOk(await player.isVisible(), 'APP_DEFECT: Player não permaneceu visível após a reprodução offline do beat salvo.');
    const offlinePlayerVisual = await inspectVisual(page, 'player-visible-after-offline-playback');
    visual.push(offlinePlayerVisual);
    actions.push({ action: 'player:visible-after-offline-playback', result: 'visible', geometry: offlinePlayerVisual.player });
    await capture(page, bot, 'player-visible', persona);
    await page.waitForFunction(() => document.querySelector('#pbar #pwsh')?.getAttribute('aria-label') === 'Aleatório nos favoritos' && document.querySelector('#pbar #pwsh').getBoundingClientRect().width > 0, null, { timeout: 7000 });
    const favoritePlayerTitle = await page.locator('#pwn').innerText();
    await player.locator('#pwsh').click({ timeout: 7000 });
    await page.waitForFunction(() => document.querySelector('#pbar #pwsh')?.classList.contains('on'), null, { timeout: 4000 });
    const favNext = page.locator('#pbar .pw-controls button[aria-label="Próximo beat"]');
    await favNext.click({ timeout: 7000 });
    await page.waitForFunction(previous => { const norm = value => String(value || '').normalize('NFKC').replace(/\s+/g,' ').trim().toLocaleLowerCase('pt-BR'); return norm(document.querySelector('#pwn')?.textContent) !== norm(previous); }, favoritePlayerTitle, { timeout: 7000 });
    const shuffledFavoriteTitle = await page.locator('#pwn').innerText();
    assertOk(favoriteTitles.some(t => normalizeTitle(t) === normalizeTitle(shuffledFavoriteTitle)) && normalizeTitle(shuffledFavoriteTitle) !== normalizeTitle(favoritePlayerTitle), 'Shuffle de Favoritos saiu da fila ou não avançou. Títulos: antes=' + favoritePlayerTitle + '; depois=' + shuffledFavoriteTitle + '; fila=' + JSON.stringify(favoriteTitles));
    const shuffledFavoriteKey = await page.evaluate(() => String(window.ZS && ZS.key || ''));
    assertOk([favoriteKey1, favoriteKey2].includes(shuffledFavoriteKey), 'Player de Favoritos escapou da fila salva: ' + shuffledFavoriteKey);
    await page.locator('#pbar .pw-controls button[aria-label="Beat anterior"]').click({ timeout: 7000 });
    await page.waitForFunction(expected => { const norm = value => String(value || '').normalize('NFKC').replace(/\s+/g,' ').trim().toLocaleLowerCase('pt-BR'); return norm(document.querySelector('#pwn')?.textContent) === norm(expected); }, favoritePlayerTitle, { timeout: 7000 });
    actions.push({ action: 'playlist:favorites-shuffle-next-previous', result: 'passed', nextBeat: cleanText(shuffledFavoriteTitle) });

    const repeatExpected = ['Repetindo este beat','Repetindo a lista','Seguir a fila'];
    for (const expected of repeatExpected) {
      await page.locator('#pwrp').click({ timeout: 7000 });
      await page.waitForFunction(e => document.querySelector('#pwrp')?.getAttribute('aria-label') === e, expected, { timeout: 5000 });
    }
    actions.push({ action: 'playlist:repeat-one-all-off', result: 'passed', states: repeatExpected });

    // Inject one deterministic corrupt local file and verify the active Favorites queue
    // skips it once, then continues with another saved favorite without waiting 35 seconds.
    const failedFavoritePlay = page.locator('#bq .rima-v43-fav-row[data-key="' + favoriteKey2 + '"] [data-v43-play]').first();
    // Wait for any next-track prefetch to finish, then invalidate only its temporary
    // cache marker so this case still exercises a fresh failed fetch.
    await page.waitForFunction(key => !window.RIMA_PRELOAD_WAIT || !window.RIMA_PRELOAD_WAIT.has(String(key)), favoriteKey2, { timeout: 8500 });
    await page.evaluate(key => {
      window.__auditNative.failAudioKeys.push(String(key));
      try { if (window.RIMA_PRELOADED) window.RIMA_PRELOADED.delete(String(key)); } catch (e) {}
    }, favoriteKey2);
    const favoriteRecoveryStarted=Date.now();
    await failedFavoritePlay.click({ timeout: 7000 });
    await page.waitForFunction(key => !!window.ZS && String(window.ZS.key || '') !== String(key), favoriteKey2, { timeout: 12000 });
    const recoveredFavoriteKey = await page.evaluate(() => String(window.ZS && ZS.key || ''));
    const favoriteRecoveryLatencyMs=Date.now()-favoriteRecoveryStarted;
    assertOk(favoriteRecoveryLatencyMs<=3000, 'Recuperação de beat favorito demorou '+favoriteRecoveryLatencyMs+'ms.');
    assertOk([favoriteKey1, favoriteKey2].includes(recoveredFavoriteKey) && recoveredFavoriteKey !== favoriteKey2,
      'Falha de áudio não avançou para outro beat favorito: ' + recoveredFavoriteKey);
    assertOk(await page.locator('#pbar').isVisible(), 'Player desapareceu durante a recuperação de faixa favorita.');
    actions.push({ action: 'playlist:failed-favorite-auto-skip', result: 'passed', failedKey: favoriteKey2, recoveredKey: recoveredFavoriteKey, latencyMs: favoriteRecoveryLatencyMs });

    await player.locator('#pwb').click({ timeout: 7000 }); await page.waitForTimeout(120);
    await player.locator('#pwb').click({ timeout: 7000 }); await page.waitForTimeout(120);
    const mediaStates = await page.evaluate(() => window.__auditNative.mediaStates.map(x=>x.state));
    assertOk(mediaStates.includes(0) && mediaStates.includes(1), 'Player: pausa/retomada não atualizou o estado de mídia.');
    actions.push({ action: 'player:play-pause', result: 'passed', states: mediaStates });
    const seekForward = player.locator('button[aria-label="Avançar 10 segundos"]'), seekBack = player.locator('button[aria-label="Voltar 10 segundos"]');
    assertOk(await seekForward.isVisible() && await seekBack.isVisible(), 'Player: seek não está visível.');
    await seekForward.click({ timeout: 7000 }); await seekBack.click({ timeout: 7000 });
    actions.push({ action: 'player:seek-forward-back', result: 'passed' });
    actions.push({ action: 'player:play-pause-seek-forward-back', result: 'passed' });

    // Category playlist shuffle/next/previous is exercised while the stage player is visible.
    await stageFavoriteToggle.click({ timeout: 7000 });
    await waitFor(page, () => document.querySelectorAll('#bq .bsl .bi .mc').length >= 3, null, 'stage-category-restored', 8000);
    const stageCategoryChip = page.locator('#bq .row .tag.chip').filter({ hasText: category }).first();
    await stageCategoryChip.waitFor({ state: 'visible', timeout: 7000 });
    await stageCategoryChip.click({ timeout: 7000 });
    await waitFor(page, () => document.querySelectorAll('#bq .bsl .bi .mc').length >= 3, null, 'stage-category-loaded', 8000);
    const stageRowCount = await page.locator('#bq .bsl .bi').count();
    await selectTrack(page, '#bq', Math.min(2, stageRowCount - 1), actions, 'catalog:select-category-queue-beat', visual, visualDefects, screenshots, bot, category);
    actions.push({ action: 'playlist:category-queue-start', result: 'selected', category: category });
    const failedCategoryKey = await page.evaluate(() => String(window.ZS && ZS.key || ''));
    const failedCategoryTitle = await page.locator('#pwn').innerText();
    // A prefetch can complete during the category player's startup. Wait for that request,
    // then clear only the temporary cache flag so this failure injection forces a new read.
    await page.waitForFunction(key => !window.RIMA_PRELOAD_WAIT || !window.RIMA_PRELOAD_WAIT.has(String(key)), failedCategoryKey, { timeout: 8500 });
    await page.evaluate(key => {
      window.__auditNative.failAudioKeys.push(String(key));
      try { if (window.RIMA_PRELOADED) window.RIMA_PRELOADED.delete(String(key)); } catch (e) {}
    }, failedCategoryKey);
    const categoryRecoveryStarted=Date.now();
    await page.locator('#bq .bsl .bi .mc.on').first().click({ timeout: 7000 });
    await page.waitForFunction(key => !!window.ZS && String(window.ZS.key || '') !== String(key), failedCategoryKey, { timeout: 12000 });
    const recoveredCategoryKey = await page.evaluate(() => String(window.ZS && ZS.key || ''));
    const categoryRecoveryLatencyMs=Date.now()-categoryRecoveryStarted;
    assertOk(categoryRecoveryLatencyMs<=3000, 'Recuperação de beat da categoria demorou '+categoryRecoveryLatencyMs+'ms.');
    const recoveredCategoryName = await page.evaluate(() => String(window.ZS && ZS.s || ''));
    assertOk(recoveredCategoryKey !== failedCategoryKey && recoveredCategoryName === category,
      'Falha de áudio não avançou para outra faixa da mesma categoria: '+recoveredCategoryKey);
    actions.push({ action: 'playlist:failed-category-auto-skip', result: 'passed', failedKey: failedCategoryKey, failedTitle: cleanText(failedCategoryTitle), recoveredKey: recoveredCategoryKey, latencyMs: categoryRecoveryLatencyMs });
    await page.waitForFunction(() => document.querySelector('#pbar #pwsh')?.getAttribute('aria-label') === 'Aleatório nesta categoria' && document.querySelector('#pbar #pwsh').getBoundingClientRect().width > 0, null, { timeout: 7000 }).catch(async error => {
      const diagnostic = await page.evaluate(() => ({ bodyClass: document.body.className, playerDisplay: getComputedStyle(document.querySelector('#pbar')).display, playerRect: (() => { const r=document.querySelector('#pbar').getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height}; })(), playing: typeof play !== 'undefined' ? !!play : null, playerPlaying: typeof zPL !== 'undefined' ? !!zPL : null, currentTrack: window.ZS ? {key:ZS.key,name:ZS.name,category:ZS.s} : null }));
      throw new Error('APP_DEFECT:PLAYER_CATEGORY_QUEUE: player oculto após selecionar a fila da categoria. Diagnóstico: ' + JSON.stringify(diagnostic) + '; ' + String(error.message || error));
    });
    const categoryTitle = await page.locator('#pwn').innerText();
    const categoryShuffle = player.locator('#pwsh');
    if (await categoryShuffle.evaluate(el => el.classList.contains('on'))) await categoryShuffle.click({ timeout: 7000 });
    await categoryShuffle.click({ timeout: 7000 });
    await page.waitForFunction(() => document.querySelector('#pbar #pwsh')?.classList.contains('on'), null, { timeout: 4000 });
    await favNext.click({ timeout: 7000 });
    await page.waitForFunction(previous => { const norm = value => String(value || '').normalize('NFKC').replace(/\s+/g,' ').trim().toLocaleLowerCase('pt-BR'); return norm(document.querySelector('#pwn')?.textContent) !== norm(previous); }, categoryTitle, { timeout: 7000 });
    const categoryNextTitle = await page.locator('#pwn').innerText();
    assertOk(normalizeTitle(categoryNextTitle) !== normalizeTitle(categoryTitle), 'Shuffle de categoria não avançou para outra faixa. Antes=' + categoryTitle + '; depois=' + categoryNextTitle);
    await page.locator('#pbar .pw-controls button[aria-label="Beat anterior"]').click({ timeout: 7000 });
    await page.waitForFunction(expected => { const norm = value => String(value || '').normalize('NFKC').replace(/\s+/g,' ').trim().toLocaleLowerCase('pt-BR'); return norm(document.querySelector('#pwn')?.textContent) === norm(expected); }, categoryTitle, { timeout: 7000 });
    actions.push({ action: 'playlist:category-shuffle-next-previous', result: 'passed', previousBeat: cleanText(categoryTitle), nextBeat: cleanText(categoryNextTitle) });

    // Verify the shared live-stage favorite store still supports removing a second favorite.
    await stageFavoriteToggle.click({ timeout: 7000 });
    await waitFor(page, () => !!document.querySelector('#bq .rima-v43-favlist') && getComputedStyle(document.querySelector('#bq .rima-v43-favlist')).display !== 'none', null, 'stage-favorites-restored-for-remove', 6000);
    const stageSecondHeart = page.locator('#bq .rima-v43-fav-row[data-key="' + favoriteKey2 + '"] [data-v43-heart]');
    await stageSecondHeart.waitFor({ state: 'visible', timeout: 6000 });
    await stageSecondHeart.click({ timeout: 6000 });
    await checkFavoriteStore(page, favoriteKey2, false, 'favorites:remove-from-stage');
    actions.push({ action: 'favorites:remove-from-live-stage', result: 'removed', key: favoriteKey2 });
    await stageFavoriteToggle.click({ timeout: 7000 }); await page.waitForTimeout(100);

    // Stage Back must restore step 2 and its catalog, not a blank/hidden page.
    await click(page, '#lv .bk', actions, 'navigation:stage-back');
    await waitFor(page, () => {
      const setup = document.querySelector('#train-step-2');
      return !!setup && !setup.hidden && setup.getBoundingClientRect().width > 0 && getComputedStyle(setup).display !== 'none';
    }, null, 'step2-restored-after-stage', 9000);
    await page.waitForFunction(() => {
      const bar = document.querySelector('#pbar');
      return !document.body.classList.contains('rima-v93-live-stage-player') &&
        (!bar || getComputedStyle(bar).display === 'none' || bar.getBoundingClientRect().width === 0);
    }, null, { timeout: 4000 });
    actions.push({ action: 'player:hidden-outside-live-stage', result: 'hidden' });
    assertOk(await page.locator('#bp .bsl .bi').count() >= 3, 'Navegação: lista de beats desapareceu ao retornar do palco.');
    await click(page, '#bp .rima-v43-toggle', actions, 'favorites:verify-stage-removal-in-setup');
    await waitFor(page, () => !!document.querySelector('#bp .rima-v43-favlist') && getComputedStyle(document.querySelector('#bp .rima-v43-favlist')).display !== 'none', null, 'setup-favorites-after-stage-removal', 6000);
    await waitFor(page, keys => { const rows = Array.from(document.querySelectorAll('#bp .rima-v43-fav-row')); const current = rows.map(row => row.getAttribute('data-key')); return current.includes(keys.first) && !current.includes(keys.second); }, { first: favoriteKey1, second: favoriteKey2 }, 'favorites-stage-removal-sync', 6000);
    const setupFavoriteKeys = await page.locator('#bp .rima-v43-fav-row').evaluateAll(rows => rows.map(row => row.getAttribute('data-key')));
    assertOk(setupFavoriteKeys.includes(favoriteKey1) && !setupFavoriteKeys.includes(favoriteKey2), 'APP_DEFECT:FAVORITES_SYNC: remoção no palco não sincronizou com a configuração. ' + JSON.stringify(setupFavoriteKeys));
    actions.push({ action: 'favorites:stage-removal-synced-to-setup', result: 'passed', remaining: setupFavoriteKeys });
    await click(page, '#bp .rima-v43-toggle', actions, 'favorites:close-setup-after-sync');

    // 10) Aulas: every persona opens a lesson, launches its live drill, and returns.
    await click(page, 'nav button[data-i="1"]', actions, 'aulas:open-tab');
    await waitFor(page, () => {
      const panel = document.querySelector('#al');
      return !!panel && panel.getBoundingClientRect().width > 0;
    }, null, 'aulas-visible', 8000);
    const lessonCards = page.locator('#al details');
    const lessonCount = await lessonCards.count();
    assertOk(lessonCount > 0, 'Aulas: nenhuma aula disponível.');
    const lesson = lessonCards.nth((bot - 1) % lessonCount);
    const lessonTitle = cleanText(await lesson.locator('summary').innerText());
    await lesson.locator('summary').click({ timeout: 7000 });
    const lessonButton = lesson.locator('button').first();
    await lessonButton.waitFor({ state: 'visible', timeout: 7000 });
    await lessonButton.click({ timeout: 7000 });
    await waitFor(page, () => {
      const live = document.querySelector('#lv');
      return !!live && !live.hidden;
    }, null, 'lesson-live-drill-open', 10000);
    assertOk(await page.locator('#lv #stg').isVisible(), 'Aulas: a aula não abriu o treino ao vivo.');
    actions.push({ action: 'aulas:lesson-to-live-drill', result: 'passed', lesson: lessonTitle });
    await capture(page, bot, 'aulas-drill', persona);
    await click(page, '#lv .bk', actions, 'aulas:drill-back');
    await waitFor(page, () => {
      const nav = document.querySelector('nav button[data-i="1"]');
      return !!document.querySelector('#lv').hidden && !!nav && nav.classList.contains('on');
    }, null, 'lesson-returned-to-aulas', 8000);
    actions.push({ action: 'aulas:live-drill-return', result: 'passed' });

    // 11) Batalha - Contra o app: all personas start, interact, and return.
    await click(page, 'nav button[data-i="2"]', actions, 'battle:open-tab');
    await waitFor(page, () => {
      const panel = document.querySelector('#bt');
      return !!panel && panel.getBoundingClientRect().width > 0 && panel.textContent.includes('Batalha');
    }, null, 'battle-tab-visible', 8000);
    let battleOptions = page.locator('#bt .mc');
    assertOk(await battleOptions.count() >= 2, 'Batalha: não há as duas opções de modalidade.');
    const contraText = cleanText(await battleOptions.nth(0).innerText());
    await battleOptions.nth(0).click({ timeout: 7000 });
    await click(page, '#bt .go', actions, 'battle:contra-app-start');
    await page.waitForSelector('#bt .stage', { state: 'visible', timeout: 9000 });
    const soloStageText = cleanText(await page.locator('#bt .stage').innerText());
    assertOk(soloStageText.length > 0, 'Batalha Contra o app: palco vazio.');
    actions.push({ action: 'battle:contra-app-stage', result: 'opened', mode: contraText });
    await page.screenshot({ path: path.join(screenshotDir, 'persona-' + String(bot).padStart(2, '0') + '-battle-app.png'), animations: 'disabled', fullPage: false });
    screenshots.push('persona-' + String(bot).padStart(2, '0') + '-battle-app.png');
    await click(page, '#bt .bk', actions, 'battle:contra-app-back-to-setup');
    await waitVisible(page, '#bt .go', 'battle setup after contra app');
    await click(page, '#bt .bk', actions, 'battle:contra-app-back-to-menu');
    await page.waitForTimeout(100);

    // 12) Batalha - Com um amigo: identify both names, start the round, and return.
    battleOptions = page.locator('#bt .mc');
    assertOk(await battleOptions.count() >= 2, 'Batalha: opções não foram restauradas após voltar.');
    const friendText = cleanText(await battleOptions.nth(1).innerText());
    await battleOptions.nth(1).click({ timeout: 7000 });
    await page.locator('#n1').waitFor({ state: 'visible', timeout: 7000 });
    await page.locator('#n1').fill('MC Aurora ' + bot);
    await page.locator('#n2').fill('MC Rima ' + bot);
    await click(page, '#bt .go', actions, 'battle:friend-start');
    await page.waitForSelector('#bt .stage', { state: 'visible', timeout: 9000 });
    const friendStageText = cleanText(await page.locator('#bt .stage').innerText());
    assertOk(friendStageText.includes('MC Aurora ' + bot) && friendStageText.includes('MC Rima ' + bot), 'Batalha com amigo: nomes dos dois MCs não chegaram ao palco.');
    const valendo = page.locator('#bt .stage button').filter({ hasText: 'Valendo' }).first();
    await valendo.waitFor({ state: 'visible', timeout: 7000 });
    await valendo.click({ timeout: 7000 });
    actions.push({ action: 'battle:friend-round-start', result: 'clicked', mode: friendText });
    await page.screenshot({ path: path.join(screenshotDir, 'persona-' + String(bot).padStart(2, '0') + '-battle-friend.png'), animations: 'disabled', fullPage: false });
    screenshots.push('persona-' + String(bot).padStart(2, '0') + '-battle-friend.png');
    await click(page, '#bt .bk', actions, 'battle:friend-back-to-setup');
    await waitVisible(page, '#n1', 'battle friend setup restored');
    await click(page, '#bt .bk', actions, 'battle:friend-back-to-menu');
    await click(page, 'nav button[data-i="0"]', actions, 'navigation:return-to-training');
    await waitFor(page, () => {
      const step = document.querySelector('#train-step-2');
      return !!step && !step.hidden && document.querySelector('nav button[data-i="0"]').classList.contains('on');
    }, null, 'training-restored-after-battle', 9000);

    // 13) Final consistency: no uncaught app errors and persisted favorites are countable.
    metrics.favoritesAtEnd = await page.evaluate(() => {
      try { return JSON.parse(localStorage.getItem('rimalab_favorites_v29') || '[]').length; } catch (_) { return -1; }
    });
    assertOk(metrics.favoritesAtEnd >= 1, 'Favoritos: os itens não persistiram após navegar por Aulas e Batalha.');
    assertOk(errors.length === 0, 'Erros JavaScript/navegador: ' + JSON.stringify(errors));
    assertOk(visualDefects.length === 0, 'Defeitos de destaque visual: ' + JSON.stringify(visualDefects));
    const finalVisual = await inspectVisual(page, 'training-restored-final');
    visual.push(finalVisual);
    persona.ok = true;
    globalCounters.passed += 1;
    console.log('UX2_PERSONA_OK ' + bot + '/50 ' + JSON.stringify({
      mode: persona.mode, category: category, viewport: persona.viewport,
      actions: actions.length, downloads: metrics.downloadLatenciesMs,
      offlineReads: metrics.localReadsAfter - metrics.localReadsBefore,
      screenshots: screenshots.length
    }));
  } catch (error) {
    const message = String(error && error.stack || error);
    persona.ok = false;
    persona.failure = String(error && error.message || error);
    persona.failureDetails = message.slice(0, 5000);
    const interactionDiagnostic = await diagnoseInteractionFailure(page, error).catch(() => null);
    if (interactionDiagnostic) persona.interactionDiagnostics = interactionDiagnostic;
    const interactionAppDefect = !!(interactionDiagnostic &&
      (interactionDiagnostic.expectedPlayerButHidden || interactionDiagnostic.targetObscured));
    if (interactionAppDefect) {
      const reason = interactionDiagnostic.expectedPlayerButHidden
        ? 'player persistente oculto durante palco ao vivo com beat selecionado'
        : 'controle visível interceptado por outro elemento na área de toque';
      persona.failure = 'APP_DEFECT:INTERACTION: ' + reason;
      persona.failureType = 'app-defect';
      appFailures.push(persona.failure + ' ' + JSON.stringify(interactionDiagnostic).slice(0, 2200));
    } else if (error && error.auditCategory === 'visual') {
      persona.failureType = 'visual-defect';
      if (Array.isArray(error.visualDefects)) visualDefects.push(...error.visualDefects);
      if (error.visualSnapshot) visual.push(error.visualSnapshot);
      appFailures.push('APP_DEFECT:VISUAL: ' + persona.failure);
    } else if (persona.failure.startsWith('SIMULATOR_FIXTURE:')) {
      persona.failureType = 'simulator-fixture'; simulatorFailures.push(persona.failure);
    } else if (persona.failure.startsWith('APP_DEFECT:')) {
      persona.failureType = 'app-defect'; appFailures.push(persona.failure);
    } else if (visualDefects.length) {
      persona.failureType = 'visual-defect';
      appFailures.push(...visualDefects.map(item => 'APP_DEFECT:VISUAL: ' + item));
    } else if (errors.length) {
      persona.failureType = 'app-javascript';
      appFailures.push('APP_DEFECT:JAVASCRIPT: ' + JSON.stringify(errors));
    } else {
      persona.failureType = 'test-harness';
      testHarnessFailures.push(persona.failure);
    }
    globalCounters.failed += 1;
    try {
      await page.screenshot({
        path: path.join(screenshotDir, 'persona-' + String(bot).padStart(2, '0') + '-failure.png'),
        animations: 'disabled',
        fullPage: false
      });
      screenshots.push('persona-' + String(bot).padStart(2, '0') + '-failure.png');
    } catch (_) {}
    console.error('UX2_PERSONA_FAIL ' + JSON.stringify({
      bot: bot, viewport: persona.viewport, mode: persona.mode, failureType: persona.failureType,
      category: persona.category, failure: persona.failure,
      completedActions: actions, errors: errors, visualDefects: visualDefects
    }));
  } finally {
    persona.actionCount = actions.length;
    persona.errorCount = errors.length;
    persona.visualDefectCount = visualDefects.length;
    globalCounters.actions += actions.length;
    globalCounters.screenshots += screenshots.length;
    await context.close().catch(() => {});
  }
  return persona;
}

(async () => {
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const counters = { passed: 0, failed: 0, actions: 0, screenshots: 0 };
  const personas = [];
  const startedAt = new Date().toISOString();
  try {
    for (let bot = 1; bot <= 50; bot++) {
      const result = await runPersona(browser, bot, counters);
      personas.push(result);
    }
  } finally {
    await browser.close();
  }
  const summary = {
    suite: 'Rima Lab UX V2 - 50 complete isolated personas',
    seed: SEED,
    startedAt: startedAt,
    completedAt: new Date().toISOString(),
    attempted: personas.length,
    passed: personas.filter(p => p.ok).length,
    failed: personas.filter(p => !p.ok).length,
    totalActions: counters.actions,
    totalScreenshots: counters.screenshots,
    simulatorFailureCount: personas.reduce((n, p) => n + (p.simulatorFailures ? p.simulatorFailures.length : 0), 0),
    appFailureCount: personas.reduce((n, p) => n + (p.appFailures ? p.appFailures.length : 0), 0),
    testHarnessFailureCount: personas.reduce((n, p) => n + (p.testHarnessFailures ? p.testHarnessFailures.length : 0), 0),
    categoriesCovered: Array.from(new Set(personas.map(p => p.category))),
    modesCovered: Array.from(new Set(personas.map(p => p.mode))),
    coverage: {
      trainingModeSelection: personas.filter(p => p.actions.some(a => a.action === 'training:select-mode')).length,
      catalogCategorySelection: personas.filter(p => p.actions.some(a => a.action === 'catalog:select-category')).length,
      licensedBeatSelection: personas.filter(p => p.actions.some(a => a.action === 'catalog:select-beat-1') && p.actions.some(a => a.action === 'catalog:select-beat-2')).length,
      twoFavoritesAdded: personas.filter(p => p.actions.some(a => a.action === 'favorites:add-first') && p.actions.some(a => a.action === 'favorites:add-second')).length,
      favoritesRemoveAndReAdd: personas.filter(p => p.actions.some(a => a.action === 'favorites:remove-from-playlist') && p.actions.some(a => a.action === 'favorites:re-add-to-queue')).length,
      favoritesListOpen: personas.filter(p => p.actions.some(a => a.action === 'favorites:open-list')).length,
      categoryDownload: personas.filter(p => p.actions.some(a => a.action === 'download:category-row')).length,
      categoryDownloadBusyFeedback: personas.filter(p => p.actions.some(a => a.action === 'download:category-row' && a.busyFeedback === true)).length,
      favoritesDownload: personas.filter(p => p.actions.some(a => a.action === 'download:favorites-row')).length,
      favoritesDownloadBusyFeedback: personas.filter(p => p.actions.some(a => a.action === 'download:favorites-row' && a.busyFeedback === true)).length,
      downloadLatencyRecorded: personas.filter(p => Array.isArray(p.metrics.downloadLatenciesMs) && p.metrics.downloadLatenciesMs.length >= 2 && p.metrics.downloadLatenciesMs.every(ms => ms <= 500)).length,
      offlinePlayback: personas.filter(p => p.actions.some(a => a.action === 'offline:play-saved-track-without-network')).length,
      offlineAudioStartupFast: personas.filter(p => p.actions.some(a => a.action === 'offline:play-saved-track-without-network' && a.latencyMs <= 2000)).length,
      playerVisibleAfterOfflinePlayback: personas.filter(p => p.actions.some(a => a.action === 'player:visible-after-offline-playback')).length,
      favoritesPlaylistStart: personas.filter(p => p.actions.some(a => a.action === 'playlist:favorites-start')).length,
      categoryQueueStart: personas.filter(p => p.actions.some(a => a.action === 'playlist:category-queue-start')).length,
      favoritesShuffleNextPrevious: personas.filter(p => p.actions.some(a => a.action === 'playlist:favorites-shuffle-next-previous')).length,
      failedFavoriteAutoSkip: personas.filter(p => p.actions.some(a => a.action === 'playlist:failed-favorite-auto-skip' && a.latencyMs <= 3000)).length,
      repeatCycle: personas.filter(p => p.actions.some(a => a.action === 'playlist:repeat-one-all-off' && Array.isArray(a.states) && a.states.length === 3)).length,
      categoryPlaylistShuffleNextPrevious: personas.filter(p => p.actions.some(a => a.action === 'playlist:category-shuffle-next-previous')).length,
      playerPlayPause: personas.filter(p => p.actions.some(a => a.action === 'player:play-pause')).length,
      playerSeekForwardBack: personas.filter(p => p.actions.some(a => a.action === 'player:seek-forward-back')).length,
      bpmReadOnlyPolicy: personas.filter(p => p.actions.some(a => a.action === 'bpm:real-audio-read-only-policy')).length,
      rhymeHintsContent: personas.filter(p => p.actions.some(a => a.action === 'hints:enable') && p.actions.some(a => a.action === 'hints:disable')).length,
      orientationRoundTrip: personas.filter(p => p.actions.some(a => a.action === 'orientation:portrait-landscape-roundtrip')).length,
      stageFavoritesSync: personas.filter(p => p.actions.some(a => a.action === 'favorites:sync-setup-to-stage') && p.actions.some(a => a.action === 'favorites:remove-from-live-stage')).length,
      favoriteRemovalSyncedToSetup: personas.filter(p => p.actions.some(a => a.action === 'favorites:stage-removal-synced-to-setup')).length,
      landscapeHitTargets: personas.filter(p => p.actions.some(a => a.action === 'landscape:hit-targets-v89-v90')).length,
      landscapeSelectorIsolation: personas.filter(p => p.actions.some(a => a.action === 'landscape:selector-columns-isolated')).length,
      landscapeListScroll: personas.filter(p => p.actions.some(a => a.action === 'landscape:list-scroll')).length,
      stageWordScaleStable: personas.filter(p => p.actions.some(a => a.action === 'stage:word-scale-stable')).length,
      failedCategoryAutoSkip: personas.filter(p => p.actions.some(a => a.action === 'playlist:failed-category-auto-skip' && a.latencyMs <= 3000)).length,
      stageBack: personas.filter(p => p.actions.some(a => a.action === 'navigation:stage-back')).length,
      aulasLessonToDrill: personas.filter(p => p.actions.some(a => a.action === 'aulas:lesson-to-live-drill')).length,
      aulasReturn: personas.filter(p => p.actions.some(a => a.action === 'aulas:live-drill-return')).length,
      battleAgainstAppStartAndBack: personas.filter(p => p.actions.some(a => a.action === 'battle:contra-app-stage') && p.actions.some(a => a.action === 'battle:contra-app-back-to-menu')).length,
      battleWithFriendRoundAndBack: personas.filter(p => p.actions.some(a => a.action === 'battle:friend-round-start') && p.actions.some(a => a.action === 'battle:friend-back-to-menu')).length,
      trainingReturn: personas.filter(p => p.actions.some(a => a.action === 'navigation:return-to-training')).length,
      javascriptErrorsClean: personas.filter(p => p.errorCount === 0).length,
      visualDefectsClean: personas.filter(p => p.visualDefectCount === 0).length,
      visualGeometrySnapshots: personas.filter(p => p.visual.filter(v => v && v.viewport).length >= 5).length,
      screenshotEvidence: personas.filter(p => p.screenshots.length >= 6).length
    },
    personas: personas
  };
  fs.writeFileSync(reportPath, JSON.stringify(summary, null, 2));
  const gallery = [
    '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Rima Lab UX V2 - Screenshots</title>',
    '<style>body{font:14px system-ui;background:#111;color:#eee;margin:20px}h1{font-size:22px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}.card{background:#222;padding:10px;border-radius:8px}.card img{width:100%;height:auto;display:block}.muted{color:#aaa}</style>',
    '<h1>Rima Lab UX V2 — capturas das 50 personas</h1><p class="muted">Simulação Chromium; áudio e ponte nativa são fixtures.</p><div class="grid">',
    personas.flatMap(p => p.screenshots.map(file =>
      '<div class="card"><b>Bot ' + p.bot + ' · ' + file.replace(/^.*?-/, '') + '</b><img loading="lazy" src="' + file + '"><p class="muted">' +
      (p.ok ? 'PASS' : 'FAIL') + ' · ' + p.mode.replace(/</g, '&lt;') + ' · ' + p.category + '</p></div>'
    )).join(''),
    '</div></html>'
  ].join('');
  fs.writeFileSync(path.join(screenshotDir, 'index.html'), gallery);

  console.log('UX2_REPORT_WRITTEN ' + reportPath);
  console.log('UX2_SUMMARY ' + JSON.stringify({
    attempted: summary.attempted, passed: summary.passed, failed: summary.failed,
    totalActions: summary.totalActions, totalScreenshots: summary.totalScreenshots,
    appFailureCount: summary.appFailureCount, simulatorFailureCount: summary.simulatorFailureCount, testHarnessFailureCount: summary.testHarnessFailureCount,
    coverage: summary.coverage
  }));
  if (summary.attempted !== 50 || summary.passed !== 50 || summary.failed !== 0 || summary.appFailureCount !== 0 || summary.simulatorFailureCount !== 0 || summary.testHarnessFailureCount !== 0 || summary.categoriesCovered.length !== 3 || summary.modesCovered.length < 5) {
    console.error('UX2_BATTERY_FAILED ' + JSON.stringify(summary));
    process.exit(1);
  }
  for (const [feature, count] of Object.entries(summary.coverage)) {
    if (count !== 50) {
      console.error('UX2_COVERAGE_GAP ' + feature + ': ' + count + '/50');
      process.exit(1);
    }
  }
  console.log('UX2_BATTERY_OK: 50/50 personas concluíram todos os fluxos obrigatórios; relatório e screenshots gerados.');
})().catch(error => {
  console.error('UX2_FATAL ' + String(error && error.stack || error));
  process.exit(1);
});
