// Extract the existing local editorial guides at build time; never load external code.
const fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('docs/app.js','utf8');const match=source.match(/const guides=\[([\s\S]*?)\n\];/);if(!match)throw Error('Guide declaration missing');
const guides=vm.runInNewContext('['+match[1]+']',{},{timeout:1000});if(guides.length!==13||guides.some(g=>!g.key||!g.title||!g.note||!Array.isArray(g.names)))throw Error('Unexpected guides');
fs.writeFileSync('counter-advisor/guides.json',JSON.stringify(guides,null,2)+'\n');
