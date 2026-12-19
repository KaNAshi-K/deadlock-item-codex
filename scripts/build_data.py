import json,re,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
a=json.loads((ROOT/'data'/'raw.json').read_text(encoding='utf-8'))
s=[x for x in a if x['type']=='upgrade' and x.get('shopable') and 1<=x['item_tier']<=4]
m=dict(l.strip().split('|',1) for l in (ROOT/'data'/'summaries.txt').read_text(encoding='utf-8').splitlines() if l.strip())
assert len(s)==len(m)==156
assert len(set(x['class_name'] for x in s))==156
lookup={x['class_name']:x for x in s}
def human(k):return re.sub(r'(?<=[a-z])(?=[A-Z])',' ',k)
def fmt(p):
 v=p.get('value')
 if v is None or str(v).strip()=='':return None
 v=str(v).strip()
 u=p.get('postfix','').strip()
 if p.get('display_units')=='EDisplayUnit_MetersPerSecond' or (u=='m' and 'speed' in p.get('label','').lower()):u='m/s'
 elif p.get('display_units')=='EDisplayUnit_Meters':u='m'
 if u in ('m','m/s') and v.endswith('m'):v=v[:-1].strip()
 if u and not v.endswith(u):v+=(' ' if u in ['m','m/s','HP/s'] else '')+u
 if p.get('prefix') in ('+','{s:sign}','-') and not v.startswith(('+','-')):v=('-' if p.get('prefix')=='-' else '+')+v
 return v
def stat(k,p):
 v=fmt(p)
 if v is None:return None
 return {'key':k,'label':p.get('label') or p.get('postvalue_label') or human(k),'value':v,'scales':bool(p.get('scale_function'))}
items=[]
for x in s:
 props=x.get('properties',{})
 sections=[]; used=set()
 for sec in x.get('tooltip_sections',[]):
  for att in sec.get('section_attributes',[]):
   st=[]
   for k in dict.fromkeys(sum((att.get(z,[]) for z in ['elevated_properties','important_properties','properties']),[])):
    p=props.get(k,{})
    v=stat(k,p)
    if v:
     st.append(v);used.add(k)
   if st:sections.append({'name':sec.get('section_type','effect').title(),'stats':st})
 # Add nonzero cooldown, range, stun/duration and all other explicitly labeled source values not already visible.
 extra=[]
 for k,p in props.items():
  if k in used or not p.get('label'):continue
  val=p.get('value')
  if val is None or str(val).strip() in ('','0','0.0','-1','-1.0','-2'):continue
  v=stat(k,p)
  if v:extra.append(v)
 known={'MinimumDamage':('Minimum Damage', ''),'MaxBonusDuration':('Maximum Bonus Stun Duration','s'),'MaxHeightForBonus':('Height for Maximum Bonus','m'),'BonusBuffsPerGold':('Souls per Permanent Buff',''),'StartingGold':('Starting Soul Value',''),'DamageThresholdDuration':('Damage Threshold Window','s'),'DamagePctVsNonHeroes':('Damage vs. Non-Heroes','%')}
 for k,(label,unit) in known.items():
  if k in props and k not in used and props[k].get('value') is not None:
   p=dict(props[k],label=label,postfix=unit)
   v=stat(k,p)
   if v:extra.append(v)
 seen={(t['label'],t['value']) for sec in sections for t in sec['stats']}
 extra=[t for t in extra if (t['label'],t['value']) not in seen]
 if extra:sections.append({'name':'Additional source stats','stats':extra})
 components=x.get('component_items',[]) or []
 assert all(c in lookup for c in components)
 items.append({'id':x['class_name'],'name':x['name'],'category':x['item_slot_type'],'tier':x['item_tier'],'cost':x['cost'],'active':x['is_active_item'],'activation':x['activation'],'image':x.get('shop_image_webp') or x.get('shop_image'),'summary':m[x['name']],'components':components,'upgrades':[y['class_name'] for y in s if x['class_name'] in (y.get('component_items',[]) or [])],'sections':sections,'wiki':'https://deadlock.wiki/'+x['name'].replace(' ','_')})
items.sort(key=lambda x:(x['category'],x['tier'],x['name']))
assert all(x['sections'] for x in items)
(ROOT/'docs'/'items.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('items',len(items),'costs',collections.Counter(x['cost'] for x in items),'stats',sum(len(s['stats']) for x in items for s in x['sections']))
