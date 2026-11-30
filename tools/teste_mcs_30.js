#!/usr/bin/env node
'use strict';
// 30 scripted MC personas: UI-only browser journeys with varied viewport, choices and repeated transitions.
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const root=path.resolve(process.argv[2]||'.'), html=fs.readFileSync(path.join(root,'app/src/main/assets/rima-lab.html'),'utf8');
const errors=[],results=[];
const shim='<script>(()=>{const m=new Map();Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(String(k),String(v)),removeItem:k=>m.delete(String(k),String(v)),clear:()=>m.clear()}});window.RimaNative={baixar:()=>{},apagar:()=>{},lista:()=>"[]",mediaState:()=>{}}})()</script>';
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  for(let bot=1;bot<=30;bot++){
   const wide=bot%3===0, page=await browser.newPage({viewport:wide?{width:852,height:393}:{width:393,height:852},isMobile:!wide,hasTouch:true});
   const localErrors=[];page.on('pageerror',e=>localErrors.push(String(e)));
   await page.setContent(shim+html,{waitUntil:'domcontentloaded',timeout:30000});
   await page.waitForFunction(()=>{const s=document.querySelector('#rima-splash');return !s||s.classList.contains('done')},{timeout:15000});
   const click=async sel=>{const el=page.locator(sel).first();await el.waitFor({state:'visible',timeout:10000});await el.scrollIntoViewIfNeeded();await el.click({timeout:10000});await page.waitForTimeout(100)};
   await page.waitForSelector('#train-step-1 .go',{timeout:12000});
   await click('#md .mc');await click('#train-step-1 .go');
   await page.waitForFunction(()=>!document.querySelector('#train-step-2').hidden,{timeout:8000});
   // Select different categories and test selector/favorite-list mode.
   const cat=['Boom bap','Trap','Drill'][bot%3];
   const chip=page.locator('#bp .row .tag.chip').filter({hasText:cat}).first();
   if(await chip.count())await chip.click({timeout:10000});
   await page.waitForTimeout(120);
   const toggle=page.locator('#bp .rima-v43-toggle').first();
   if(bot%4===0&&await toggle.count()){await toggle.click({timeout:10000});await page.waitForTimeout(100);if(await toggle.count())await toggle.click({timeout:10000});}
   const list=page.locator('#bp .bsl .bi .mc').first();
   if(await list.count()){await list.click({timeout:10000});await page.waitForTimeout(250);}
   // Complete setup and test changing the live selector while the stage is open.
   await click('#train-step-2 .training-footer .go');
   await page.waitForFunction(()=>!document.querySelector('#lv').hidden,{timeout:12000});
   for(const c of [['Boom bap','Trap','Drill'][bot%3],['Drill','Boom bap','Trap'][bot%3]]){
    const liveChip=page.locator('#bq .row .tag.chip').filter({hasText:c}).first();
    if(await liveChip.count()){await liveChip.click({timeout:10000});await page.waitForTimeout(120);}
    const liveBeat=page.locator('#bq .bsl .bi .mc').first();
    if(await liveBeat.count()){await liveBeat.click({timeout:10000});await page.waitForTimeout(250);}
   }
   if(bot%5===0){
    const fav=page.locator('#bq .rima-v43-toggle').first();
    if(await fav.count()){await fav.click({timeout:10000});await page.waitForTimeout(100);}
   }
   // Exit stage, re-enter setup and ensure the controls remain responsive.
   await click('#lv .bk');
   await page.waitForFunction(()=>document.querySelector('#lv').hidden,{timeout:10000});
   if(bot%2===0){await click('#train-step-2 .back');await page.waitForTimeout(100);await click('#train-step-1 .go');await page.waitForFunction(()=>!document.querySelector('#train-step-2').hidden,{timeout:8000});}
   if(localErrors.length)errors.push({bot,errors:localErrors});
   results.push({bot,viewport:wide?'landscape':'portrait',category:cat,errors:localErrors.length});
   await page.close();
  }
 } finally {await browser.close();}
 console.log('30 MC SIMULATION RESULTS: '+JSON.stringify(results));
 if(errors.length){console.error('BOT JS ERRORS: '+JSON.stringify(errors));process.exit(1)}
 console.log('30/30 personas completed without uncaught page errors');
})();
