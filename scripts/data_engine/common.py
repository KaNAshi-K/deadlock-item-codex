"""Shared deterministic JSON and safe external storage helpers."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

REPOSITORY = Path(__file__).resolve().parents[2]


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def external_dir(path):
    path = Path(path).resolve()
    if path == REPOSITORY or REPOSITORY in path.parents:
        raise ValueError('Raw cache and snapshot storage must be outside the repository')
    path.mkdir(parents=True, exist_ok=True)
    return path


def atomic_write(path, data):
    path = Path(path)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.pending-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
