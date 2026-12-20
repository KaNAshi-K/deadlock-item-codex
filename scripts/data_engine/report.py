"""Deterministic diff and reports with explicit freshness provenance."""
from .common import digest
from .validation import SchemaError, positive_id, text, utc, validate_stats


def validate_snapshot(snapshot):
    if not isinstance(snapshot, dict) or snapshot.get('schema_version') != 1:
        raise SchemaError('unsupported snapshot schema')
    provenance = snapshot.get('provenance')
    if not isinstance(provenance, dict) or not isinstance(provenance.get('source'), str) or not provenance['source']:
        raise SchemaError('missing source provenance')
    utc(provenance.get('retrieved_at_utc'), 'retrieved at')
    if not isinstance(snapshot.get('heroes'), list) or not isinstance(snapshot.get('build_stats'), list):
        raise SchemaError('snapshot collections missing')
    ids = set()
    for hero in snapshot['heroes']:
        if not isinstance(hero, dict):
            raise SchemaError('hero must be an object')
        hid = positive_id(hero.get('id'), 'hero id')
        if hid in ids:
            raise SchemaError('duplicate hero id')
        ids.add(hid)
        text(hero.get('name'), 'hero name')
        if not isinstance(hero.get('abilities'), list) or not hero['abilities']:
            raise SchemaError('hero abilities required')
        ability_ids = set()
        for ability in hero['abilities']:
            if not isinstance(ability, dict):
                raise SchemaError('ability must be an object')
            aid = positive_id(ability.get('id'), 'ability id')
            if aid in ability_ids:
                raise SchemaError('duplicate ability id')
            ability_ids.add(aid)
            text(ability.get('name'), 'ability name')
            if not isinstance(ability.get('stats'), list) or not isinstance(ability.get('upgrade_levels'), list):
                raise SchemaError('ability stats and levels required')
    seen = set()
    for row in snapshot['build_stats']:
        if not isinstance(row, dict):
            raise SchemaError('build stat must be an object')
        key = (positive_id(row.get('hero_id'), 'hero id'), positive_id(row.get('build_id'), 'build id'))
        if key in seen or key[0] not in ids:
            raise SchemaError('duplicate build stat or unknown hero')
        seen.add(key)
        validate_stats(row)
        if row.get('sample_size') != row['matches']:
            raise SchemaError('sample size mismatch')
        window = row.get('observation_window')
        if not isinstance(window, dict) or utc(window.get('start_utc'), 'window start') >= utc(window.get('end_utc'), 'window end'):
            raise SchemaError('invalid observation window')
        utc(row.get('retrieved_at_utc'), 'retrieved at')
        text(row.get('source'), 'source')


def report(snapshot, previous=None, *, as_of=None, max_age_seconds=86400):
    validate_snapshot(snapshot)
    old = {h['id']: h for h in previous.get('heroes', [])} if previous else {}
    new = {h['id']: h for h in snapshot['heroes']}
    age = None if as_of is None else int((utc(as_of, 'as of') - utc(snapshot['provenance']['retrieved_at_utc'], 'retrieved at')).total_seconds())
    if age is not None and age < 0:
        raise SchemaError('as-of time precedes retrieval')
    if max_age_seconds < 0:
        raise SchemaError('maximum age must be nonnegative')
    return {'as_of_utc': as_of, 'age_seconds': age, 'max_age_seconds': max_age_seconds, 'stale': None if age is None else age > max_age_seconds, 'schema_version': 1, 'snapshot_sha256': digest(snapshot), 'source': snapshot['provenance']['source'], 'retrieved_at_utc': snapshot['provenance']['retrieved_at_utc'], 'heroes': len(new), 'abilities': sum(len(h['abilities']) for h in new.values()), 'build_stat_rows': len(snapshot['build_stats']), 'hero_ids_added': sorted(new.keys() - old.keys()), 'hero_ids_removed': sorted(old.keys() - new.keys()), 'hero_ids_changed': sorted(i for i in new.keys() & old.keys() if new[i] != old[i]), 'freshness': 'unassessed' if age is None else ('stale' if age > max_age_seconds else 'within configured age')}


def human(result):
    return '\n'.join(['Data engine snapshot ' + result['snapshot_sha256'], 'Source: ' + result['source'], 'Retrieved UTC: ' + result['retrieved_at_utc'], f"Heroes: {result['heroes']}; abilities: {result['abilities']}; build-stat rows: {result['build_stat_rows']}", 'Added hero IDs: ' + str(result['hero_ids_added']), 'Removed hero IDs: ' + str(result['hero_ids_removed']), 'Changed hero IDs: ' + str(result['hero_ids_changed']), 'Freshness: ' + result['freshness']]) + '\n'
