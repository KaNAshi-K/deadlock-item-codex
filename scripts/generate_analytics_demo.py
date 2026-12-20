"""Generate rankings from locally constructed fictional observations only."""
import json
from pathlib import Path
from scripts.data_engine.normalize import normalize_build_stats
from scripts.data_engine.publication import require_demo_publication
from scripts.data_engine.ranking import rank_builds

require_demo_publication('synthetic')
start='2026-01-01T00:00:00Z'; end='2026-01-08T00:00:00Z'; now='2026-01-09T00:00:00Z'
roster=json.loads(Path('hero-preview/heroes.json').read_text(encoding='utf-8-sig'))
if roster.get('demo') is not True: raise ValueError('Synthetic roster required')
heroes=[]
for hero in roster['heroes']:
    hid=hero['id']
    if not 900001 <= hid <= 900999 or not hero['name'].startswith('Demo hero '): raise ValueError('Unexpected demo hero')
    cohorts={}
    for badge in (None,80):
        rows=[]
        for i in range(1,14):
            n=15+i*10 if badge is None else 5+i*4
            wins=(n*(38+(i*7+hid)%28))//100
            rows.append(normalize_build_stats({'hero_id':hid,'hero_build_id':hid*100+i,'wins':wins,'losses':n-wins,'matches':n},start=start,end=end,badge_min=badge,source='synthetic fixture',retrieved_at=end))
        result=rank_builds(rows,hero_id=hid,start=start,end=end,badge_min=badge,source='synthetic fixture',as_of=now,min_matches=20,max_age_seconds=172800,qualified=True)
        for method in ('popularity','observed_win_rate','adjusted'): result[method]=result[method][:10]
        cohorts['all' if badge is None else '80']=result
    heroes.append({'id':hid,'name':hero['name'],'cohorts':cohorts})
Path('analytics-preview/demo.json').write_text('{\"demo\":true,\"heroes\":[\n'+',\n'.join(json.dumps(h,sort_keys=True,separators=(',',':')) for h in heroes)+'\n]}\n',encoding='utf-8')
