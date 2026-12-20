"""Normalize a deliberately narrow, versioned subset of upstream records."""
from .validation import SchemaError, optional_scalar, positive_id, text, utc, validate_stats


def normalize_hero(hero, abilities):
    if not isinstance(hero, dict) or not isinstance(abilities, list):
        raise SchemaError('hero must be an object and abilities an array')
    hero_id = positive_id(hero.get('id'), 'hero id')
    name = text(hero.get('name'), 'hero name')
    seen, out = set(), []
    for ability in abilities:
        if not isinstance(ability, dict) or ability.get('type') != 'ability':
            raise SchemaError('unexpected ability schema')
        aid = positive_id(ability.get('id'), 'ability id')
        if aid in seen:
            raise SchemaError('duplicate ability id')
        seen.add(aid)
        desc = ability.get('description')
        if desc is not None and not isinstance(desc, dict):
            raise SchemaError('description must be an object or null')
        description = text(desc.get('desc') if desc else None, 'ability description', optional=True)
        props = ability.get('properties')
        if props is None:
            props = {}
        if not isinstance(props, dict):
            raise SchemaError('properties must be an object')
        stats = []
        for key, prop in sorted(props.items()):
            if not isinstance(prop, dict):
                raise SchemaError('property must be an object')
            scale = prop.get('scale_function')
            if scale is not None and not isinstance(scale, (dict, str)):
                raise SchemaError('unexpected scaling shape')
            stats.append({'key': text(key, 'stat key'), 'value': optional_scalar(prop.get('value'), 'stat value'), 'unit': text(prop.get('postfix'), 'unit', optional=True), 'display_units': text(prop.get('display_units'), 'display units', optional=True), 'scaling': scale})
        upgrades = ability.get('upgrades') or []
        if not isinstance(upgrades, list) or any(not isinstance(x, dict) for x in upgrades):
            raise SchemaError('upgrades must be an array of objects')
        for level in upgrades:
            entries = level.get('property_upgrades', [])
            if not isinstance(entries, list):
                raise SchemaError('property upgrades must be an array')
            for entry in entries:
                if not isinstance(entry, dict):
                    raise SchemaError('property upgrade must be an object')
                text(entry.get('name'), 'upgrade property name')
                optional_scalar(entry.get('bonus'), 'upgrade bonus')
        out.append({'id': aid, 'name': text(ability.get('name'), 'ability name'), 'description': description, 'upgrade_levels': [{'level': i + 1, 'data': level} for i, level in enumerate(upgrades)], 'stats': stats})
    if not out:
        raise SchemaError('at least one ability required')
    return {'id': hero_id, 'name': name, 'abilities': sorted(out, key=lambda x: x['id'])}


def normalize_build_stats(row, *, start, end, badge_min, source, retrieved_at):
    if not isinstance(row, dict):
        raise SchemaError('build stats must be an object')
    validate_stats(row)
    if utc(start, 'window start') >= utc(end, 'window end'):
        raise SchemaError('observation window must be increasing')
    utc(retrieved_at, 'retrieved at')
    if badge_min is not None and (isinstance(badge_min, bool) or not isinstance(badge_min, int) or not 0 <= badge_min <= 116):
        raise SchemaError('invalid match-average badge')
    return {'hero_id': positive_id(row.get('hero_id'), 'hero id'), 'build_id': positive_id(row.get('hero_build_id'), 'build id'), 'wins': row['wins'], 'losses': row['losses'], 'matches': row['matches'], 'sample_size': row['matches'], 'observation_window': {'start_utc': start, 'end_utc': end}, 'match_average_badge_min': badge_min, 'source': text(source, 'source'), 'retrieved_at_utc': retrieved_at, 'revision': None, 'patch': None}
