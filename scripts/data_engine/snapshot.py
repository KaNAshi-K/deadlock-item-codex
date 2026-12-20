"""Content-addressed, atomic snapshots with validated last-known-good fallback."""
import json
from .common import atomic_write, canonical, digest, external_dir


class SnapshotError(Exception):
    pass


class Store:
    def __init__(self, path):
        self.root = external_dir(path)

    def _read(self, pointer):
        try:
            record = json.loads((self.root / pointer).read_bytes())
            version = record['version']
            if not isinstance(version, str) or len(version) != 64 or any(c not in '0123456789abcdef' for c in version):
                raise ValueError('bad version')
            snapshot = json.loads((self.root / (version + '.json')).read_bytes())
            if digest(snapshot) != version:
                raise ValueError('snapshot checksum mismatch')
            return snapshot, version
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise SnapshotError('snapshot unavailable or corrupt') from exc

    def load(self):
        for name in ('current.json', 'previous.json'):
            try:
                snapshot, version = self._read(name)
                return snapshot, version, name == 'previous.json'
            except SnapshotError:
                continue
        raise SnapshotError('no valid snapshot')

    def update(self, snapshot, validate):
        validate(snapshot)  # No state is mutated if validation fails.
        version = digest(snapshot)
        content = canonical(snapshot)
        target = self.root / (version + '.json')
        if target.exists() and target.read_bytes() != content:
            raise SnapshotError('existing content-addressed snapshot is corrupt')
        atomic_write(target, content)
        try:
            _, old, _ = self.load()
        except SnapshotError:
            old = None
        if old and old != version:
            atomic_write(self.root / 'previous.json', canonical({'version': old}))
        atomic_write(self.root / 'current.json', canonical({'version': version}))
        return version
