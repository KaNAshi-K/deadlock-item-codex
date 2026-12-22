import tempfile,unittest
from pathlib import Path
from scripts.build_beta_info import build, FEATURES, BLOCKED

class BetaInfoTests(unittest.TestCase):
 def test_each_switch_and_no_implicit_data(self):
  with tempfile.TemporaryDirectory() as d:
   for name in FEATURES:
    out=Path(d)/name; files=build(out,[name]); self.assertEqual(len(files),2)
    self.assertEqual({p.name for p in out.iterdir()},set(files)); self.assertNotIn('items.json',str(files))
   empty=Path(d)/'empty';self.assertEqual(build(empty,[]),['index.html'])
 def test_blocked_and_unknown_fail_before_writing(self):
  with tempfile.TemporaryDirectory() as d:
   for n in list(BLOCKED)+['unexpected']:
    out=Path(d)/n
    with self.assertRaises(ValueError):build(out,[n])
    self.assertFalse(out.exists())
 def test_existing_destination_preserved(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):build(d,['about'])
if __name__=='__main__':unittest.main()
