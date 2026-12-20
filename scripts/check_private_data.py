"""Reject recognizable private normalized snapshots in tracked or staged JSON."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def looks_private(value):
    if isinstance(value, list):
        return any(isinstance(row, dict) and (('player_selectable' in row and 'starting_stats' in row) or (row.get('type') == 'ability' and 'properties' in row and 'hero' in row)) for row in value)
    if not isinstance(value, dict) or value.get('demo') is True:
        return False
    heroes = value.get('heroes')
    return isinstance(heroes, list) and (value.get('demo') is False or 'coverage_by_hero' in value or any(isinstance(h, dict) and 'hero_scaling' in h and 'abilities' in h for h in heroes))


def check():
    paths=subprocess.check_output(['git','ls-files','--cached','--','*.json'],cwd=ROOT,text=True).splitlines()
    bad=[]
    for path in paths:
        blob=subprocess.run(['git','show',':'+path],cwd=ROOT,capture_output=True)
        candidates=[]
        if blob.returncode==0:candidates.append(blob.stdout)
        local=ROOT/path
        if local.is_file():candidates.append(local.read_bytes())
        for candidate in candidates:
            try:value=json.loads(candidate)
            except (ValueError,UnicodeDecodeError):continue
            if looks_private(value):bad.append(path);break
    if bad:
        print('Private snapshot structure detected:',', '.join(bad),file=sys.stderr)
        return 1
    print('PASS: no recognizable private roster snapshot in tracked/staged JSON.')
    return 0


if __name__=='__main__':raise SystemExit(check())
