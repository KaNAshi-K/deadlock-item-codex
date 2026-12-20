"""Adapt existing roster profiles and API-shaped build statistics to tracking schema."""
from .acquire_roster import validate_snapshot as validate_roster
from .hero_profile import profile
from .normalize import normalize_build_stats
from .tracking import validate_tracking
from .validation import SchemaError, utc, text


def _fresh(value,as_of,max_age,label):
    age=(utc(as_of,'as of')-utc(value,label)).total_seconds()
    if age<0 or age>max_age:raise SchemaError(label+' is future-dated or stale')
    return age


def adapt(bundle,*,as_of,max_age_seconds):
    if not isinstance(bundle,dict) or not isinstance(max_age_seconds,int) or isinstance(max_age_seconds,bool) or max_age_seconds<0:raise SchemaError('invalid pipeline input')
    p=bundle.get('provenance');
    if not isinstance(p,dict):raise SchemaError('missing provenance')
    source=text(p.get('source'),'source');retrieved=p.get('retrieved_at_utc');_fresh(retrieved,as_of,max_age_seconds,'roster retrieval')
    if not isinstance(bundle.get('roster_recovered_previous',False),bool):raise SchemaError('invalid roster recovery indicator')
    records=bundle.get('heroes')
    if not isinstance(records,list) or not records:raise SchemaError('missing heroes')
    heroes=[];hero_sources=[]
    for record in records:
        if not isinstance(record,dict):raise SchemaError('invalid hero')
        if 'hero' in record and 'abilities' in record:
            hero=profile(record['hero'],record['abilities'],p)
        else:
            hero=record
            provenance=hero.get('provenance')
            if not isinstance(provenance,dict):raise SchemaError('missing hero provenance')
            _fresh(provenance.get('retrieved_at_utc'),as_of,max_age_seconds,'hero retrieval')
            if provenance.get('source_version')!=p.get('source_version'):raise SchemaError('hero version mismatch')
        heroes.append({k:hero[k] for k in ('id','name','abilities','base_stats','hero_scaling','portrait','icon','description','role','playstyle','availability') if k in hero})
        hero_sources.append({'hero_id':hero['id'],'provenance':hero.get('provenance')})
    raw=bundle.get('build_stats')
    stats=[];state='unavailable' if raw is None else 'provided'
    if raw is not None:
        if not isinstance(raw,list):raise SchemaError('invalid build statistics')
        window=bundle.get('window');sp=bundle.get('stats_provenance',p)
        if not isinstance(window,dict) or not isinstance(sp,dict) or 'match_average_badge_min' not in window:raise SchemaError('missing statistics provenance or badge filter')
        stat_source=text(sp.get('source'),'stats source');stat_time=sp.get('retrieved_at_utc');_fresh(stat_time,as_of,max_age_seconds,'statistics retrieval')
        if utc(window.get('end_utc'),'window end')>utc(stat_time,'statistics retrieval'):raise SchemaError('statistics window ends after retrieval')
        _fresh(window.get('end_utc'),as_of,max_age_seconds,'statistics window end')
        for row in raw:stats.append(normalize_build_stats(row,start=window.get('start_utc'),end=window.get('end_utc'),badge_min=window.get('match_average_badge_min'),source=stat_source,retrieved_at=stat_time))
    item_input=bundle.get('items');items=None;item_provenance=None
    if item_input is not None:
        if not isinstance(item_input,dict) or not isinstance(item_input.get('records'),list) or not isinstance(item_input.get('provenance'),dict):raise SchemaError('invalid item input')
        ip=item_input['provenance'];text(ip.get('source'),'item source');_fresh(ip.get('retrieved_at_utc'),as_of,max_age_seconds,'item retrieval')
        if p.get('source_version') is None or ip.get('source_version')!=p.get('source_version'):raise SchemaError('item version unknown or mismatched')
        items=item_input['records'];item_provenance={'source':ip['source'],'retrieved_at_utc':ip['retrieved_at_utc'],'source_version':ip['source_version']}
    patch=bundle.get('reported_patch')
    if patch is not None:
        if not isinstance(patch,dict):raise SchemaError('invalid reported patch')
        text(patch.get('id'),'reported patch id');text(patch.get('source'),'patch source');_fresh(patch.get('retrieved_at_utc'),as_of,max_age_seconds,'patch retrieval')
    snapshot={'schema_version':1,'provenance':{'source':source,'retrieved_at_utc':retrieved},'source_version':p.get('source_version'),'reported_patch':patch,'heroes':sorted(heroes,key=lambda h:h['id']),'items':items,'build_stats':sorted(stats,key=lambda r:(r['hero_id'],r['build_id'])),'pipeline_provenance':{'statistics_status':state,'items_status':'provided' if items is not None else 'unavailable','items_provenance':item_provenance,'hero_sources':sorted(hero_sources,key=lambda h:h['hero_id']),'roster_recovered_previous':bundle.get('roster_recovered_previous',False),'source_generation_time':None,'upstream_cache_age':None,'freshness_basis':'retrieval time only'}}
    validate_tracking(snapshot)
    return snapshot


def roster_bundle(snapshot):
    validate_roster(snapshot)
    source_version=snapshot.get('source_version');retrieved=snapshot.get('roster_retrieved_at_utc')
    return {'provenance':{'source':'Deadlock API roster','source_version':source_version,'retrieved_at_utc':retrieved},'heroes':snapshot['heroes'],'build_stats':None}
