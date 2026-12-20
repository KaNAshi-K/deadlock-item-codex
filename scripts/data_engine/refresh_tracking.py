"""Refresh an external private snapshot store from a normalized local input."""
import argparse
import json
from pathlib import Path
from .common import canonical, digest
from .snapshot import Store, SnapshotError
from .tracking import compare, freshness, validate_tracking
from .validation import utc


def refresh(store, snapshot, *, as_of, max_age_seconds=86400):
    # Validate completely before mutating any snapshot or pointer.
    validate_tracking(snapshot)
    if '_tracking_previous_sha256' in snapshot: raise ValueError('reserved history link in input')
    fresh=freshness(snapshot,as_of,max_age_seconds)
    if fresh['stale']: raise ValueError('stale input rejected')
    try: previous, previous_id, fallback=store.load()
    except SnapshotError:
        if any((store.root/name).exists() for name in ('current.json','previous.json')): raise
        previous,previous_id,fallback=None,None,False
    if previous:
        validate_tracking(previous)
        if utc(snapshot['provenance']['retrieved_at_utc'],'retrieved')<utc(previous['provenance']['retrieved_at_utc'],'previous'):
            raise ValueError('out-of-order input rejected')
    summary=compare(previous,snapshot)
    previous_content={k:v for k,v in previous.items() if k!='_tracking_previous_sha256'} if previous else None
    if previous_content==snapshot:
        promoted=previous
    else:
        promoted=dict(snapshot)
        if previous_id: promoted['_tracking_previous_sha256']=previous_id
    version=store.update(promoted,validate_tracking)
    return {'snapshot_sha256':version,'previous_sha256':previous_id,'recovered_previous':fallback,'freshness':fresh,'changes':summary,'qualification':'unqualified; no patch-to-match attribution'}


def history(store):
    """Follow checksum-verified links between successfully promoted snapshots."""
    current, current_id, fallback=store.load()
    chain=[];seen=set();partial=False
    for _ in range(10000):
        if current_id in seen: raise SnapshotError('history cycle')
        seen.add(current_id);validate_tracking(current);chain.append((current,current_id))
        ident=current.get('_tracking_previous_sha256')
        if not ident: break
        try:
            candidate=json.loads((store.root/(ident+'.json')).read_bytes())
            if digest(candidate)!=ident: raise ValueError('checksum mismatch')
            current,current_id=candidate,ident
        except (OSError,ValueError,TypeError):
            partial=True;break
    else: partial=True
    chain.reverse()
    return {'recovered_previous':fallback,'partial':partial,'versions':[{'sha256':ident,'source_version':snap.get('source_version'),'reported_patch':snap.get('reported_patch'),'retrieved_at_utc':snap['provenance']['retrieved_at_utc'],'source':snap['provenance']['source']} for snap,ident in chain], 'changes':compare(chain[-2][0],chain[-1][0]) if len(chain)>1 else None}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path);p.add_argument('--history',action='store_true');p.add_argument('--store',required=True,type=Path);p.add_argument('--as-of');p.add_argument('--max-age-seconds',type=int,default=86400);args=p.parse_args()
    if args.history:
        if args.input: p.error('--history cannot be combined with --input')
        result=history(Store(args.store))
    else:
        if not args.input or not args.as_of: p.error('--input and --as-of are required for refresh')
        data=json.loads(args.input.read_text(encoding='utf-8-sig'))
        result=refresh(Store(args.store),data,as_of=args.as_of,max_age_seconds=args.max_age_seconds)
    print(canonical(result).decode(),end='')
if __name__=='__main__': main()
