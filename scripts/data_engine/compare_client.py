"""Compare manually observed client cooldowns to a private normalized roster."""
import argparse
import json
import math
from pathlib import Path
from .common import REPOSITORY
from .snapshot import Store
from .storage import private_root
from .validation import SchemaError, utc


def compare(snapshot, observed):
    if not isinstance(observed, dict) or not isinstance(observed.get('observations'), list):
        raise SchemaError('observations must be a list')
    utc(observed.get('observed_at_utc'), 'observation time')
    build=observed.get('client_build')
    if isinstance(build,bool) or not isinstance(build,int) or build<=0:
        raise SchemaError('client build must be a positive integer')
    heroes={h['id']:h for h in snapshot['heroes']}
    rows=[]
    for obs in observed['observations']:
        if not isinstance(obs,dict) or not isinstance(obs.get('ability'),str) or not isinstance(obs.get('hero_id'),int):
            raise SchemaError('invalid observation identity')
        value=obs.get('cooldown_seconds')
        if isinstance(value,bool) or not isinstance(value,(int,float)) or value<0 or not math.isfinite(value):
            raise SchemaError('invalid observed cooldown')
        hero=heroes.get(obs['hero_id']);ability=next((x for x in hero['abilities'] if x['name']==obs['ability']),None) if hero else None
        stat=ability.get('cooldown') if ability else None
        api=stat.get('value') if isinstance(stat,dict) else None
        unit=stat.get('unit') if isinstance(stat,dict) else None
        if isinstance(api,bool) or not isinstance(api,(int,float)) or unit!='s':result='uncomparable'
        else:result='match' if api==value else 'mismatch'
        source_version=hero['provenance']['source_version'] if hero else None
        rows.append({'hero_id':obs['hero_id'],'ability':obs['ability'],'client_seconds':value,'api_seconds':api,'api_unit':unit,'result':result,'client_build':build,'api_client_version':source_version,'same_version':source_version==build if source_version is not None else None})
    return {'observed_at_utc':observed['observed_at_utc'],'results':rows,'note':'Displayed cooldown comparison only; cross-build matches do not establish full patch equivalence.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--observations',type=Path,required=True);p.add_argument('--store',type=Path,default=None);args=p.parse_args()
    source=args.observations.resolve()
    if source==REPOSITORY or REPOSITORY in source.parents:p.error('Observations must be kept outside the repository')
    snap,_,fallback=Store(args.store or private_root()/'roster').load();result=compare(snap,json.loads(source.read_text(encoding='utf-8-sig')));result['last_known_good_fallback']=fallback
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
