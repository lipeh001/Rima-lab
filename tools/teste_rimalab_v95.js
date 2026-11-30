'use strict';
const fs=require('fs'),path=require('path');
const root=path.resolve(process.argv[2]||'.');
const p=path.join(root,'app/src/main/assets/rima-lab.html');
const h=fs.readFileSync(p,'utf8');
function ok(v,m){if(!v)throw Error('V95_TEST_FAIL: '+m)}
ok((h.match(/rimalab-v95-player-queue-recovery-stable-word/g)||[]).length===1,'V95 CSS marker once');
ok(h.includes('body.pl:not(.sy).rima-v93-live-stage-player #pbar'),'player override must outrank legacy live-hidden CSS');
ok(h.includes('window.rimaV41AdvanceFailedTrack=advanceFailedTrack'),'queue-aware failure recovery exported');
ok(h.includes('failedQueueKeys.add(String(key||\'\'))'),'failed keys tracked to prevent loops');
ok(h.includes('setTimeout(()=>rej(new Error(\'tempo de carregamento excedido\')),12000)'),'audio timeout bounded at 12 seconds');
ok(h.includes('setTimeout(()=>rej(new Error(\'tempo de recuperação excedido\')),8000)'),'saved retry timeout bounded at 8 seconds');
ok(h.includes("w.classList.add('rima-v95-word-content');w.style.removeProperty('font-size');"),'wWord no longer sets transient oversized font');
ok(h.includes("if(e.classList.contains('rima-v95-word-content')){e.style.removeProperty('font-size');return;}"),'legacy fit observer does not resize actual words');
ok(h.includes('touch-action:pan-y!important;pointer-events:auto!important'),'landscape list retains vertical touch scroll');
ok(h.includes('const q=td/br,k=Math.ceil(q-0.02);if(k>=1&&k-q<=.52)td=k*br'),'detected downbeat is never rounded backwards by a full early beat');
console.log('V95_TEST_OK: player, bounded queue recovery, stable word typography and landscape scrolling.');
