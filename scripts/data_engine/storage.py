"""Private persistent store configuration and verified migration."""
import json
import os
from pathlib import Path
import re
from .common import atomic_write, digest, external_dir
from .snapshot import Store, SnapshotError


def private_root():
    override = os.environ.get('DEADLOCK_CODEX_DATA_DIR')
    if override:
        if not Path(override).is_absolute():
            raise ValueError('DEADLOCK_CODEX_DATA_DIR must be absolute')
        return external_dir(override)
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA')
        if not base:
            raise ValueError('LOCALAPPDATA is required or set DEADLOCK_CODEX_DATA_DIR')
        return external_dir(Path(base) / 'DeadlockCodex' / 'private-data')
    return external_dir(Path(os.environ.get('XDG_DATA_HOME', str(Path.home() / '.local' / 'share'))) / 'deadlock-codex' / 'private-data')


def migrate_store(source, target):
    source = Path(source).resolve()
    target = external_dir(target)
    if source == target or source in target.parents or target in source.parents:
        raise ValueError('source and target must be separate')
    old = Store(source)
    _, current, _ = old.load()
    records = {}
    for path in source.glob('*.json'):
        if path.name in ('current.json','previous.json'):
            continue
        if not re.fullmatch(r'[0-9a-f]{64}\.json',path.name):
            raise SnapshotError('unexpected source file')
        data = path.read_bytes()
        if digest(json.loads(data)) != path.stem:
            raise SnapshotError('source snapshot checksum mismatch')
        records[path.name] = data
    pointers = {}
    for name in ('current.json','previous.json'):
        path = source/name
        if path.exists():
            _, version = old._read(name)
            if version + '.json' not in records:
                raise SnapshotError('missing snapshot for pointer')
            pointers[name] = path.read_bytes()
    if 'current.json' not in pointers:
        raise SnapshotError('no valid current pointer')
    allowed = set(records) | set(pointers)
    if any(entry.name not in allowed for entry in target.iterdir()):
        raise SnapshotError('destination contains unexpected files')
    for name, data in {**records, **pointers}.items():
        dest = target/name
        if dest.exists() and dest.read_bytes() != data:
            raise SnapshotError('destination conflict')
    for name,data in records.items():
        atomic_write(target/name,data)
    for name in ('previous.json','current.json'):
        if name in pointers:
            atomic_write(target/name,pointers[name])
    restored, version, fallback = Store(target).load()
    if fallback or version != current or digest(restored) != current:
        raise SnapshotError('destination verification failed')
    if 'previous.json' in pointers:
        Store(target)._read('previous.json')
    return {'snapshots':len(records),'current':current,'previous_preserved':'previous.json' in pointers}
