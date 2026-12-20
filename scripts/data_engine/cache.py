"""Private cache: detect malformed or modified envelopes and treat them as misses."""
import json
import time
from .common import atomic_write, canonical, digest, external_dir


class Cache:
    def __init__(self, path):
        self.root = external_dir(path)

    def _path(self, key):
        return self.root / (digest(key) + '.json')

    def get(self, key, max_age, now=None):
        now = time.time() if now is None else now
        try:
            envelope = json.loads(self._path(key).read_bytes())
            if envelope['key'] != key or digest(envelope['data']) != envelope['sha256']:
                return None
            age = now - envelope['stored_at']
            if age < 0 or age > max_age:
                return None
            return envelope['data']
        except (OSError, ValueError, TypeError, KeyError):
            return None

    def put(self, key, data, now=None):
        now = time.time() if now is None else now
        envelope = {'key': key, 'stored_at': now, 'sha256': digest(data), 'data': data}
        atomic_write(self._path(key), canonical(envelope))
