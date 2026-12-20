"""Offline checks for sanitized aggregation; no upstream response fixtures."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('probe', Path(__file__).resolve().parents[1] / 'scripts' / 'qualification' / 'probe.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class SummaryTests(unittest.TestCase):
    def test_build_counts_are_sorted_and_not_invented(self):
        rows = [{'hero_build_id': 2, 'matches': 3, 'wins': 2, 'losses': 1, 'players': 2}, {'hero_build_id': 1, 'matches': 5, 'wins': 1, 'losses': 4, 'players': 4}]
        result = probe.summarize(rows)
        self.assertEqual(result['sum_returned_matches'], 8)
        self.assertEqual(result['top_by_matches'][0]['hero_build_id'], 1)

    def test_does_not_emit_user_content(self):
        row = {'hero_build': {'hero_build_id': 1, 'name': 'private test text', 'version': 2}, 'num_favorites': 3}
        self.assertNotIn('private test text', str(probe.summarize([row])))

    def test_tree_only_includes_single_point_prefixes(self):
        rows = [{'abilities': [1], 'matches': 10, 'wins': 5}, {'abilities': [1, 2], 'matches': 4, 'wins': 3}]
        self.assertEqual(len(probe.summarize(rows)['one_point_prefixes']), 1)

    def test_flow_counts_nodes_without_emitting_payload(self):
        flow = {'nodes': [{'column': 0, 'item_id': 1, 'matches': 2, 'wins': 1}], 'edges': [], 'baseline': {'matches': 3}}
        self.assertEqual(probe.summarize(flow)['top_nodes_by_phase'][0]['matches'], 2)


if __name__ == '__main__':
    unittest.main()
