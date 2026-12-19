// Dependency-free checks using the actual application script and a small DOM/storage stub.
// This is not a browser rendering or visual test.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const data=JSON.parse(fs.readFileSync(path.join(root,'docs/items.json'),'utf8'));
const source=fs.readFileSync(path.join(root,'docs/app.js'),'utf8');
const elements=new Map(), storage=new Map(), listeners=new Map();
function el(id){if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',hidden:false,value:'',style:{},classList:{toggle(){}},addEventListener(k,fn){listeners.set(id+':'+k,fn)},focus(){},scrollIntoView(){}});return elements.get(id)}
const ctx=vm.createContext({document:{getElementById:el,querySelector:el,addEventListener(k,fn){listeners.set('document:'+k,fn)},body:{style:{}},activeElement:null},window:{scrollTo(){}},localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},fetch:async p=>{assert.equal(p,'items.json');return {ok:true,json:async()=>data}},console});
vm.runInContext(source,ctx);
const run=code=>vm.runInContext(code,ctx);
const count=()=>el('resultCount').textContent;
setImmediate(()=>{
  assert.equal(count(),'156 of 156 items');
  assert.equal((el('items').innerHTML.match(/class="item-card"/g)||[]).length,156);
  console.log('PASS: Initial loading renders 156 item cards.');
  run("state.query='knockdown'; render()");assert.equal(count(),'1 of 156 items');
  run("reset(); state.cat='spirit'; state.tier='4'; state.type='active'; render()");assert.equal(count(),'9 of 156 items');
  run("reset(); state.query='not_a_real_item'; render()");assert.equal(el('empty').hidden,false);
  run("reset();state.sort='high';render()");assert.ok(el('items').innerHTML.indexOf('Tier 4')<el('items').innerHTML.indexOf('Tier 1'));
  console.log('PASS: Search, combined category/tier/type filters, empty state and sorting.');
  const guideCount=run('guides.length');assert.equal(guideCount,13);
  assert.equal(run('guides.every(g=>g.names.every(n=>items.some(i=>i.name===n)))'),true);
  run("reset();state.guide='healing';render()");assert.equal(count(),'6 of 156 items');
  console.log('PASS: All 13 counter guides reference real items; anti-healing selection returns six.');
  run("reset();showDetail(items.find(i=>i.name==='Crippling Headshot'))");
  assert.ok(el('detail').innerHTML.includes('Weakening Headshot'));
  run("showDetail(items.find(i=>i.name==='Weakening Headshot'))");
  assert.ok(el('detail').innerHTML.includes('Crippling Headshot'));
  run("closeDetail();toggleSave(items[0].id);changeView('saved')");
  assert.equal(count(),'1 of 156 items');
  assert.equal(JSON.parse(storage.get('deadlock-codex-saved')).length,1);
  run("toggleSave(items[0].id)");assert.equal(count(),'0 of 156 items');
  console.log('PASS: Item detail, two-way upgrade navigation, saved-list and local storage persistence.');
  console.log('All JavaScript logic checks passed.');
});
