"""Private hero profile adapter. Does not publish or evaluate scaling formulae."""
from .normalize import normalize_hero
from .validation import SchemaError, optional_scalar, text, utc


def mapping(value, label):
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise SchemaError(label + ' must be an object')
    return value


def profile(hero, abilities, provenance):
    if not isinstance(provenance, dict):
        raise SchemaError('provenance must be an object')
    source = text(provenance.get('source'), 'source')
    retrieved = provenance.get('retrieved_at_utc')
    utc(retrieved, 'retrieved at')
    hero_retrieved = provenance.get('hero_retrieved_at_utc')
    if hero_retrieved is not None:
        utc(hero_retrieved, 'hero retrieved at')
    version = provenance.get('source_version')
    if version is not None and (isinstance(version, bool) or not isinstance(version, (int, str))):
        raise SchemaError('source version must be text, integer or null')
    result = normalize_hero(hero, abilities)
    images = mapping(hero.get('images'), 'images')
    desc = mapping(hero.get('description'), 'hero description')
    starts = mapping(hero.get('starting_stats'), 'starting stats')
    result.update({'portrait': text(images.get('icon_hero_card_webp') or images.get('icon_hero_card'), 'portrait', optional=True),
        'icon': text(images.get('icon_image_small_webp') or images.get('icon_image_small'), 'icon', optional=True),
        'description': text(desc.get('lore'), 'lore', optional=True),
        'role': text(desc.get('role'), 'role', optional=True),
        'playstyle': text(desc.get('playstyle'), 'playstyle', optional=True),
        'base_stats': [], 'hero_scaling': mapping(hero.get('scaling_stats'), 'hero scaling'),
        'provenance': {'source': source, 'retrieved_at_utc': retrieved, 'hero_retrieved_at_utc': hero_retrieved, 'source_version': version}})
    for key, stat in sorted(starts.items()):
        if not isinstance(stat, dict):
            raise SchemaError('base stat must be an object')
        result['base_stats'].append({'key': text(key, 'stat key'), 'value': optional_scalar(stat.get('value'), 'base stat value'),
            'unit': text(stat.get('unit'), 'base stat unit', optional=True), 'display_name': text(stat.get('display_stat_name'), 'display name', optional=True)})
    by_id = {a['id']: a for a in abilities}
    for ability in result['abilities']:
        original = by_id[ability['id']]
        descriptions = mapping(original.get('description'), 'ability description')
        for upgrade in ability['upgrade_levels']:
            upgrade['description'] = text(descriptions.get('t%d_desc' % upgrade['level']), 'upgrade description', optional=True)
        ability['cooldown'] = next((s for s in ability['stats'] if s['key'].lower() == 'abilitycooldown'), None)
    return result
