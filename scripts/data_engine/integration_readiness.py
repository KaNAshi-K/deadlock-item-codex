"""Read verified local snapshots for integration readiness. No network or artifact output."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .pipeline_adapter import roster_bundle
from .snapshot import Store
from .tracking import validate_tracking
from .validation import utc


def assess(root, kind, as_of, max_age=86400):
    root = Path(root)
    if not root.is_dir():
        raise ValueError('Snapshot directory unavailable')
    snapshot, _, recovered = Store(root).load()
    return summarize(snapshot, kind, as_of, max_age, recovered)


def summarize(snapshot, kind, as_of, max_age=86400, recovered=False):
    if kind == 'roster':
        bundle = roster_bundle(snapshot)
        provenance, heroes = bundle['provenance'], bundle['heroes']
        version, items, item_source = provenance['source_version'], None, None
    else:
        validate_tracking(snapshot)
        provenance, heroes = snapshot['provenance'], snapshot['heroes']
        version, items = snapshot.get('source_version'), snapshot.get('items')
        item_source = snapshot.get('pipeline_provenance', {}).get('items_provenance')
    age = (utc(as_of, 'as of') - utc(provenance['retrieved_at_utc'], 'retrieval')).total_seconds()
    return {
        'kind': kind, 'version': version, 'retrieved_at_utc': provenance['retrieved_at_utc'],
        'retrieval_age_seconds': round(age), 'retrieval_fresh': 0 <= age <= max_age,
        'recovered': recovered, 'heroes': len(heroes),
        'heroes_with_stats': sum(bool(h.get('base_stats')) for h in heroes),
        'heroes_with_abilities': sum(bool(h.get('abilities')) for h in heroes),
        'abilities': sum(len(h.get('abilities', [])) for h in heroes),
        'abilities_with_upgrades': sum(bool(a.get('upgrade_levels')) for h in heroes for a in h.get('abilities', [])),
        'items': None if items is None else len(items),
        'item_version_matches': bool(item_source and version is not None and item_source.get('source_version') == version),
        'publication': 'blocked',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('roster', 'tracking'))
    parser.add_argument('store', type=Path)
    args = parser.parse_args()
    print(json.dumps(assess(args.store, args.kind, datetime.now(timezone.utc).isoformat()), indent=2))


if __name__ == '__main__':
    main()
