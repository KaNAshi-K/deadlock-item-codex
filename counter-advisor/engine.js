(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.CounterAdvisor=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
'use strict';
function recommend({items,guides,threats,inventory,budget,stage,engine}){
 if(!Array.isArray(guides)||!Array.isArray(threats)||!Array.isArray(inventory)||!['early','mid','late','situational'].includes(stage)||!Number.isSafeInteger(budget)||budget<0||!engine)throw Error('Invalid advisor inputs');
 const map=engine.catalog(items);engine.validate(inventory,map);const guideMap=new Map();for(const g of guides){if(!g||typeof g.key!=='string'||typeof g.title!=='string'||typeof g.note!=='string'||!Array.isArray(g.names)||guideMap.has(g.key))throw Error('Invalid guide data');guideMap.set(g.key,g)}
 if(new Set(threats).size!==threats.length||threats.some(x=>!guideMap.has(x)))throw Error('Unknown or duplicate threat');
 const byName=new Map();for(const item of items){if(byName.has(item.name))throw Error('Ambiguous item name');byName.set(item.name,item)}
 const matches=new Map(),missing=[];for(const key of threats){const g=guideMap.get(key);for(const name of g.names){const item=byName.get(name);if(!item){missing.push(name);continue}if(!matches.has(item.id))matches.set(item.id,{item,threats:[]});matches.get(item.id).threats.push({key:g.key,title:g.title,note:g.note})}}
 const eligible=[],excluded={budget:0,inventory:0};for(const candidate of matches.values()){if(candidate.item.cost>budget){excluded.budget++;continue}try{engine.add(inventory,candidate.item.id,map)}catch{excluded.inventory++;continue}eligible.push(candidate)}
 const cmp=(a,b)=>a<b?-1:a>b?1:0;eligible.sort((a,b)=>b.threats.length-a.threats.length||a.item.cost-b.item.cost||cmp(a.item.name,b.item.name)||cmp(a.item.id,b.item.id));
 return {items:eligible,excluded,missing:[...new Set(missing)].sort(),stage};
}
return {recommend};
});
