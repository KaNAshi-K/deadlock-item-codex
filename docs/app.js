'use strict';
const $=id=>document.getElementById(id), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cap=s=>s.charAt(0).toUpperCase()+s.slice(1), money=n=>Number(n).toLocaleString('en-US');
const colors={weapon:'#e6a34c',vitality:'#7ecf9b',spirit:'#b99bf0'};
const categoryList=[['all','All items','▤'],['weapon','Weapon','⌖'],['vitality','Vitality','♥'],['spirit','Spirit','✦']];
const guides=[
{key:'healing',title:'Excessive healing',note:'Apply healing reduction to enemies who sustain through lifesteal, healing or regeneration. Pick a delivery method you can reliably trigger.',names:['Healbane','Toxic Bullets','Decay','Crippling Headshot','Inhibitor','Spirit Burn']},
{key:'gun',title:'High gun damage',note:'Choose bullet resistance or shielding for sustained gunfire. Metal Skin blocks bullets temporarily; disarm or fire-rate reduction can neutralize a dangerous shooter.',names:['Rusted Barrel','Battle Vest','Weapon Shielding','Return Fire','Suppressor','Bullet Resilience','Escalating Resilience','Metal Skin','Hunter\'s Aura','Disarming Hex','Plated Armor','Juggernaut','Phantom Strike']},
{key:'spirit',title:'High spirit damage',note:'Spirit resistance protects against ability damage. Spellbreaker is particularly useful against large individual hits; Counterspell rewards timing.',names:['Enchanter\'s Emblem','Spirit Shielding','Spirit Sap','Spirit Resilience','Counterspell','Spellbreaker','Scourge','Witchmail','Silencer']},
{key:'cc',title:'Stuns & disables',note:'Reduce debuff duration, gain barriers or cleanse effects. Activate Unstoppable before being disabled; Dispel Magic cannot be used while stunned or asleep.',names:['Debuff Reducer','Reactive Barrier','Counterspell','Dispel Magic','Divine Barrier','Indomitable','Unstoppable','Spellbreaker']},
{key:'mobility',title:'Mobile / escaping enemies',note:'Slows and mobility restrictions hinder escapes. Knockdown is especially useful against airborne targets; Slowing Hex blocks movement abilities but not ordinary stamina.',names:['Slowing Bullets','Slowing Hex','Mystic Slow','Cold Front','Point Blank','Weighted Shots','Knockdown','Capacitor','Arctic Blast','Vortex Web','Phantom Strike']},
{key:'channels',title:'Channelled ultimates',note:'Interrupt a channel using a stun or a direct interrupt. Ordinary silence does not interrupt an already-channeling ability. Knockdown requires planning around its delay.',names:['Knockdown','Cursed Relic','Arctic Blast','Crushing Fists','Lightning Scroll']},
{key:'resistance',title:'High enemy resistance',note:'Match the shred to your damage type. Bullet resistance reduction helps your gun; spirit resistance reduction helps ability damage. Armor Piercer bypasses resistance on its procs.',names:['Rusted Barrel','Spirit Strike','Bullet Resist Shredder','Weakening Headshot','Spirit Shredder','Mystic Vulnerability','Spirit Sap','Alchemical Fire','Hollow Point','Hunter\'s Aura','Spirit Rend','Spirit Snatch','Armor Piercer','Crippling Headshot','Escalating Exposure','Tankbuster']},
{key:'health',title:'High maximum health',note:'Health-based damage and health theft become useful against bulky enemies. Some effects use current health, while others use maximum health; check the item description.',names:['Toxic Bullets','Decay','Tankbuster','Scourge','Siphon Bullets']},
{key:'farming',title:'Slow farming',note:'Boost NPC damage, clear groups with chain hits or gain extra souls. Invest only when your immediate survivability and lane needs allow.',names:['Monster Rounds','Cultist Sacrifice','Tesla Bullets','Ricochet','Cold Front','Torment Pulse']},
{key:'melee',title:'Melee-heavy enemies',note:'Melee resist reduces incoming melee damage, and Rebuttal rewards a successful parry. Avoid relying on bullet-only immunity against melee.',names:['Rebuttal','Close Quarters','Point Blank','Torment Pulse','Juggernaut']},
{key:'survive',title:'Burst & dive pressure',note:'Barriers, temporary invulnerability, repositioning and health can buy time against a dive. Choose based on the damage and disables threatening you.',names:['Grit','Extra Health','Guardian Ward','Reactive Barrier','Weapon Shielding','Spirit Shielding','Metal Skin','Warp Stone','Rescue Beam','Ethereal Shift','Cheat Death','Diviner\'s Kevlar']},
{key:'sustain',title:'Lane sustain & recovery',note:'Use regeneration, targeted healing or damage-linked lifesteal to stay healthy. Check whether your hero reliably lands bullets, melee or spirit damage.',names:['Extra Regen','Healing Rite','Restorative Shot','Melee Lifesteal','Mystic Regeneration','Bullet Lifesteal','Spirit Lifesteal','Restorative Locket','Fortitude','Healing Nova','Leech']},
{key:'cooldown',title:'Long ability cooldowns',note:'Choose ability-specific cooldown reduction early or a global upgrade later. Refresher and Echo Shard reset cooldowns rather than continuously reducing them.',names:['Compress Cooldown','Superior Cooldown','Transcendent Cooldown','Refresher','Echo Shard','Witchmail']}
];
let items=[],byId=new Map(),state={cat:'all',tier:'all',type:'all',guide:'all',query:'',sort:'tier',view:'browse'},current=null,previousFocus=null;
let saved=new Set();try{saved=new Set(JSON.parse(localStorage.getItem('deadlock-codex-saved')||'[]'))}catch{}
const persist=()=>{try{localStorage.setItem('deadlock-codex-saved',JSON.stringify([...saved]))}catch{}};
const icon=i=>'<div class="icon-wrap" style="--c:'+colors[i.category]+'"><img loading="lazy" src="'+esc(i.image)+'" alt="" onerror="this.remove();this.parentElement.textContent=\''+esc(i.name.slice(0,2).toUpperCase())+'\'"></div>';
const stats=i=>i.sections.flatMap(s=>s.stats);
function filterButton(label,value,key,count){return '<button class="filter-option '+(String(state[key])===String(value)?'on':'')+'" data-filter="'+key+'" data-value="'+esc(value)+'" aria-pressed="'+(String(state[key])===String(value))+'"><span class="check">'+(String(state[key])===String(value)?'✓':'')+'</span><span>'+esc(label)+'</span>'+(count===undefined?'':'<span class="count">'+count+'</span>')+'</button>'}
function setup(){
 $('categories').innerHTML=categoryList.map(([key,label,symbol])=>'<button data-filter="cat" data-value="'+key+'" class="category '+(state.cat===key?'selected':'')+'" style="--c:'+(colors[key]||'#b9ceb0')+'" aria-pressed="'+(state.cat===key)+'"><span class="category-symbol">'+symbol+'</span><span><span class="category-name">'+label+'</span><small>'+items.filter(i=>key==='all'||i.category===key).length+' items</small></span></button>').join('');
 $('tiers').innerHTML=filterButton('All tiers','all','tier',items.length)+[1,2,3,4].map(t=>filterButton('Tier '+t+' · '+money(800*2**(t-1)),t,'tier',items.filter(i=>i.tier===t).length)).join('');
 $('types').innerHTML=filterButton('Any activation','all','type')+filterButton('Active item','active','type',items.filter(i=>i.active).length)+filterButton('Passive item','passive','type',items.filter(i=>!i.active).length);
 $('counterFilters').innerHTML=filterButton('Any threat','all','guide')+guides.map(g=>filterButton(g.title,g.key,'guide')).join('');
 $('counterGrid').innerHTML=guides.map(g=>'<button class="counter-card '+(state.guide===g.key?'chosen':'')+'" data-guide="'+g.key+'"><h3>'+esc(g.title)+'</h3><p>'+esc(g.note)+'</p><small>'+g.names.length+' suggested items</small></button>').join('');
 $('savedCount').textContent=saved.size;
}
function matches(i){
 if(state.view==='saved'&&!saved.has(i.id))return false;
 if(state.cat!=='all'&&i.category!==state.cat)return false;
 if(state.tier!=='all'&&String(i.tier)!==String(state.tier))return false;
 if(state.type!=='all'&&i.active!==(state.type==='active'))return false;
 const g=guides.find(g=>g.key===state.guide);if(g&&!g.names.includes(i.name))return false;
 let words=state.query.trim().toLowerCase().split(/\s+/).filter(Boolean);
 let text=[i.name,i.summary,i.category,'tier '+i.tier,i.active?'active':'passive',i.cost,...stats(i).map(s=>s.label+' '+s.value),...i.components.map(id=>byId.get(id)?.name),...i.upgrades.map(id=>byId.get(id)?.name)].join(' ').toLowerCase();
 return words.every(w=>text.includes(w));
}
function card(i){
 const st=stats(i).filter(s=>!/^\+?0(?:\.0+)?(?:%|s)?$/.test(s.value)).slice(0,2);
 return '<article class="item-card" style="--c:'+colors[i.category]+'" role="button" tabindex="0" data-item="'+i.id+'" aria-label="View '+esc(i.name)+'"><button class="star '+(saved.has(i.id)?'saved':'')+'" data-save="'+i.id+'" aria-label="'+(saved.has(i.id)?'Remove saved ':'Save ')+esc(i.name)+'" aria-pressed="'+saved.has(i.id)+'">'+(saved.has(i.id)?'★':'☆')+'</button><div class="card-upper">'+icon(i)+'<div><h3>'+esc(i.name)+'</h3><div class="item-tier">'+cap(i.category)+' · Tier '+i.tier+'</div></div></div><p class="card-summary">'+esc(i.summary)+'</p><div class="stat-preview">'+st.map(s=>'<span><b>'+esc(s.value)+'</b> '+esc(s.label)+'</span>').join('')+'</div><div class="card-bottom"><span class="cost"><i class="soul"></i>'+money(i.cost)+'</span>'+(i.components.length?'<span class="up-mark">Upgrade</span>':'')+'<span class="activation '+(i.active?'active':'')+'">'+(i.active?'Active':'Passive')+'</span></div></article>';
}
function render(){
 setup();let found=items.filter(matches);found.sort((a,b)=>state.sort==='name'?a.name.localeCompare(b.name):state.sort==='high'?b.tier-a.tier||a.name.localeCompare(b.name):a.tier-b.tier||a.name.localeCompare(b.name));
 $('resultCount').textContent=found.length+' of '+items.length+' items';$('items').innerHTML=found.map(card).join('');$('empty').hidden=found.length!==0;
 let g=guides.find(g=>g.key===state.guide);$('counterNote').hidden=!g;if(g)$('counterNote').innerHTML='<b>'+esc(g.title)+'</b>'+esc(g.note);
 $('activeTag').textContent=state.view==='saved'?' · Saved items':state.guide!=='all'?' · Counter picks':'';
 $('counterView').hidden=state.view!=='counter';for(let [id,view] of [['browseNav','browse'],['counterNav','counter'],['savedNav','saved']])$(id).classList.toggle('active',state.view===view);
}
function reset(){state.cat=state.tier=state.type=state.guide='all';state.query='';$('search').value='';render()}
function changeView(v){state.view=v;reset();window.scrollTo({top:0,behavior:'smooth'})}
function toggleSave(id){if(saved.has(id))saved.delete(id);else saved.add(id);persist();render();if(current)showDetail(current,false)}
function pathButton(id,component=false){let i=byId.get(id);if(!i)return '';let cost=component?current.cost-i.cost:i.cost-current.cost;return '<button class="path-button" data-open="'+id+'" style="--c:'+colors[i.category]+'">'+icon(i)+'<span><strong>'+esc(i.name)+'</strong><small>Tier '+i.tier+' · '+money(i.cost)+' Souls · '+money(cost)+' remaining if owned</small></span></button>'}
function showDetail(i,focus=true){
 if(typeof i==='string')i=byId.get(i); if(!i)return;
 if(!current)previousFocus=document.activeElement;current=i;
 const g=guides.filter(g=>g.names.includes(i.name));
 $('detail').innerHTML='<div style="--c:'+colors[i.category]+'"><div class="drawer-top"><span class="item-tier">'+cap(i.category)+' · Tier '+i.tier+'</span><div><button data-save="'+i.id+'">'+(saved.has(i.id)?'★ Saved':'☆ Save item')+'</button> <button id="closeDetail" aria-label="Close item details">Close ×</button></div></div><div class="drawer-hero">'+icon(i)+'<div><div class="activation '+(i.active?'active':'')+'">'+(i.active?'Active':'Passive')+'</div><h2>'+esc(i.name)+'</h2><div class="cost"><i class="soul"></i>'+money(i.cost)+' Souls</div></div></div><div class="detail-summary">'+esc(i.summary)+'</div><h3>Base stats & effect values</h3>'+i.sections.map(s=>'<div class="stat-section"><h4>'+esc(s.name)+'</h4>'+s.stats.map(t=>'<div class="stat-line"><span>'+esc(t.label)+'</span><strong>'+esc(t.value)+'</strong></div>').join('')+'</div>').join('')+'<p class="detail-note">Numerical values are from the game-data API. Some abilities scale with hero stats; values without a numeric source are omitted. Additional source stats include fields not necessarily displayed in the in-game tooltip.</p><h3>Upgrade paths</h3>'+(i.components.length?'<p class="detail-note">Builds from</p><div class="path-grid">'+i.components.map(id=>pathButton(id,true)).join('')+'</div>':'<p class="detail-note">No prerequisite component.</p>')+(i.upgrades.length?'<p class="detail-note">Upgrades into</p><div class="path-grid">'+i.upgrades.map(id=>pathButton(id)).join('')+'</div>':'<p class="detail-note">No direct shop upgrade.</p>')+'<p class="detail-note">The remaining price is shown for one owned component. Additional owned eligible components may reduce the purchase price further.</p>'+(g.length?'<h3>Useful against / for</h3>'+g.map(g=>'<button class="counter-pill" data-detail-guide="'+g.key+'">'+esc(g.title)+'</button>').join(''):'')+'<div class="detail-links"><a href="'+esc(i.wiki)+'" target="_blank" rel="noopener">Item wiki</a><a href="https://api.deadlock-api.com/v1/assets/items/'+encodeURIComponent(i.id)+'?client_version=6913" target="_blank" rel="noopener">Source record</a></div></div>';
 $('overlay').hidden=false;$('drawer').hidden=false;document.body.style.overflow='hidden';if(focus){$('drawer').scrollTop=0;$('closeDetail').focus()}
}
function closeDetail(){current=null;$('overlay').hidden=true;$('drawer').hidden=true;document.body.style.overflow='';if(previousFocus?.isConnected)previousFocus.focus()}
document.addEventListener('click',e=>{
 let el=e.target.closest('button[data-save]');if(el){e.stopPropagation();toggleSave(el.dataset.save);return}
 el=e.target.closest('[data-filter]');if(el){state[el.dataset.filter]=el.dataset.value;render();return}
 el=e.target.closest('[data-guide]');if(el){state.cat=state.tier=state.type='all';state.query='';$('search').value='';state.guide=el.dataset.guide;render();$('catalog').scrollIntoView({behavior:'smooth',block:'start'});return}
 el=e.target.closest('[data-open]');if(el){showDetail(el.dataset.open);return}
 el=e.target.closest('[data-detail-guide]');if(el){closeDetail();state.view='counter';reset();state.guide=el.dataset.detailGuide;render();$('catalog').scrollIntoView({behavior:'smooth'});return}
 el=e.target.closest('[data-item]');if(el)showDetail(el.dataset.item);
 if(e.target.id==='closeDetail'||e.target.id==='overlay')closeDetail()
});
$('search').addEventListener('input',e=>{state.query=e.target.value;render()});
$('sort').addEventListener('change',e=>{state.sort=e.target.value;render()});
$('clearFilters').onclick=reset;$('emptyReset').onclick=reset;
$('browseNav').onclick=()=>changeView('browse');$('counterNav').onclick=()=>changeView('counter');$('savedNav').onclick=()=>changeView('saved');$('mobileFilters').onclick=() => document.querySelector('.filters').classList.toggle('expanded');
document.querySelector('.brand').onclick=e=>{e.preventDefault();changeView('browse')};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&current){closeDetail();return}if(e.key==='/'&&!current&&!['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName)){e.preventDefault();$('search').focus()}if((e.key==='Enter'||e.key===' ')&&document.activeElement.matches('[data-item]')){e.preventDefault();showDetail(document.activeElement.dataset.item)}if(e.key==='Tab'&&current){const f=[...$('drawer').querySelectorAll('button,a[href]')];if(e.shiftKey&&document.activeElement===f[0]){e.preventDefault();f.at(-1).focus()}else if(!e.shiftKey&&document.activeElement===f.at(-1)){e.preventDefault();f[0].focus()}}});
fetch('items.json').then(r=>{if(!r.ok)throw new Error('Could not load the catalog');return r.json()}).then(data=>{items=data;byId=new Map(data.map(i=>[i.id,i]));render()}).catch(e=>{$('resultCount').textContent='Catalog failed to load. Refresh the page.';console.error(e)});
