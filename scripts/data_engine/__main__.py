"""Build a private snapshot from local API-shaped JSON; no network or publication."""
import argparse
import json
from pathlib import Path
from .common import canonical
from .normalize import normalize_build_stats, normalize_hero
from .report import human, report, validate_snapshot
from .snapshot import SnapshotError, Store


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Local API-shaped fixture or authorized private export')
    parser.add_argument('--store', type=Path, required=True, help='Private snapshot directory outside repository')
    parser.add_argument('--as-of', help='Explicit UTC time for deterministic freshness assessment')
    parser.add_argument('--max-age-seconds', type=int, default=86400)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding='utf-8-sig'))
    provenance = payload['provenance']
    heroes = sorted((normalize_hero(x['hero'], x['abilities']) for x in payload['heroes']), key=lambda x: x['id'])
    stats = sorted((normalize_build_stats(x, start=payload['window']['start_utc'], end=payload['window']['end_utc'], badge_min=payload['window'].get('match_average_badge_min'), source=provenance['source'], retrieved_at=provenance['retrieved_at_utc']) for x in payload['build_stats']), key=lambda x: (x['hero_id'], x['build_id']))
    snapshot = {'schema_version': 1, 'provenance': provenance, 'heroes': heroes, 'build_stats': stats}
    store = Store(args.store)
    try:
        previous, _, _ = store.load()
    except SnapshotError:
        previous = None
    summary = report(snapshot, previous, as_of=args.as_of, max_age_seconds=args.max_age_seconds)
    store.update(snapshot, validate_snapshot)
    print(human(summary), end='')
    print(canonical(summary).decode('utf-8'), end='')


if __name__ == '__main__':
    main()
