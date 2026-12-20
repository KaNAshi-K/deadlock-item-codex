'use strict';
const assert=require('node:assert/strict'),map=require('../map-preview/model.js'),learning=require('../learning-preview/content.js');
let s={x:0,y:0,zoom:1};assert.equal(map.visible(['landmark']).length,2);assert.equal(map.visible([]).length,0);assert.throws(()=>map.visible(['unknown']));
s=map.zoom(s,2);assert.equal(s.zoom,2);assert.deepEqual(map.pan(s,100,-25),{x:-400,y:-325,zoom:2});assert.equal(map.zoom(s,100).zoom,3);assert.equal(map.zoom(s,.001).zoom,.5);assert.throws(()=>map.zoom(s,0));assert.throws(()=>map.pan(s,NaN,0));
assert.ok(learning.search('item','All').length>0);assert.ok(learning.search('','Builds').every(a=>a.category==='Builds'));assert.equal(learning.search('nonexistent term','All').length,0);assert.ok(learning.articles.some(a=>a.label==='Verified app behavior'));assert.ok(learning.articles.some(a=>a.label==='Editorial guidance'));assert.ok(learning.articles.some(a=>a.label==='Illustrative example'));assert.throws(()=>learning.search(null,'All'));
console.log('PASS: fictional map bounds, zoom, panning, filters and learning search.');
