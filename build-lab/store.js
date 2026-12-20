(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.BuildStore=factory();})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';const KEY='deadlock-codex-builds-v1';
 function empty(){return {version:1,active:'build-1',next:2,builds:[{id:'build-1',name:'Untitled build',hero:null,items:[]}]};}
 function related(a,b,map,seen=new Set()){if(seen.has(b))return false;seen.add(b);const x=map.get(b);return !!x&&x.components.some(c=>c===a||related(a,c,map,seen));}
 function valid(s,map){return s&&s.version===1&&Number.isSafeInteger(s.next)&&s.next>0&&Array.isArray(s.builds)&&s.builds.length>0&&s.builds.every(b=>b&&typeof b.id==='string'&&typeof b.name==='string'&&b.name.trim()&&b.name.length<=80&&(b.hero===null||Number.isSafeInteger(b.hero))&&Array.isArray(b.items)&&new Set(b.items).size===b.items.length&&b.items.every(x=>typeof x==='string'&&map.has(x))&&b.items.every((a,i)=>b.items.slice(i+1).every(b=>!related(a,b,map)&&!related(b,a,map))))&&new Set(s.builds.map(b=>b.id)).size===s.builds.length&&s.builds.some(b=>b.id===s.active);}
 function load(storage,map){try{const raw=storage.getItem(KEY);if(!raw)return {state:empty(),warning:null};const data=JSON.parse(raw);if(!valid(data,map))throw Error('invalid');return {state:data,warning:null};}catch{return {state:empty(),warning:'Saved builds could not be read. The original data was not overwritten; export or repair it before saving.'};}}
 function save(storage,state,map){if(!valid(state,map))throw Error('Invalid build data');storage.setItem(KEY,JSON.stringify(state));}
 return {KEY,empty,valid,load,save};
});
