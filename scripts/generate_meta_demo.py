"""Create the public synthetic-only patch and meta demonstration."""
import copy
import json
from pathlib import Path
from scripts.data_engine.normalize import normalize_build_stats
from scripts.data_engine.publication import require_demo_publication
from scripts.data_engine.ranking import rank_builds
from scripts.data_engine.tracking import compare, freshness

require_demo_publication('synthetic')
start='2026-01-01T00:00:00Z';end='2026-01-08T00:00:00Z'
def build(retrieved,version,patch,wins):
    row=normalize_build_stats({'hero_id':900001,'hero_build_id':990001,'wins':wins,'losses':100-wins,'matches':100},start=start,end=end,badge_min=None,source='synthetic only',retrieved_at=retrieved)
    row.update(revision='synthetic-revision',patch='synthetic-match-patch')
    return {'schema_version':1,'provenance':{'source':'Synthetic fixture','retrieved_at_utc':retrieved},'source_version':version,'reported_patch':{'id':patch,'source':'Synthetic fixture'},'heroes':[{'id':900001,'name':'Demo hero 01','abilities':[{'id':800001,'name':'Example ability','stats':[{'key':'demo','value':10,'unit':'fictional'}],'upgrade_levels':[]}]}],'items':[{'id':'synthetic_item','value':10}],'build_stats':[row]}
def main():
    a=build('2026-01-09T00:00:00Z','demo-1','demo patch A',50);b=build('2026-01-10T00:00:00Z','demo-2','demo patch B',55)
    b['heroes'][0]['abilities'][0]['stats'][0]['value']=11;b['items'][0]['value']=12
    ranking=rank_builds(b['build_stats'],hero_id=900001,start=start,end=end,badge_min=None,source='synthetic only',as_of='2026-01-10T00:00:00Z',min_matches=20,max_age_seconds=172800,qualified=True)
    output={'demo':True,'history':[{'source_version':x['source_version'],'reported_patch':x['reported_patch'],'retrieved_at_utc':x['provenance']['retrieved_at_utc'],'source':x['provenance']['source']} for x in (a,b)],'changes':compare(a,b),'freshness':freshness(b,'2026-01-10T00:00:00Z',86400),'observation_window':{'start_utc':start,'end_utc':end},'analytics':{'qualification':'synthetic only','coverage':None,'rows':ranking['observed_win_rate']}}
    Path('meta-preview/demo.json').write_text(json.dumps(output,indent=2,sort_keys=True)+'\n',encoding='utf-8')

if __name__=='__main__': main()
