import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from scripts.data_engine.snapshot import Store, SnapshotError
from scripts.data_engine.storage import migrate_store, private_root
from scripts.check_private_data import looks_private

class StorageTests(unittest.TestCase):
 def test_migration_preserves_history_and_lkg(self):
  with tempfile.TemporaryDirectory() as d:
   old=Store(Path(d)/'old');a=old.update({'v':1},lambda _:None);b=old.update({'v':2},lambda _:None)
   dst=Path(d)/'new';report=migrate_store(old.root,dst)
   self.assertEqual(report['snapshots'],2);self.assertEqual(report['current'],b);self.assertTrue(report['previous_preserved'])
   (dst/(b+'.json')).write_text('{}',encoding='utf-8')
   self.assertEqual(Store(dst).load()[1:],(a,True))
 def test_corruption_and_destination_conflict_do_not_promote(self):
  with tempfile.TemporaryDirectory() as d:
   old=Store(Path(d)/'old');v=old.update({'v':1},lambda _:None);target=Path(d)/'new';target.mkdir();(target/'current.json').write_text('different')
   with self.assertRaises(SnapshotError):migrate_store(old.root,target)
   self.assertEqual((target/'current.json').read_text(),'different')
   (old.root/(v+'.json')).write_text('{}')
   with self.assertRaises(SnapshotError):migrate_store(old.root,Path(d)/'new2')
 def test_private_guard_detects_snapshots(self):
  self.assertTrue(looks_private({'demo':False,'heroes':[]}))
  self.assertTrue(looks_private({'coverage_by_hero':[],'heroes':[]}))
  self.assertFalse(looks_private({'demo':True,'heroes':[]}))
  self.assertTrue(looks_private([{'player_selectable':True,'starting_stats':{}}]))
  self.assertTrue(looks_private([{'type':'ability','hero':1,'properties':{}}]))

 def test_env_override_and_reject_repository(self):
  with tempfile.TemporaryDirectory() as d:
   with patch('scripts.data_engine.storage.os.environ.get',return_value=d):self.assertEqual(private_root(),Path(d).resolve())
  with patch('scripts.data_engine.storage.os.environ.get',return_value=str(Path(__file__).resolve().parents[1])):
   with self.assertRaises(ValueError):private_root()

if __name__=='__main__':unittest.main()
