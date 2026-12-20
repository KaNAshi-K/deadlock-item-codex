import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from scripts.data_engine.refresh_tracking import refresh, history
from scripts.data_engine.snapshot import Store, SnapshotError
from scripts.data_engine.tracking import compare, freshness, validate_tracking
from scripts.data_engine.validation import SchemaError
from scripts.generate_meta_demo import build

START='2026-01-09T00:00:00Z'; LATER='2026-01-10T00:00:00Z'
def sample(): return build(START,'v1','demo a',50)
class TrackingTests(unittest.TestCase):
 def test_diff_version_patch_hero_ability_item_and_stats(self):
  a=sample();b=copy.deepcopy(a);b['source_version']='v2';b['reported_patch']['id']='demo b';b['heroes'][0]['name']='Changed';b['heroes'][0]['abilities'][0]['name']='Changed';b['items'][0]['value']=11;b['build_stats'][0].update(wins=55,losses=45)
  diff=compare(a,b);self.assertEqual(diff['source_version'],'changed');self.assertEqual(diff['reported_patch'],'reported id changed')
  for key in ('heroes','abilities','items'):self.assertEqual(diff[key]['changed'],1)
  self.assertEqual(diff['statistics']['changed_comparable_rows'],1)
  b['build_stats'][0]['observation_window']['start_utc']='2026-01-02T00:00:00Z';self.assertEqual(compare(a,b)['statistics']['incomparable_rows'],1)
  b=copy.deepcopy(a);b['build_stats'][0]['revision']=None;self.assertEqual(compare(a,b)['statistics']['incomparable_rows'],1)
 def test_unknown_and_validation(self):
  a=sample();b=copy.deepcopy(a);b['reported_patch']=None;b['source_version']=None;b['items']=None
  diff=compare(a,b);self.assertEqual(diff['reported_patch'],'unknown');self.assertEqual(diff['source_version'],'unknown');self.assertIsNone(diff['items'])
  b=copy.deepcopy(a);b['reported_patch']['source']='different';self.assertEqual(compare(a,b)['reported_patch'],'unknown')
  b=copy.deepcopy(a);b['items'].append(copy.deepcopy(b['items'][0]));self.assertRaises(SchemaError,validate_tracking,b)
 def test_stale_bad_update_and_lkg(self):
  with tempfile.TemporaryDirectory() as d:
   store=Store(d);a=sample();first=refresh(store,a,as_of=START);before=(store.root/'current.json').read_bytes()
   stale=copy.deepcopy(a);stale['source_version']='v2'
   with self.assertRaises(ValueError):refresh(store,stale,as_of=LATER,max_age_seconds=0)
   malformed=copy.deepcopy(a);malformed['items']='bad'
   with self.assertRaises(SchemaError):refresh(store,malformed,as_of=START)
   self.assertEqual((store.root/'current.json').read_bytes(),before)
   b=copy.deepcopy(a);b['source_version']='v2';b['provenance']['retrieved_at_utc']=LATER
   second=refresh(store,b,as_of=LATER);self.assertNotEqual(first['snapshot_sha256'],second['snapshot_sha256'])
   h=history(store);self.assertEqual(len(h['versions']),2);self.assertEqual(h['changes']['source_version'],'changed')
   (store.root/'current.json').write_text('corrupt')
   self.assertTrue(history(store)['recovered_previous'])
   c=copy.deepcopy(b);c['source_version']='v3';third=refresh(store,c,as_of=LATER);self.assertTrue(third['recovered_previous']);self.assertEqual(third['previous_sha256'],first['snapshot_sha256'])
   self.assertEqual(store.load()[1],third['snapshot_sha256'])
 def test_linked_history_and_idempotence(self):
  with tempfile.TemporaryDirectory() as d:
   store=Store(d);a=sample();first=refresh(store,a,as_of=START)
   self.assertEqual(refresh(store,a,as_of=START)['snapshot_sha256'],first['snapshot_sha256'])
   for i in (2,3):
    b=copy.deepcopy(a);b['source_version']='v'+str(i);refresh(store,b,as_of=START)
   h=history(store);self.assertEqual([x['source_version'] for x in h['versions']],['v1','v2','v3']);self.assertFalse(h['partial'])
   (store.root/(h['versions'][1]['sha256']+'.json')).write_text('corrupt')
   self.assertTrue(history(store)['partial'])
 def test_source_mismatch_suppressed(self):
  a=sample();b=copy.deepcopy(a);b['provenance']['source']='different'
  self.assertIsNone(compare(a,b)['heroes']);self.assertIn('suppressed',compare(a,b)['statistics']['status'])
 def test_out_of_order_and_freshness(self):
  with tempfile.TemporaryDirectory() as d:
   store=Store(d);b=sample();b['provenance']['retrieved_at_utc']=LATER;refresh(store,b,as_of=LATER)
   with self.assertRaises(ValueError):refresh(store,sample(),as_of=LATER)
   self.assertEqual(store.load()[0],b)
  self.assertTrue(freshness(sample(),LATER,1)['stale'])
 def test_demo_determinism(self):
  path=Path('meta-preview/demo.json');before=path.read_bytes();subprocess.run([sys.executable,'-m','scripts.generate_meta_demo'],check=True);self.assertEqual(path.read_bytes(),before)
if __name__=='__main__':unittest.main()
