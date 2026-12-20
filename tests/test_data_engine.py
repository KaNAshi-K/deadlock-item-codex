import copy
import email.message
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.data_engine.cache import Cache
from scripts.data_engine.common import canonical, digest
from scripts.data_engine.http import Client, RetrievalError, retry_delay
from scripts.data_engine.normalize import normalize_hero, normalize_build_stats
from scripts.data_engine.report import report, validate_snapshot
from scripts.data_engine.snapshot import SnapshotError, Store
from scripts.data_engine.validation import SchemaError
from baseline_integrity import canonical_runtime_bytes

FIXTURE = json.loads((Path(__file__).parent / 'fixtures' / 'synthetic_engine.json').read_text(encoding='utf-8-sig'))


def snapshot():
    p = FIXTURE['provenance']; w = FIXTURE['window']
    return {'schema_version': 1, 'provenance': p, 'heroes': [normalize_hero(x['hero'], x['abilities']) for x in FIXTURE['heroes']], 'build_stats': [normalize_build_stats(x, start=w['start_utc'], end=w['end_utc'], badge_min=w['match_average_badge_min'], source=p['source'], retrieved_at=p['retrieved_at_utc']) for x in FIXTURE['build_stats']]}


def http_error(code, header=None):
    headers = email.message.Message()
    if header is not None:
        headers['Retry-After'] = str(header)
    return HTTPError('https://api.deadlock-api.com/v1/test', code, 'error', headers, None)


class EngineTests(unittest.TestCase):
    def test_valid_normalization_and_deterministic_hash(self):
        data = snapshot(); validate_snapshot(data)
        self.assertEqual(len(data['heroes']), 3)
        stat = data['build_stats'][0]
        self.assertEqual((stat['matches'], stat['sample_size'], stat['match_average_badge_min']), (10, 10, 80))
        self.assertIsNone(stat['revision']); self.assertIsNone(stat['patch'])
        self.assertEqual(digest(data), digest(copy.deepcopy(data)))
        self.assertTrue(report(data, as_of='2026-01-03T00:00:00Z')['stale'])
        self.assertFalse(report(data, as_of='2026-01-01T01:00:00Z')['stale'])
        self.assertEqual(data['heroes'][0]['abilities'][0]['upgrade_levels'][0]['level'], 1)

    def test_optional_and_missing_fields(self):
        record = FIXTURE['heroes'][1]
        self.assertIsNone(normalize_hero(record['hero'], record['abilities'])['abilities'][0]['description'])
        with self.assertRaises(SchemaError): normalize_hero({'name': 'missing id'}, record['abilities'])
        with self.assertRaises(SchemaError): normalize_hero(record['hero'], [])

    def test_malformed_and_schema_changes_fail_closed(self):
        h = copy.deepcopy(FIXTURE['heroes'][0]); h['abilities'][0]['properties'] = []
        with self.assertRaises(SchemaError): normalize_hero(h['hero'], h['abilities'])
        h['abilities'][0]['properties'] = {'bad': {'scale_function': ['new schema']}}
        with self.assertRaises(SchemaError): normalize_hero(h['hero'], h['abilities'])
        s = snapshot(); s['schema_version'] = 2
        with self.assertRaises(SchemaError): validate_snapshot(s)
        bad = FIXTURE['build_stats'][0] | {'wins': 999}
        with self.assertRaises(SchemaError): normalize_build_stats(bad, start='2026-01-01T00:00:00Z', end='2026-01-02T00:00:00Z', badge_min=80, source='fixture', retrieved_at='2026-01-03T00:00:00Z')

    def test_pagination_and_exhaustion(self):
        client = Client()
        with patch.object(client, 'get', side_effect=[[1, 2], [3]]) as get:
            self.assertEqual(list(client.pages('/v1/builds', page_size=2)), [[1, 2], [3]])
            self.assertEqual(get.call_args_list[1].args[1]['start'], 2)
        with patch.object(client, 'get', return_value=[1, 2]):
            with self.assertRaises(RetrievalError): list(client.pages('/v1/builds', page_size=2, max_pages=2))

    def test_rate_limit_retry_and_exhaustion(self):
        sleeps = []; calls = [http_error(429, 3), io.BytesIO(b'{"ok":true}')]
        def opener(*args, **kwargs):
            result = calls.pop(0)
            if isinstance(result, Exception): raise result
            return result
        self.assertEqual(Client(opener=opener, sleep=sleeps.append).get('/v1/test'), {'ok': True})
        self.assertEqual(sleeps, [3])
        def fail(*args, **kwargs): raise http_error(503, 1)
        with self.assertRaises(RetrievalError): Client(opener=fail, sleep=lambda _: None, attempts=2).get('/v1/test')
        def long_wait(*args, **kwargs): raise http_error(429, 120)
        with self.assertRaises(RetrievalError): Client(opener=long_wait, sleep=self.fail).get('/v1/test')
        self.assertEqual(retry_delay('2', 0), 2)

    def test_cache_corruption_is_miss(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Cache(tmp); cache.put('url', {'a': 1}, now=100)
            self.assertEqual(cache.get('url', 20, now=110), {'a': 1})
            self.assertIsNone(cache.get('url', 5, now=110))
            cache._path('url').write_text('{broken', encoding='utf-8')
            self.assertIsNone(cache.get('url', 20, now=110))

    def test_failed_update_and_corrupt_current_recover(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(tmp); first = snapshot(); first_id = store.update(first, validate_snapshot)
            bad = copy.deepcopy(first); bad['schema_version'] = 99
            with self.assertRaises(SchemaError): store.update(bad, validate_snapshot)
            self.assertEqual(store.load()[1], first_id)
            second = copy.deepcopy(first); second['heroes'][0]['name'] = 'changed'
            with patch('scripts.data_engine.snapshot.atomic_write', side_effect=OSError('disk full')):
                with self.assertRaises(OSError): store.update(second, validate_snapshot)
            self.assertEqual(store.load()[1], first_id)
            second_id = store.update(second, validate_snapshot)
            self.assertEqual(report(second, first)['hero_ids_changed'], [1])
            (Path(tmp) / (second_id + '.json')).write_text('{}', encoding='utf-8')
            recovered, recovered_id, fallback = store.load()
            self.assertTrue(fallback); self.assertEqual(recovered_id, first_id); self.assertEqual(recovered, first)

    def test_lf_and_crlf_checks_preserve_other_bytes(self):
        self.assertEqual(canonical_runtime_bytes('index.html', b'a\r\nb\r\n'), b'a\nb\n')
        self.assertEqual(canonical_runtime_bytes('index.html', b'a\nb\n'), b'a\nb\n')
        self.assertNotEqual(canonical_runtime_bytes('items.json', b'a\r\n'), b'a\n')
        with self.assertRaises(ValueError): canonical_runtime_bytes('app.js', b'a\rb')


if __name__ == '__main__': unittest.main()
