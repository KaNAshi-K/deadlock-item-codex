"""Private, single-writer data maintenance; no publication or secrets."""
import argparse
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import time
from .acquire_roster import acquire
from .common import REPOSITORY,atomic_write,canonical,digest,external_dir
from .http import Client
from .locking import PipelineLock
from .pipeline_adapter import adapt,roster_bundle
from .pipeline_backup import backup_store,prune_backups,retention_plan
from .ranking import rank_builds
from .refresh_tracking import refresh,history
from .snapshot import Store,SnapshotError
from .storage import migrate_store,private_root
from ..artifact_registry import ARTIFACTS
from ..check_private_data import validate_artifact


def now():return datetime.now(timezone.utc).isoformat()


def safe_root(path):
    path=Path(path).resolve()
    if path==REPOSITORY or REPOSITORY in path.parents or path in REPOSITORY.parents:raise ValueError('Private root must be outside the repository')
    return external_dir(path)


def read_input(path):
    path=Path(path)
    if path.is_symlink() or not path.is_file():raise ValueError('Invalid input file')
    path=path.resolve();data=path.read_bytes()
    if len(data)>32*1024*1024:raise ValueError('Input exceeds size limit')
    if REPOSITORY in path.parents:
        rel=path.relative_to(REPOSITORY).as_posix();entry=ARTIFACTS.get(rel,{})
        if entry.get('kind')!='synthetic' or validate_artifact(rel,data):raise ValueError('Only pinned synthetic repository fixtures are accepted')
    return json.loads(data.decode('utf-8-sig'))


class Capture:
    def __init__(self):self.snapshot=None
    def update(self,value,validate):validate(value);self.snapshot=value;return digest(value)


class PacedClient:
    def __init__(self,client,*,interval=1.0,limit=150,clock=time.monotonic,sleep=time.sleep):
        if isinstance(interval,bool) or not isinstance(interval,(int,float)) or not math.isfinite(interval) or interval<1 or isinstance(limit,bool) or not isinstance(limit,int) or limit<1:raise ValueError('Unsafe pacing')
        self.client,self.interval,self.limit,self.clock,self.sleep=client,interval,limit,clock,sleep;self.last=None;self.calls=0
    def get(self,*args,**kwargs):
        if self.calls>=self.limit:raise RuntimeError('Request budget exhausted')
        if self.last is not None:
            delay=self.interval-(self.clock()-self.last)
            if delay>0:self.sleep(delay)
        self.last=self.clock();self.calls+=1
        return self.client.get(*args,**kwargs)


def acquire_bundle(client=None,*,sleep=time.sleep,clock=time.monotonic):
    capture=Capture();acquire(PacedClient(client or Client(),sleep=sleep,clock=clock),capture,sleep=sleep)
    return roster_bundle(capture.snapshot)


def add_stats(bundle,stats):
    if not isinstance(stats,dict):raise ValueError('Invalid statistics input')
    bundle=dict(bundle);bundle['window']=stats['window'];bundle['build_stats']=stats['build_stats'];bundle['stats_provenance']=stats['provenance'];return bundle


def ranking_summary(snapshot,as_of,max_age_seconds,min_matches):
    groups={}
    for row in snapshot['build_stats']:
        w=row['observation_window'];key=(row['hero_id'],w['start_utc'],w['end_utc'],row['match_average_badge_min'],row['source'])
        groups.setdefault(key,[]).append(row)
    suppressed=0
    for (hero,start,end,badge,source),rows in sorted(groups.items(),key=lambda x:str(x[0])):
        r=rank_builds(rows,hero_id=hero,start=start,end=end,badge_min=badge,source=source,as_of=as_of,min_matches=min_matches,max_age_seconds=max_age_seconds,qualified=False)
        suppressed+=r['exclusions'].get('unqualified',0)
        if r['adjusted']:raise RuntimeError('Unqualified rankings must remain suppressed')
    windows=sorted({(key[1],key[2],str(key[3])) for key in groups})
    return {'cohorts':len(groups),'observation_windows':[{'start_utc':start,'end_utc':end,'match_average_badge_min':None if badge=='None' else int(badge)} for start,end,badge in windows],'rows_suppressed':suppressed,'qualification':'unqualified; no rankings published'}


