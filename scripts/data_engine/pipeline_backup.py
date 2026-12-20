"""Private backup, verification and explicit retention of content-addressed snapshots."""
import json
import re
from pathlib import Path
from .common import digest,external_dir
from .refresh_tracking import history
from .snapshot import Store,SnapshotError
from .storage import migrate_store

HASH=re.compile(r'^[0-9a-f]{64}$')


def backup_store(source,backup_root):
    root=external_dir(backup_root);_,version,fallback=source.load()
    if fallback:raise SnapshotError('Refuse backup of corrupt current pointer')
    target=root/version
    if target.is_symlink() or target.resolve().parent!=root:raise SnapshotError('unsafe backup path')
    if target.exists() and not target.is_dir():raise SnapshotError('invalid backup target')
    if target.exists():
        for path in target.iterdir():
            if path.is_symlink() or not path.is_file() or path.resolve().parent!=target or not (path.name in ('current.json','previous.json') or re.fullmatch(r'[0-9a-f]{64}\.json',path.name)):
                raise SnapshotError('unexpected backup content')
            if path.name not in ('current.json','previous.json'):
                try:
                    if digest(json.loads(path.read_bytes()))!=path.stem:raise ValueError('checksum mismatch')
                except (OSError,ValueError,TypeError):raise SnapshotError('corrupt backup blob') from None
        saved=Store(target);summary=history(saved)
        if summary['partial'] or saved.load()[1]!=version or saved.load()[2]:raise SnapshotError('backup verification failed')
        return version
    migrate_store(source.root,target)
    store=Store(target);summary=history(store)
    if summary['partial'] or store.load()[1]!=version:raise SnapshotError('backup verification failed')
    return version


def retention_plan(backup_root,current,keep):
    if isinstance(keep,bool) or not isinstance(keep,int) or keep<2:raise ValueError('retain at least two backups')
    root=external_dir(backup_root);valid=[];ignored=0
    for path in root.iterdir():
        if path.is_symlink() or not path.is_dir() or not HASH.fullmatch(path.name):ignored+=1;continue
        try:
            store=Store(path);_,version,fallback=store.load();h=history(store)
            if fallback or version!=path.name or h['partial']:raise SnapshotError('unverified backup')
            valid.append((path.stat().st_mtime_ns,path.name))
        except (SnapshotError,OSError,ValueError):ignored+=1
    if current not in {x[1] for x in valid}:raise SnapshotError('current verified backup missing')
    valid.sort(reverse=True);protected={current}
    for _,ident in valid:
        if len(protected)>=keep:break
        protected.add(ident)
    return {'verified':len(valid),'ignored':ignored,'keep':keep,'candidates':[ident for _,ident in valid if ident not in protected]}


def prune_backups(backup_root,current,keep):
    root=external_dir(backup_root);plan=retention_plan(root,current,keep);targets=[]
    for ident in plan['candidates']:
        if not HASH.fullmatch(ident):raise SnapshotError('invalid backup identifier')
        target=root/ident
        if target.is_symlink() or target.resolve().parent!=root or not target.is_dir():raise SnapshotError('unsafe backup directory')
        files=list(target.iterdir())
        for path in files:
            if path.is_symlink() or not path.is_file() or path.resolve().parent!=target or not (path.name in ('current.json','previous.json') or re.fullmatch(r'[0-9a-f]{64}\.json',path.name)):
                raise SnapshotError('unexpected backup content')
            if path.name not in ('current.json','previous.json'):
                try:
                    if digest(json.loads(path.read_bytes()))!=path.stem:raise ValueError('checksum mismatch')
                except (OSError,ValueError,TypeError):raise SnapshotError('corrupt backup blob') from None
        if (target/'previous.json').exists():Store(target)._read('previous.json')
        targets.append((target,files))
    # All resolved paths are checked before deleting only known regular files.
    for target,files in targets:
        for path in files:path.unlink()
        target.rmdir()
    return len(targets)
