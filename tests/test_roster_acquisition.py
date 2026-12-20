import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.data_engine.acquire_roster import acquire, classify
from scripts.data_engine.snapshot import Store
from scripts.data_engine.validation import SchemaError
from scripts.create_roster_demo import make_demo


def hero(i):
 return {'id':i,'name':'Synthetic hero','player_selectable':True,'disabled':False,'in_development':False,'needs_testing':False,'images':{},'starting_stats':{},'description':{}}

class FakeClient:
 def __init__(self,fail=False):self.fail=fail
 def get(self,path,params=None,max_age=0):
  if path.endswith('client-versions'):return [1,2]
  if path.endswith('/heroes'):return [hero(1),hero(2)]
  if self.fail and path.endswith('/2'):raise RuntimeError('upstream failure')
  return [{'id':int(path.rsplit('/',1)[1])+100,'type':'ability','name':'Synthetic'}]

class AcquisitionTests(unittest.TestCase):
 def test_synthetic_roster_scales_without_real_game_content(self):
  self.assertEqual(len(make_demo(2)['heroes']),2)
  self.assertEqual(len(make_demo(63)['heroes']),63)
  with self.assertRaises(ValueError):make_demo(0)

 def test_availability_flags_preserve_uncertainty(self):
  self.assertEqual(classify(hero(1)),'selectable')
  self.assertEqual(classify(hero(1)|{'in_development':True}),'selectable_test_flagged')
  self.assertEqual(classify(hero(1)|{'player_selectable':False,'disabled':True,'needs_testing':True}),'inactive_development_or_testing')
  self.assertEqual(classify(hero(1)|{'player_selectable':False,'disabled':True}),'inactive_unclassified')
  with self.assertRaises(SchemaError):classify({'id':1})

 def test_private_acquisition_and_failed_refresh_preserves_snapshot(self):
  with tempfile.TemporaryDirectory() as d:
   store=Store(d);summary=acquire(FakeClient(),store,sleep=lambda _:None);self.assertEqual(summary['coverage']['profiles'],2)
   current=store.load()[1]
   with self.assertRaises(RuntimeError):acquire(FakeClient(fail=True),store,sleep=lambda _:None)
   self.assertEqual(store.load()[1],current)
   obj=store.load()[0];self.assertEqual(obj['heroes'][0]['provenance']['source_version'],2)
   self.assertIsNone(obj['heroes'][0]['portrait'])

if __name__=='__main__':unittest.main()
