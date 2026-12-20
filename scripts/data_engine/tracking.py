"""Private source-version and reported patch change analysis; no patch causality inferred."""
from .common import digest
from .report import validate_snapshot
from .validation import SchemaError, text, utc


def validate_tracking(snapshot):
    validate_snapshot(snapshot)
    link=snapshot.get('_tracking_previous_sha256')
    if link is not None and (not isinstance(link,str) or len(link)!=64 or any(c not in '0123456789abcdef' for c in link)): raise SchemaError('invalid history link')
    version=snapshot.get('source_version')
    if version is not None and (isinstance(version,bool) or not isinstance(version,(int,str)) or str(version).strip()==''):
        raise SchemaError('invalid source version')
    patch=snapshot.get('reported_patch')
    if patch is not None:
        if not isinstance(patch,dict): raise SchemaError('invalid patch metadata')
        text(patch.get('id'),'reported patch id'); text(patch.get('source'),'patch metadata source')
    items=snapshot.get('items')
    if items is not None:
        if not isinstance(items,list): raise SchemaError('items must be an array or unknown')
        seen=set()
        for item in items:
            if not isinstance(item,dict): raise SchemaError('invalid item')
            ident=text(item.get('id'),'item id')
            if ident in seen: raise SchemaError('duplicate item id')
            seen.add(ident)
    digest(snapshot)  # Reject non-finite or non-JSON values.


def changes(old,new):
    oldkeys,newkeys=set(old),set(new)
    return {'added':len(newkeys-oldkeys),'removed':len(oldkeys-newkeys),'changed':sum(old[k]!=new[k] for k in oldkeys & newkeys)}


def compare(previous,current):
    validate_tracking(current)
    if previous is None:
        return {'source_version':'unknown','reported_patch':'unknown','heroes':None,'abilities':None,'items':None,'statistics':{'status':'no previous snapshot'}}
    validate_tracking(previous)
    if previous['provenance']['source']!=current['provenance']['source']:
        return {'source_version':'unknown','reported_patch':'unknown','heroes':None,'abilities':None,'items':None,'statistics':{'status':'source mismatch; comparisons suppressed'}}
    a,b=previous.get('source_version'),current.get('source_version')
    source_version='unknown' if a is None or b is None else ('unchanged' if a==b else 'changed')
    a,b=previous.get('reported_patch'),current.get('reported_patch')
    patch='unknown' if not a or not b or a['source']!=b['source'] else ('unchanged' if a['id']==b['id'] else 'reported id changed')
    heroes=lambda s:{h['id']:{k:v for k,v in h.items() if k!='abilities'} for h in s['heroes']}
    abilities=lambda s:{(h['id'],a['id']):a for h in s['heroes'] for a in h['abilities']}
    olditems,newitems=previous.get('items'),current.get('items')
    oldcontainer=previous.get('pipeline_provenance');newcontainer=current.get('pipeline_provenance')
    oldprov=oldcontainer.get('items_provenance') if isinstance(oldcontainer,dict) else None;newprov=newcontainer.get('items_provenance') if isinstance(newcontainer,dict) else None
    pipeline_items='pipeline_provenance' in previous or 'pipeline_provenance' in current
    item_source_unknown=pipeline_items and (not isinstance(oldprov,dict) or not isinstance(newprov,dict) or oldprov.get('source')!=newprov.get('source'))
    items=None if olditems is None or newitems is None or item_source_unknown else changes({i['id']:i for i in olditems},{i['id']:i for i in newitems})
    oldstats={(x['hero_id'],x['build_id']):x for x in previous['build_stats']};newstats={(x['hero_id'],x['build_id']):x for x in current['build_stats']}
    comparable=changed=incomparable=0
    for k in oldstats.keys() & newstats.keys():
        x,y=oldstats[k],newstats[k]
        if any('match_average_badge_min' not in row or not row.get('revision') or not row.get('patch') for row in (x,y)) or (x['observation_window'],x.get('match_average_badge_min'),x['source'],x.get('revision'),x.get('patch'))!=(y['observation_window'],y.get('match_average_badge_min'),y['source'],y.get('revision'),y.get('patch')):
            incomparable+=1;continue
        comparable+=1;changed+=any(x[f]!=y[f] for f in ('wins','losses','matches'))
    return {'source_version':source_version,'reported_patch':patch,'heroes':changes(heroes(previous),heroes(current)),'abilities':changes(abilities(previous),abilities(current)),'items':items,'statistics':{'status':'observational only; no patch attribution','comparable_rows':comparable,'changed_comparable_rows':changed,'incomparable_rows':incomparable,'added_rows':len(newstats.keys()-oldstats.keys()),'removed_rows':len(oldstats.keys()-newstats.keys())}}


def freshness(snapshot,as_of,max_age_seconds):
    validate_tracking(snapshot)
    if isinstance(max_age_seconds,bool) or not isinstance(max_age_seconds,int) or max_age_seconds<0: raise SchemaError('invalid maximum age')
    age=(utc(as_of,'as of')-utc(snapshot['provenance']['retrieved_at_utc'],'retrieved at')).total_seconds()
    if age<0: raise SchemaError('retrieval is in the future')
    return {'age_seconds':age,'stale':age>max_age_seconds,'as_of_utc':as_of,'max_age_seconds':max_age_seconds}
