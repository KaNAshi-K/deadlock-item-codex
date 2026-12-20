"""Opt-in bounded, version-pinned private roster acquisition and coverage report."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from .hero_profile import profile
from .http import Client
from .snapshot import Store
from .storage import private_root
from .validation import SchemaError, positive_id


def now():
    return datetime.now(timezone.utc).isoformat()


def classify(hero):
    for key in ('player_selectable', 'disabled', 'in_development', 'needs_testing'):
        if not isinstance(hero.get(key), bool):
            raise SchemaError('missing or malformed availability flag: ' + key)
    if hero['player_selectable'] and not hero['disabled']:
        return 'selectable_test_flagged' if hero['in_development'] or hero['needs_testing'] else 'selectable'
    if hero['in_development'] or hero['needs_testing']:
        return 'inactive_development_or_testing'
    return 'inactive_unclassified'


def coverage(profiles, classes):
    result = {'classification': dict(sorted(Counter(classes).items())), 'profiles': len(profiles),
              'abilities': 0, 'heroes_missing_portrait': 0, 'heroes_missing_icon': 0,
              'heroes_missing_description': 0, 'heroes_missing_playstyle': 0,
              'heroes_without_base_stats': 0, 'base_stats': 0, 'base_stats_missing_value': 0,
              'base_stats_missing_unit': 0, 'abilities_missing_description': 0,
              'abilities_without_upgrades': 0, 'upgrade_levels': 0,
              'upgrade_levels_missing_description': 0, 'abilities_without_cooldown_field': 0, 'abilities_missing_cooldown_value': 0,
              'abilities_with_scaling_metadata': 0}
    for hero in profiles:
        result['heroes_missing_portrait'] += not bool(hero['portrait'])
        result['heroes_missing_icon'] += not bool(hero['icon'])
        result['heroes_missing_description'] += not bool(hero['description'])
        result['heroes_missing_playstyle'] += not bool(hero['playstyle'])
        result['heroes_without_base_stats'] += not bool(hero['base_stats'])
        for stat in hero['base_stats']:
            result['base_stats'] += 1
            result['base_stats_missing_value'] += stat['value'] is None
            result['base_stats_missing_unit'] += not bool(stat['unit'])
        for ability in hero['abilities']:
            result['abilities'] += 1
            result['abilities_missing_description'] += not bool(ability['description'])
            result['abilities_without_upgrades'] += not bool(ability['upgrade_levels'])
            result['abilities_without_cooldown_field'] += ability['cooldown'] is None
            result['abilities_missing_cooldown_value'] += ability['cooldown'] is None or ability['cooldown']['value'] is None
            result['abilities_with_scaling_metadata'] += any(s['scaling'] is not None for s in ability['stats'])
            for level in ability['upgrade_levels']:
                result['upgrade_levels'] += 1
                result['upgrade_levels_missing_description'] += not bool(level['description'])
    return result


def validate_snapshot(snapshot):
    if snapshot.get('schema_version') != 1 or not snapshot.get('heroes'):
        raise SchemaError('invalid roster snapshot')
    ids = [positive_id(h.get('id'), 'hero id') for h in snapshot['heroes']]
    if len(ids) != len(set(ids)):
        raise SchemaError('duplicate hero ID')
    if len(ids) != snapshot['coverage']['profiles']:
        raise SchemaError('coverage count mismatch')


def acquire(client, store, sleep=time.sleep):
    versions = client.get('/v1/assets/client-versions', max_age=0)
    if not isinstance(versions, list) or not versions or any(isinstance(v, bool) or not isinstance(v, int) or v <= 0 for v in versions):
        raise SchemaError('invalid versions response')
    version = max(versions)
    roster = client.get('/v1/assets/heroes', {'client_version': version}, max_age=0)
    roster_time = now()
    if not isinstance(roster, list) or not roster:
        raise SchemaError('empty or invalid roster')
    ids = [positive_id(h.get('id'), 'hero id') for h in roster]
    if len(ids) != len(set(ids)):
        raise SchemaError('duplicate roster ID')
    classes = [classify(h) for h in roster]
    selected = [(h, c) for h, c in zip(roster, classes) if c.startswith('selectable')]
    if not selected:
        raise SchemaError('no selectable heroes')
    heroes = []
    for hero, category in sorted(selected, key=lambda x: x[0]['id']):
        sleep(0.15)
        path = '/v1/assets/items/by-hero-id/' + str(hero['id'])
        data = client.get(path, {'client_version': version}, max_age=0)
        retrieved = now()
        p = profile(hero, data, {'source': 'https://api.deadlock-api.com' + path, 'retrieved_at_utc': retrieved,
                                  'hero_retrieved_at_utc': roster_time, 'source_version': version})
        p['availability'] = category
        heroes.append(p)
    summary = coverage(heroes, classes)
    snapshot = {'schema_version': 1, 'source_version': version, 'roster_retrieved_at_utc': roster_time,
                'coverage': summary, 'coverage_by_hero': [{'hero_id': h['id'], 'counts': coverage([h], [])} for h in heroes], 'heroes': heroes}
    version_id = store.update(snapshot, validate_snapshot)
    return {'snapshot_sha256': version_id, 'source_version': version, 'roster_retrieved_at_utc': roster_time,
            'coverage': summary, 'notes': ['Selectable is an API flag, not independently verified in-game availability.',
            'No distinction between unreleased and deprecated is inferred.', 'No scaling formula has been evaluated.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--store', default=None, help='Override the private snapshot directory')
    args = parser.parse_args()
    store = Path(args.store) if args.store else private_root() / 'roster'
    print(json.dumps(acquire(Client(), Store(store)), indent=2))


if __name__ == '__main__':
    main()
