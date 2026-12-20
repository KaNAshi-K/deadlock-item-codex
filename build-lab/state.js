(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.BuildState=factory();})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';function current(s){const b=s.builds.find(x=>x.id===s.active);if(!b)throw Error('Build not found');return b;}
 function create(s,source){let id;do{id='build-'+s.next++}while(s.builds.some(x=>x.id===id));const b={id,name:source?source.name+' copy':'Untitled build',hero:source?source.hero:null,items:source?[...source.items]:[],sequence:source?source.sequence.map(x=>({...x})):[],abilities:source?source.abilities.map(x=>({...x})):[]};b.name=b.name.slice(0,80);s.builds.push(b);s.active=id;return b;}
 function del(s){s.builds=s.builds.filter(b=>b.id!==s.active);if(!s.builds.length)create(s);else s.active=s.builds[0].id;}return {current,create,del};
});
