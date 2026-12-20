import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.data_engine.hero_profile import profile
from scripts.data_engine.validation import SchemaError

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/'tests/fixtures/hero_demo.json').read_text(encoding='utf-8'))

class HeroProfileTests(unittest.TestCase):
    def test_synthetic_profiles_have_unknowns_and_uncomputed_scaling(self):
        for item in FIXTURE['heroes']:
            h=profile(item['hero'],item['abilities'],FIXTURE['provenance'])
            self.assertIsNone(h['portrait']); self.assertIsNone(h['icon'])
            self.assertEqual(len(h['abilities']),1)
            self.assertIsNone(h['abilities'][0]['cooldown']['value'])
            self.assertEqual(h['abilities'][0]['cooldown']['scaling']['class_name'],'demo_formula')
            self.assertIsNotNone(h['abilities'][0]['upgrade_levels'][0]['description'])
            self.assertIsNone(h['base_stats'][0]['value'])
            self.assertIsNone(h['provenance']['source_version'])

    def test_incomplete_ability_and_optional_hero_fields(self):
        h=profile({'id':7,'name':'Fixture'},[{'type':'ability','id':8,'name':'Test'}],FIXTURE['provenance'])
        self.assertIsNone(h['description']);self.assertIsNone(h['abilities'][0]['description'])
        self.assertEqual(h['abilities'][0]['upgrade_levels'],[]);self.assertIsNone(h['abilities'][0]['cooldown'])

    def test_malformed_records_are_rejected(self):
        bad=copy.deepcopy(FIXTURE['heroes'][0]);bad['hero']['starting_stats']=[]
        with self.assertRaises(SchemaError):profile(bad['hero'],bad['abilities'],FIXTURE['provenance'])
        bad=copy.deepcopy(FIXTURE['heroes'][0]);bad['abilities'][0]['id']=None
        with self.assertRaises(SchemaError):profile(bad['hero'],bad['abilities'],FIXTURE['provenance'])
        with self.assertRaises(SchemaError):profile({'id':1,'name':'Fixture'},[],{'source':'x','retrieved_at_utc':'not-a-date'})

    def test_demo_generation_is_deterministic_and_private_output_guard(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/'data.json'
            args=[sys.executable,'-m','scripts.create_hero_preview','--input',str(ROOT/'tests/fixtures/hero_demo.json'),'--output',str(dest)]
            subprocess.run(args,cwd=ROOT,check=True,capture_output=True); first=dest.read_bytes()
            subprocess.run(args,cwd=ROOT,check=True,capture_output=True);self.assertEqual(first,dest.read_bytes())
            self.assertEqual(first,(ROOT/'hero-preview/heroes.json').read_bytes().replace(b'\r\n',b'\n'))
            denied=subprocess.run([sys.executable,'-m','scripts.create_hero_preview','--input',str(ROOT/'tests/fixtures/synthetic_engine.json'),'--output',str(ROOT/'hero-preview/forbidden.json'),'--demo'],cwd=ROOT,capture_output=True)
            self.assertNotEqual(denied.returncode,0);self.assertFalse((ROOT/'hero-preview/forbidden.json').exists())

if __name__=='__main__':unittest.main()
