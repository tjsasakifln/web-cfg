// Exercises the actual hosted OpenCAD WASM under the artifact's real CSP.
import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, readdir, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
import { serveCad } from './server.mjs';

const requested = process.argv[2];
const local = requested?.startsWith('http') ? null : await serveCad(requested || '_site');
const base = local?.base || requested;
const output = path.resolve(process.env.CAD_EVIDENCE || 'build/reports/cad');
await mkdir(output, { recursive:true });
const downloads = await mkdtemp(path.join(tmpdir(), 'confenge-opencad-'));
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || '/usr/bin/chromium',
  headless:true,
  args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],
  defaultViewport:{width:1440,height:1000},
});
const passed = [];
const pass = name => { passed.push(name); console.log('CAD PASS: ' + name); };
let page;
const errors = [], violations = [], external = [], consoleMessages = [], network = [];
try {
  page = await browser.newPage();
  page.on('pageerror', error => errors.push(String(error)));
  page.on('console', message => {
    if (['error','warn'].includes(message.type())) consoleMessages.push(message.text());
    if (/panicked|Buffer is not mapped/.test(message.text())) errors.push(message.text());
  });
  await page.exposeFunction('cadViolation', v => violations.push(v));
  await page.evaluateOnNewDocument(() => {
    window.addEventListener('securitypolicyviolation', e => window.cadViolation({ directive:e.effectiveDirective, blocked:e.blockedURI }));
  });
  page.on('response',response=>{if(response.status()>=400)network.push({url:response.url(),status:response.status()});});
  page.on('requestfailed',request=>network.push({url:request.url(),failure:request.failure()?.errorText}));
  page.on('workercreated',worker=>network.push({worker:worker.url()}));
  page.on('request', request => {
    const url = new URL(request.url());
    if (request.frame()?.url().includes('/cad/editor/') && /^https?:/.test(url.protocol) && url.origin !== new URL(base).origin) external.push(url.origin);
  });
  // Stub only wallet configuration. Let module workers and WASM load normally.
  const fixtureCdp=await page.createCDPSession();
  await fixtureCdp.send('Fetch.enable',{patterns:[{urlPattern:'*/api/web/tool-credits?op=config*',requestStage:'Request'}]});
  fixtureCdp.on('Fetch.requestPaused',event=>{
    void fixtureCdp.send('Fetch.fulfillRequest',{requestId:event.requestId,responseCode:200,
      responseHeaders:[{name:'Content-Type',value:'application/json'}],
      body:Buffer.from('{"enabled":false}').toString('base64')}).catch(error=>errors.push(String(error)));
  });
  const cdp = await browser.target().createCDPSession();
  await cdp.send('Browser.setDownloadBehavior', {behavior:'allow', downloadPath:downloads, eventsEnabled:true});
  assert.equal((await page.goto(new URL('/cad/',base).href)).status(),200);
  const input = await page.waitForSelector('[data-file]');
  const invalid = path.join(downloads,'invalido.dwg');
  await writeFile(invalid,'not a DWG');
  const corrupt = path.join(downloads,'corrompido.dwg');
  const damaged = Buffer.alloc(128);
  damaged.write('AC1032');
  await writeFile(corrupt,damaged);
  await input.uploadFile(invalid);
  await page.waitForSelector('.cad-status[data-error="true"]');
  assert.equal(await page.$('#cad-editor iframe'),null);
  pass('invalid DWG refused before loading the engine');
  await input.uploadFile(path.resolve('cad/exemplo.dwg'));
  // The invitation must be the topmost target while the engine downloads.
  const invitation = await page.waitForFunction(() => {
    const link = document.querySelector('.cad-loading:not([hidden]) a[data-event-name="whatsapp_click"]');
    if (!link) return null;
    const box = link.getBoundingClientRect();
    return { top: document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2) === link,
      href: link.href, target: link.target, rel: link.rel };
  }, {timeout:15000}).then(handle => handle.jsonValue());
  assert.equal(invitation.top, true, 'The loading shield must not cover the contact link.');
  assert.match(invitation.href, /^https:\/\/wa\.me\//);
  assert.equal(invitation.target, '_blank'); assert.match(invitation.rel, /noopener/);
  pass('loading invitation is reachable while the engine loads');
  await page.waitForFunction(() => !document.querySelector('[data-save]').hidden && document.querySelector('#cad-editor').getAttribute('aria-busy')==='false', {timeout:240000});
  assert.equal(await page.$eval('.cad-loading',element=>element.hidden),true);
  const frame = await (await page.$('#cad-editor iframe')).contentFrame();
  const raw = request => frame.evaluate(request => window.ocsControl.request(request), request);
  const state = () => raw({op:'state'});
  const active = data => data.documents.find(d=>d.id===data.document_id);
  const act = async request => {
    const before = await state();
    const reply = await raw({...request,request_id:crypto.randomUUID(),document_id:before.document_id,revision:before.revision});
    assert.equal(reply.ok,true,JSON.stringify(reply)); return reply;
  };
  const initial = await state();
  assert.equal(path.basename(active(initial).path),'exemplo.dwg');
  assert.equal(await page.$eval('.cad-name',element=>element.textContent),'exemplo.dwg');
  const count = (await raw({op:'entities'})).total;
  assert(count>0);
  assert.equal(await frame.evaluate(()=>document.fullscreenEnabled),false);
  const identity = await page.$eval('.cad-brand',img=>({alt:img.alt,loaded:img.naturalWidth>0}));
  assert(identity.loaded); assert.match(identity.alt,/CONFENGE/);
  pass('real DWG opens in branded local OpenCAD');

  // The CI browser explicitly uses SwiftShader. The page replaces the engine's
  // warning, which covered the drawing, with a line of its own.
  await page.waitForFunction(()=>/desenhos grandes podem responder devagar/.test(document.querySelector('.cad-status').textContent),{timeout:15000});
  const afterWarning=await state();
  assert.notEqual(afterWarning.modal,'GpuWarning');
  assert(!afterWarning.tool_windows.includes('GpuWarning'));
  pass('software-rendering warning leaves the drawing in view');

  await act({op:'run',cmd:'LINE 6500,1000 7200,1900'});
  assert.equal((await raw({op:'entities'})).total,count+1);
  const currentId=(await state()).document_id;
  await input.uploadFile(corrupt);
  await page.waitForSelector('.cad-status[data-error="true"]');
  assert.equal((await state()).document_id,currentId);
  assert.equal((await raw({op:'entities'})).total,count+1);
  assert.equal(active(await state()).dirty,true);
  assert.match(await page.$eval('.cad-status',element=>element.textContent),
    /^Não foi possível abrir este desenho \(DWG 2018\)\. No seu programa de CAD, salve uma cópia como DWG 2000 a 2018 ou DXF.*Pedir ajuda pelo WhatsApp$/);
  assert.equal(await page.$eval('.cad-status a',link=>link.dataset.ctaId),'cad-open-failed-help');
  pass('native parser rejection of a corrupted second DWG preserves edited drawing');
  const recovery=await state();
  assert(recovery.modal==='Recovery'||recovery.tool_windows?.at(-1)==='Recovery',
    'Expected the native report for the corrupted drawing');
  await act({op:'action',name:'close_modal'});
  const afterRecovery=await state();
  assert.notEqual(afterRecovery.modal,'Recovery');
  assert(!afterRecovery.tool_windows.includes('Recovery'));

  const canvas=await frame.waitForSelector('canvas');
  // Await the actual fit operation so its camera change cannot masquerade as pan.
  await act({op:'action',name:'zoom_extents'});
  const bounds=await canvas.boundingBox();
  const x=bounds.x+bounds.width*.52,y=bounds.y+bounds.height*.56;
  const scroll=await page.evaluate(()=>window.scrollY);
  const camera=(await state()).camera;
  await page.mouse.move(x,y); await page.mouse.down({button:'middle'});
  await page.mouse.move(x+85,y+65,{steps:8}); await page.mouse.up({button:'middle'});
  await page.waitForFunction(()=>document.querySelector('#cad-editor').classList.contains('cad-working'));
  assert.equal(await page.evaluate(()=>window.scrollY),scroll);
  assert.notDeepEqual((await state()).camera,camera);
  pass('middle-button pan moves drawing without scrolling the page');
  await page.click('[data-expand]');
  assert.equal(await page.$eval('.cad-status',element=>element.dataset.error),'false');
  assert.equal(await page.$eval('.cad-status',element=>element.textContent),'Continue a edição do desenho.');
  await page.keyboard.type('L'); await page.keyboard.press('Escape');
  assert(await page.$eval('#cad-editor',el=>el.classList.contains('cad-expanded')));
  assert.equal((await raw({op:'entities'})).total,count+1);
  await page.screenshot({path:path.join(output,'desktop-editor.png')});
  await page.click('[data-expand]'); await page.click('[data-page]');
  assert.equal(await page.$eval('[data-page]',el=>el.textContent),'Retomar edição');
  await page.click('[data-page]');
  assert.equal((await state()).document_id,currentId);
  pass('Escape, expanded view and return to page preserve the drawing');

  // Between 1024px and 1239px the commands used to cover the file name.
  const topBar=()=>page.evaluate(()=>{
    const box=selector=>{const r=document.querySelector(`#cad-editor ${selector}`).getBoundingClientRect();
      return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width};};
    return {bar:box('.cad-bar'),name:box('.cad-doc-text'),actions:box('.cad-actions'),page:box('[data-page]')};
  });
  const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
  for (const expanded of [false,true]) {
    if (expanded) await page.click('[data-expand]');
    for (const width of [768,1024,1100,1239,1240,1440]) {
      await page.setViewport({width,height:800});
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      const {bar,name,actions,page:back}=await topBar();
      const where=`${width}px${expanded?' expanded':''}`;
      assert(name.width>=120,`File name has no room at ${where}: ${name.width}px`);
      assert(!overlap(name,actions)&&!overlap(name,back)&&!overlap(actions,back),`Editor top bar overlaps at ${where}`);
      assert(Math.max(name.right,actions.right,back.right)<=bar.right+1,`Editor top bar overflows at ${where}`);
      if (width===1024||width===768) await page.screenshot({path:path.join(output,`top-bar-${width}${expanded?'-expanded':''}.png`)});
    }
    if (expanded) await page.click('[data-expand]');
  }
  await page.setViewport({width:1440,height:1000});
  pass('file name and commands never overlap from tablet to desktop widths');

  const completed = new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error('DWG download did not complete')),120000);
    cdp.on('Browser.downloadProgress',event=>{
      if(event.state==='completed'){clearTimeout(timer);resolve();}
      else if(event.state==='canceled'){clearTimeout(timer);reject(new Error('DWG download canceled'));}
    });
  });
  await act({op:'run',cmd:'QSAVE'});
  await completed;
  const names=(await readdir(downloads)).filter(name=>name.endsWith('.dwg')&&!['invalido.dwg','corrompido.dwg'].includes(name));
  assert.equal(names.length,1);
  const saved=await readFile(path.join(downloads,names[0]));
  assert.match(saved.subarray(0,6).toString(),/^AC10\d{2}$/);
  assert.equal(active(await state()).dirty,false);
  await input.uploadFile(path.join(downloads,names[0]));
  await page.waitForFunction(()=>document.querySelector('#cad-editor').getAttribute('aria-busy')==='false');
  const after=await state();
  assert.notEqual(after.document_id,currentId);
  assert.equal((await raw({op:'entities'})).total,count+1);
  const lines=await raw({op:'query',type:'Line',detail:'geometry'});
  assert(lines.entities.some(line=>JSON.stringify(line.start)===JSON.stringify([6500,1000,0]) &&
    JSON.stringify(line.end)===JSON.stringify([7200,1900,0])),'Edited line endpoints changed after DWG reopen');
  pass('actual wallet delivery, saved DWG download and reopen keep the added line');

  const beforeCompact=await state();
  await page.setViewport({width:390,height:844});
  const waitForUsefulViewport=()=>frame.waitForFunction(async()=>{
    const state=await window.ocsControl.request({op:'state'});
    const width=document.querySelector('canvas').getBoundingClientRect().width;
    return !state.operation && state.properties_visible===false && state.viewport_size[0]>=width*.7;
  },{timeout:15000});
  await waitForUsefulViewport();
  // Let the host finish its compact-entry adjustment (polled every 700 ms)
  // before the visitor's own menu choice, so the check below isolates the
  // contract instead of racing the adjustment itself.
  await new Promise(resolve=>setTimeout(resolve,1500));
  await waitForUsefulViewport();
  // A native menu choice must survive the host's regular state polling.
  await act({op:'action',name:'toggle_properties'});
  await frame.waitForFunction(async()=>(await window.ocsControl.request({op:'state'})).properties_visible===true,{timeout:15000});
  await new Promise(resolve=>setTimeout(resolve,1600));
  assert.equal((await state()).properties_visible,true,'Host closed manually reopened Properties');
  await act({op:'action',name:'toggle_properties'});
  await waitForUsefulViewport();
  assert.equal((await raw({op:'entities'})).total,count+1);
  const afterCompact=await state();
  assert.equal(afterCompact.document_id,beforeCompact.document_id);
  assert.equal(afterCompact.revision,beforeCompact.revision);
  assert.equal(active(afterCompact).dirty,active(beforeCompact).dirty);
  await page.screenshot({path:path.join(output,'mobile-editor.png')});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
  pass('compact workspace keeps drawing width, geometry and manual panel choices');
  assert.deepEqual(external,[],'Editor requested external resources');
  assert.deepEqual(violations,[],'Actual CSP blocked required resources');
  assert.deepEqual(errors,[]);
  assert.equal((await frame.evaluate(()=>navigator.serviceWorker?.getRegistrations().then(r=>r.length)))||0,0);
  pass('no external requests, service workers, CSP violations or runtime errors');
  await writeFile(path.join(output,'browser-result.json'),JSON.stringify({ok:true,base,passed,download:names[0],bytes:saved.length,entityCount:count+1},null,2)+'\n');
} catch(error) {
  let state;
  if (page) {
    await page.screenshot({path:path.join(output,'failure.png')}).catch(()=>{});
    state=await page.evaluate(async()=>({status:document.querySelector('.cad-status')?.textContent,
      busy:document.querySelector('#cad-editor')?.getAttribute('aria-busy'),
      frames:await Promise.all([...document.querySelectorAll('iframe')].map(async frame=>({src:frame.src,
        text:frame.contentDocument?.body?.innerText,canvas:!!frame.contentDocument?.querySelector('canvas'),
        control:await frame.contentWindow?.ocsControl?.request({op:'state'},{timeoutMs:3000}).catch(error=>({error:String(error)}))})))})).catch(()=>null);
  }
  await writeFile(path.join(output,'browser-result.json'),JSON.stringify({ok:false,base,passed,error:String(error),stack:error.stack,
    state,errors,violations,external,consoleMessages,network},null,2)+'\n');
  throw error;
} finally { await browser.close(); local?.server.close(); }
