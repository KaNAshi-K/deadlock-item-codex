const {spawn}=require('node:child_process');
const fs=require('node:fs'), os=require('node:os'), path=require('node:path'), assert=require('node:assert/strict');
const delay=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'hero-preview-browser-'));
  const chromePath=process.env.CHROME_PATH||(process.platform==='win32'?'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe':'/usr/bin/google-chrome');
  const chrome=spawn(chromePath,['--headless=new','--disable-gpu','--no-first-run','--no-sandbox','--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
  try{
    let port;for(let i=0;i<100;i++){try{port=fs.readFileSync(path.join(dir,'DevToolsActivePort'),'utf8').split('\n')[0];break}catch{}await delay(200)}
    if(!port)throw Error('browser did not start');
    const pages=await(await fetch('http://127.0.0.1:'+port+'/json')).json();
    const ws=new WebSocket(pages.find(x=>x.type==='page').webSocketDebuggerUrl);
    await new Promise((ok,no)=>{ws.onopen=ok;ws.onerror=no});
    let id=0;const pending=new Map();ws.onmessage=e=>{const v=JSON.parse(e.data);if(v.id&&pending.has(v.id)){pending.get(v.id)(v);pending.delete(v.id)}};
    async function call(method,params={}){const n=++id;ws.send(JSON.stringify({id:n,method,params}));const x=await new Promise(ok=>pending.set(n,ok));if(x.error)throw Error(JSON.stringify(x.error));return x.result}
    async function ev(expression){const x=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(x.exceptionDetails)throw Error(JSON.stringify(x.exceptionDetails));return x.result.value}
    async function screenshot(name){if(!process.env.HERO_SCREENSHOT_DIR)return;const r=await call('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(process.env.HERO_SCREENSHOT_DIR,name),Buffer.from(r.data,'base64'))}
    await call('Page.enable');await call('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    const start=Date.now();await call('Page.navigate',{url:process.env.HERO_PREVIEW_URL||'http://127.0.0.1:8765/deadlock-item-codex/hero-preview/'});
    let ready=false;for(let i=0;i<100;i++){if(await ev("document.querySelectorAll('.hero-card').length>0")){ready=true;break}await delay(100)}if(!ready)throw Error('Hero preview failed to load; start the local server');
    const loadMs=Date.now()-start;
    const initial=await ev("({cards:document.querySelectorAll('.hero-card').length,total:Number(document.querySelector('#total-count').textContent),overflow:document.documentElement.scrollWidth>innerWidth,href:document.querySelector('a.nav').getAttribute('href')})");
    assert.equal(initial.cards,12);assert.ok(initial.total>12);assert.equal(initial.overflow,false);assert.equal(initial.href,'../docs/index.html');
    assert.equal(await ev("fetch('../docs/index.html').then(r=>r.status)"),200);
    const focusSearch=await ev("(()=>{let s=document.querySelector('#hero-search');s.focus();s.value='Demo hero 02';s.dispatchEvent(new Event('input',{bubbles:true}));return {count:document.querySelectorAll('.hero-card').length,focus:document.activeElement===s,text:document.querySelector('.hero-card h3').textContent}})()");
    assert.deepEqual(focusSearch,{count:1,focus:true,text:'Demo hero 02'});
    const empty=await ev("(()=>{let s=document.querySelector('#hero-search');s.value='not-a-real-hero';s.dispatchEvent(new Event('input',{bubbles:true}));return document.querySelector('#status').textContent})()");assert.ok(empty.includes('No heroes match'));
    await ev("(()=>{let s=document.querySelector('#hero-search');s.value='';s.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('.hero-card').focus()})()");
    await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',text:'\r',unmodifiedText:'\r',windowsVirtualKeyCode:13});await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
    const selected=await ev("({focus:document.activeElement.classList.contains('hero-card'),name:document.querySelector('.detail-head h2').textContent})");assert.equal(selected.focus,true);assert.equal(selected.name,'Demo hero 01');
    await ev("document.querySelector('.ability summary').click()");const details=await ev("document.querySelector('#detail').textContent");assert.ok(details.includes('Cooldown: Unknown'));assert.ok(details.includes('formula not calculated'));assert.ok(details.includes('Example upgrade description'));await screenshot('hero-desktop.png');
    await ev("document.querySelector('#next-page').focus();document.querySelector('#next-page').click()");assert.equal(await ev("document.querySelector('#page-status').textContent"),'Page 2 of '+Math.ceil(initial.total/12));assert.equal(await ev("document.activeElement.id"),'next-page');
    await call('Emulation.setDeviceMetricsOverride',{width:768,height:1024,deviceScaleFactor:1,mobile:false});await delay(150);const tablet=await ev('({width:innerWidth,scrollWidth:document.documentElement.scrollWidth})');assert.ok(tablet.scrollWidth<=tablet.width);
    await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await ev('scrollTo(0,0)');await delay(150);const mobile=await ev('({width:innerWidth,scrollWidth:document.documentElement.scrollWidth})');assert.ok(mobile.scrollWidth<=mobile.width);await screenshot('hero-mobile.png');
    await call('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});assert.equal(await ev("matchMedia('(prefers-reduced-motion: reduce)').matches"),true);assert.equal(await ev("getComputedStyle(document.querySelector('.hero-card')).transitionDuration"),'0s');
    await call('Page.addScriptToEvaluateOnNewDocument',{source:`window.fetch=async()=>new Response(JSON.stringify({schema_version:1,demo:true,heroes:[{id:1,name:'Fixture',base_stats:[],abilities:[{id:1,name:'Missing details'}],provenance:{source:'Synthetic'}},{id:null,name:'Malformed',base_stats:[],abilities:[],provenance:{source:'Synthetic'}}]}),{status:200,headers:{'Content-Type':'application/json'}});`});
    await call('Page.reload',{ignoreCache:true});for(let i=0;i<50;i++){if(await ev("document.querySelectorAll('.hero-card').length===1"))break;await delay(100)};
    const malformed=await ev("(()=>{document.querySelector('.hero-card').click();document.querySelector('.ability summary').click();return {cards:document.querySelectorAll('.hero-card').length,status:document.querySelector('#status').textContent,detail:document.querySelector('#detail').textContent}})()");assert.equal(malformed.cards,1);assert.ok(malformed.status.includes('Invalid records omitted'));assert.ok(malformed.detail.includes('Cooldown: Unknown'));assert.ok(malformed.detail.includes('Upgrade data unavailable'));
    await call('Page.addScriptToEvaluateOnNewDocument',{source:`let attempt=0;window.fetch=async()=>{if(!attempt++)throw Error('offline');return new Response(JSON.stringify({schema_version:1,demo:true,heroes:[]}),{status:200})};`});
    await call('Page.reload',{ignoreCache:true});for(let i=0;i<50;i++){if(await ev("!document.querySelector('#retry').hidden"))break;await delay(100)}
    assert.equal(await ev("!document.querySelector('#retry').hidden"),true);await ev("document.querySelector('#retry').click()");await delay(100);assert.ok((await ev("document.querySelector('#status').textContent")).includes('No heroes match'));
    console.log(JSON.stringify({initial,loadMs,focusSearch,selected,tablet,mobile,malformed:'handled',errorRetry:'passed',reducedMotion:'honored'},null,2));ws.close();
  }finally{chrome.kill()}
})().catch(e=>{console.error(e);process.exitCode=1});
