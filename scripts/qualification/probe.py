"""Bounded, opt-in live API qualification. Raw cache stays outside the repository."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://api.deadlock-api.com'
HEADERS = {'User-Agent': 'Deadlock-Codex-qualification/1.0', 'Accept': 'application/json'}
HEROES = {'Infernus': 1, 'Vindicta': 3, 'Dynamo': 11}


def summarize(data):
    if isinstance(data, list):
        out = {'rows': len(data)}
        if data and isinstance(data[0], dict) and 'hero_build_id' in data[0]:
            ordered = sorted(data, key=lambda x: x.get('matches', 0), reverse=True)
            out['top_by_matches'] = [{k: row.get(k) for k in ('hero_build_id', 'matches', 'wins', 'losses', 'players')} for row in ordered[:3]]
            out['sum_returned_matches'] = sum(row.get('matches', 0) for row in data)
        elif data and isinstance(data[0], dict) and 'abilities' in data[0]:
            out['one_point_prefixes'] = [{'ability_id': x['abilities'][0], 'matches': x['matches'], 'wins': x['wins']} for x in data if len(x['abilities']) == 1]
        elif data and isinstance(data[0], dict) and 'hero_build' in data[0]:
            out['builds'] = [{'build_id': x['hero_build'].get('hero_build_id'), 'version': x['hero_build'].get('version'), 'last_updated_timestamp': x['hero_build'].get('last_updated_timestamp'), 'favorites': x.get('num_favorites'), 'weekly_favorites': x.get('num_weekly_favorites')} for x in data]
        elif data and isinstance(data[0], dict) and 'class_name' in data[0] and 'type' in data[0]:
            out['types'] = {kind: sum(x.get('type') == kind for x in data) for kind in sorted({str(x.get('type')) for x in data})}
            out['assets'] = [{'id': x.get('id'), 'name': x.get('name'), 'property_count': len(x.get('properties') or {}), 'has_upgrades': bool(x.get('upgrades'))} for x in data]
        return out
    if isinstance(data, dict):
        out = {k: (len(data[k]) if isinstance(data.get(k), list) and k in ('nodes', 'edges') else data.get(k)) for k in ('summary', 'baseline', 'reached_per_column', 'nodes', 'edges') if k in data}
        if 'nodes' in data:
            out['top_nodes_by_phase'] = [{k: row.get(k) for k in ('column', 'item_id', 'matches', 'wins')} for phase in range(4) for row in sorted((n for n in data['nodes'] if n['column'] == phase), key=lambda n: n.get('matches', 0), reverse=True)[:1]]
        return out
    raise ValueError('Unexpected response type')


def fetch(path, params, cache_dir, timeout=30, retries=2):
    query = urllib.parse.urlencode(sorted(params.items()))
    url = BASE + path + ('?' + query if query else '')
    cache = Path(cache_dir) / (hashlib.sha256(url.encode()).hexdigest() + '.json')
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    entry = {'url': url, 'requested_at_utc': started}
    if cache.exists() and time.time() - cache.stat().st_mtime < 3600:
        entry.update(status=200, cached=True)
        return json.loads(cache.read_text(encoding='utf-8')), entry
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=timeout) as response:
                body = response.read()
                data = json.loads(body)
                cache.write_bytes(body)
                entry.update(status=response.status, cached=False, bytes=len(body), clickhouse_compressed_bytes=response.headers.get('X-CH-Read-Compressed-Bytes'))
                return data, entry
        except urllib.error.HTTPError as exc:
            entry.update(status=exc.code, error='HTTPError', retry_after=exc.headers.get('Retry-After'))
            if exc.code not in (429, 503) or attempt == retries:
                return None, entry
            try:
                delay = max(1, int(exc.headers.get('Retry-After', '2')))
                if delay > 60:
                    return None, entry
            except ValueError:
                delay = 2 ** (attempt + 1)
            time.sleep(delay)
        except (OSError, ValueError) as exc:
            entry.update(status=None, error=type(exc).__name__)
            return None, entry
    return None, entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-dir', default=str(Path(tempfile.gettempdir()) / 'deadlock-codex-qualification-cache'))
    parser.add_argument('--days', type=int, default=7, choices=range(1, 15))
    args = parser.parse_args()
    cache = Path(args.cache_dir).resolve()
    repository = Path(__file__).resolve().parents[2]
    if cache == repository or repository in cache.parents:
        parser.error('Raw response cache must be outside the repository')
    cache.mkdir(parents=True, exist_ok=True)
    end = int(time.time()) // 3600 * 3600
    start = end - args.days * 86400
    results = {'window_utc': [dt.datetime.fromtimestamp(x, dt.timezone.utc).isoformat() for x in (start, end)], 'requests': []}
    def run(label, path, params):
        data, info = fetch(path, params, cache)
        info['label'] = label
        if data is not None:
            info['summary'] = summarize(data)
        results['requests'].append(info)
        return data
    roster = run('active roster', '/v1/assets/heroes', {'only_active': 'true'})
    if roster is None:
        print(json.dumps(results, indent=2)); return 1
    byid = {x['id']: x for x in roster}
    for name, hero in HEROES.items():
        h = byid.get(hero)
        if not h or not h.get('player_selectable') or h.get('disabled'):
            results['requests'].append({'label': name, 'error': 'not verified selectable'}); continue
        results['requests'].append({'label': name + ' roster metadata', 'id': hero, 'name': h['name'], 'player_selectable': h['player_selectable'], 'disabled': h['disabled'], 'hero_item_slots': len(h.get('items', {})), 'scaling_stat_fields': len(h.get('scaling_stats', {}))})
        run(name + ' assets', '/v1/assets/items/by-hero-id/' + str(hero), {})
        for page in (0, 10):
            run(name + ' favorites page ' + str(page), '/v1/builds', {'hero_id': hero, 'limit': 10, 'start': page, 'only_latest': 'true', 'sort_by': 'favorites', 'sort_direction': 'desc'})
        common = {'min_unix_timestamp': start, 'max_unix_timestamp': end, 'min_matches': 20}
        for label, extra in [('all', {}), ('average badge >= 80', {'min_average_badge': 80})]:
            run(name + ' build stats ' + label, '/v1/analytics/hero-build-stats', dict(common, hero_ids=hero, **extra))
        run(name + ' ability tree', '/v1/analytics/ability-order-tree', dict(common, hero_id=hero))
        run(name + ' item flow', '/v1/analytics/item-flow-stats', dict(common, hero_ids=hero))
    print(json.dumps(results, indent=2))
    return int(any('error' in row for row in results['requests']))


if __name__ == '__main__':
    raise SystemExit(main())
