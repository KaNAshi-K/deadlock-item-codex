"""Offline catalog adapters. Real payloads stay in memory and require explicit permission."""
import json
from datetime import datetime, timezone

from .integration_readiness import summarize
from .snapshot import Store


def synthetic_catalog(files):
    """Use the existing beta packager's generated catalog, never the public catalog."""
    items = json.loads(files['docs/items.json'])
    heroes = json.loads(files['hero-preview/heroes.json'])
    return {'version': 'synthetic-beta-v1', 'items': items, 'heroes': heroes}


def private_catalog(root, *, permission_confirmed=False):
    """Return private inputs only for a fresh, version-matched pair."""
    if permission_confirmed is not True:
        raise ValueError('Private source permission has not been confirmed')
    store = Store(root)
    snapshot, _, recovered = store.load()
    summary = summarize(snapshot, 'tracking', datetime.now(timezone.utc).isoformat())
    if recovered:
        raise ValueError('Snapshot recovery requires review')
    if not summary['retrieval_fresh'] or not summary['items'] or not summary['item_version_matches']:
        raise ValueError('Private catalog is stale, incomplete or version mismatched')
    provenance = snapshot['pipeline_provenance']['items_provenance']
    from .validation import utc
    item_age = (datetime.now(timezone.utc) - utc(provenance['retrieved_at_utc'], 'item retrieval')).total_seconds()
    if not 0 <= item_age <= 86400 or not provenance.get('source'):
        raise ValueError('Item provenance is stale or incomplete')
    items = snapshot['items']
    identifiers = {item['id'] for item in items}
    for item in items:
        if (not isinstance(item.get('name'), str) or not item['name'].strip()
                or item.get('category') not in ('weapon', 'vitality', 'spirit')
                or type(item.get('cost')) is not int or item['cost'] < 0):
            raise ValueError('Item incompatible with Build Lab')
        for field in ('components', 'upgrades'):
            refs = item.get(field)
            if not isinstance(refs, list) or any(not isinstance(ref, str) or ref not in identifiers or ref == item['id'] for ref in refs):
                raise ValueError('Unresolved item relationship')
    allowed = ('id', 'name', 'category', 'cost', 'components', 'upgrades')
    return {'version': summary['version'],
            'items': [{key: item[key] for key in allowed} for item in items],
            'heroes': {'demo': False, 'heroes': [
                {key: value for key, value in hero.items() if key not in ('portrait', 'icon')}
                for hero in snapshot['heroes']]}}