def run(root,supplier,*,as_of=None,max_age_seconds=86400,min_matches=20,retain_backups=None):
    if isinstance(max_age_seconds,bool) or not isinstance(max_age_seconds,int) or max_age_seconds<0:raise ValueError('Invalid freshness limit')
    if isinstance(min_matches,bool) or not isinstance(min_matches,int) or min_matches<1:raise ValueError('Invalid sample threshold')
    if retain_backups is not None and (isinstance(retain_backups,bool) or not isinstance(retain_backups,int) or retain_backups<2):raise ValueError('Retain at least two backups')
    root=safe_root(root)
    with PipelineLock(root):
        store=Store(root/'snapshots');promoted=False
        try:
            bundle=supplier();as_of=as_of or now()
            snapshot=adapt(bundle,as_of=as_of,max_age_seconds=max_age_seconds)
            ranks=ranking_summary(snapshot,as_of,max_age_seconds,min_matches)
            result=refresh(store,snapshot,as_of=as_of,max_age_seconds=max_age_seconds);promoted=True
            backup=backup_store(store,root/'backups')
            plan=retention_plan(root/'backups',backup,retain_backups) if retain_backups is not None else None
            pruned=prune_backups(root/'backups',backup,retain_backups) if plan else 0
            report={'status':'ok','snapshot_sha256':result['snapshot_sha256'],'recovered_previous':result['recovered_previous'],'heroes':len(snapshot['heroes']),'statistics_rows':len(snapshot['build_stats']),'statistics_status':snapshot['pipeline_provenance']['statistics_status'],'items_status':snapshot['pipeline_provenance']['items_status'],'item_count':None if snapshot['items'] is None else len(snapshot['items']),'roster_recovered_previous':snapshot['pipeline_provenance']['roster_recovered_previous'],'freshness':result['freshness'],'source_version':snapshot['source_version'],'upstream_freshness':'unknown','reported_patch_status':'provided' if snapshot['reported_patch'] else 'unknown','patch_attribution':'unknown','changes':result['changes'],'rankings':ranks,'backup_verified':True,'backups_pruned':pruned,'retention':plan}
        except Exception as exc:
            try:_,last,fallback=store.load();lkg=True
            except SnapshotError:last=None;fallback=False;lkg=False
            report={'status':'partial' if promoted else 'failed','error_type':type(exc).__name__,'snapshot_promoted':promoted,'last_known_good':lkg,'recovered_previous':fallback,'last_snapshot_sha256':last,'backup_verified':False}
        atomic_write(root/'last-report.json',canonical(report))
        return report


def restore(root,backup_id,target):
    root=safe_root(root)
    if len(backup_id)!=64 or any(c not in '0123456789abcdef' for c in backup_id):raise ValueError('Invalid backup ID')
    target=Path(target)
    if target.exists() or target.is_symlink():raise ValueError('Restore target must not exist')
    target=target.resolve()
    if target==REPOSITORY or REPOSITORY in target.parents or target in REPOSITORY.parents or target==root or root in target.parents or target in root.parents:raise ValueError('Restore must be separate from repository and pipeline root')
    with PipelineLock(root):
        source=root/'backups'/backup_id
        if source.is_symlink() or not source.is_dir() or source.resolve().parent!=(root/'backups').resolve():raise ValueError('Unsafe backup path')
        saved=Store(source);_,version,fallback=saved.load();chain=history(saved)
        if fallback or version!=backup_id or chain['partial']:raise SnapshotError('Backup is incomplete or corrupt')
        return migrate_store(source,target)


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('refresh');p.add_argument('--root',type=Path,default=None);src=p.add_mutually_exclusive_group(required=True);src.add_argument('--bundle',type=Path);src.add_argument('--roster-store',type=Path);src.add_argument('--live-roster',action='store_true');p.add_argument('--confirm-api-terms',action='store_true');p.add_argument('--stats',type=Path);p.add_argument('--items',type=Path);p.add_argument('--patch-metadata',type=Path);p.add_argument('--as-of');p.add_argument('--max-age-seconds',type=int,default=86400);p.add_argument('--min-matches',type=int,default=20);p.add_argument('--retain-backups',type=int)
    r=sub.add_parser('restore');r.add_argument('--root',type=Path,required=True);r.add_argument('--backup',required=True);r.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='restore':
        try:result=restore(args.root,args.backup,args.output)
        except Exception as exc:print(json.dumps({'status':'failed','error_type':type(exc).__name__},sort_keys=True));return 1
        print(json.dumps(result,sort_keys=True));return 0
    if args.live_roster and not args.confirm_api_terms:parser.error('Live acquisition requires confirmed API access terms')
    if args.retain_backups is not None and args.retain_backups<2:parser.error('Retain at least two backups')
    root=args.root or private_root()/'pipeline'
    def supplier():
        if args.bundle:bundle=read_input(args.bundle)
        elif args.roster_store:
            snap,_,fallback=Store(safe_root(args.roster_store)).load();bundle=roster_bundle(snap);bundle['roster_recovered_previous']=fallback
        else:bundle=acquire_bundle()
        if args.stats:bundle=add_stats(bundle,read_input(args.stats))
        if args.items:bundle=dict(bundle);bundle['items']=read_input(args.items)
        if args.patch_metadata:bundle=dict(bundle);bundle['reported_patch']=read_input(args.patch_metadata)
        return bundle
    try:result=run(root,supplier,as_of=args.as_of,max_age_seconds=args.max_age_seconds,min_matches=args.min_matches,retain_backups=args.retain_backups)
    except Exception as exc:result={'status':'failed','error_type':type(exc).__name__}
    print(json.dumps(result,sort_keys=True));return 0 if result['status']=='ok' else 1
if __name__=='__main__':raise SystemExit(main())
