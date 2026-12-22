import tempfile
import unittest
from pathlib import Path

from scripts.build_functional_beta import render
from scripts.data_engine.integration_catalog import private_catalog, synthetic_catalog
from scripts.data_engine.integration_readiness import assess


class IntegrationTests(unittest.TestCase):
    def test_synthetic_catalog_uses_only_demo_records(self):
        catalog = synthetic_catalog(render(['build-lab']))
        self.assertEqual(catalog['version'], 'synthetic-beta-v1')
        self.assertTrue(catalog['heroes']['demo'])
        self.assertEqual({row['id'] for row in catalog['items']}, {'demo_1', 'demo_2', 'demo_3'})

    def test_permission_gate_precedes_read(self):
        with self.assertRaisesRegex(ValueError, 'permission'):
            private_catalog(None)

    def test_missing_store_is_not_created(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'missing'
            with self.assertRaisesRegex(ValueError, 'unavailable'):
                assess(path, 'tracking', '2026-01-01T00:00:00+00:00')
            self.assertFalse(path.exists())
