"""Generate the checked-in rankings demo from invented records, with no network access."""
import json
from pathlib import Path
from scripts.data_engine.normalize import normalize_build_stats
from scripts.data_engine.ranking import rank_builds

start='2026-01-01T00:00:00Z'; end='2026-01-08T00:00:00Z'; now='2026-01-09T00:00:00Z'
rows=[normalize_build_stats({'hero_id':1,'hero_build_id':i,'wins':w,'losses':l,'matches':w+l},start=start,end=end,badge_min=None,source='synthetic fixture',retrieved_at=end) for i,w,l in [(101,55,45),(102,35,25),(103,14,6),(104,2,3)]]
result=rank_builds(rows,hero_id=1,start=start,end=end,badge_min=None,source='synthetic fixture',as_of=now,min_matches=20,max_age_seconds=172800,qualified=True)
Path('analytics-preview/demo.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')