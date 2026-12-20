"""Assess cached real observations privately; no ranked rows or identifiers leave the private directory."""
import argparse
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from scripts.data_engine.common import atomic_write, canonical, external_dir
from scripts.data_engine.normalize import normalize_build_stats
from scripts.data_engine.ranking import rank_builds


def evaluate(evidence, cache, out):
    report=[]
    start,end=evidence['window_utc']
    for request in evidence['requests']:
        label=request.get('label','')
        if ' build stats ' not in label or request.get('status') != 200: continue
        if request.get('cached'): raise ValueError('Original retrieval time unavailable for cached request')
        path=Path(cache)/(hashlib.sha256(request['url'].encode()).hexdigest()+'.json')
        raw=json.loads(path.read_text(encoding='utf-8-sig'))
        badge=80 if 'average badge' in label else None
        fetched=request['requested_at_utc']
        asof=(datetime.fromisoformat(fetched)+timedelta(seconds=1)).isoformat()
        rows=[normalize_build_stats(r,start=start,end=end,badge_min=badge,source='private API cache',retrieved_at=fetched) for r in raw]
        if not rows: continue
        results={}
        baseline=None
        for threshold in (20,50,100,1000):
            ranked=rank_builds(rows,hero_id=rows[0]['hero_id'],start=start,end=end,badge_min=badge,source='private API cache',as_of=asof,min_matches=threshold,max_age_seconds=14*86400,qualified=True)
            ids={r['build_id'] for r in ranked['adjusted'][:10]}
            if baseline is None: baseline=ids
            results[str(threshold)]={'eligible':len(ranked['adjusted']),'top10_overlap_with_20':len(ids & baseline),'excluded':ranked['exclusions']}
        report.append({'cohort':label,'rows':len(raw),'thresholds':results,'coverage':None,'revision':'unknown','patch':'unknown'})
    atomic_write(external_dir(out)/'threshold-sensitivity.json',canonical({'window':[start,end],'results':report}))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--cache',required=True);p.add_argument('--output-dir',required=True);args=p.parse_args()
    result=evaluate(json.loads(Path(args.evidence).read_text(encoding='utf-8-sig')),args.cache,args.output_dir)
    print(json.dumps(result,indent=2))
