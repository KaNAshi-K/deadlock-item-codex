import tempfile,unittest
from pathlib import Path
from scripts.build_functional_beta import build,verify,verify_sealed
class FunctionalBetaTests(unittest.TestCase):
 def test_reproducibility_and_exclusion(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a',Path(d)/'b'; flags=['build-lab','combat','learn','about','sharing'];self.assertEqual(build(a,flags),build(b,flags));verify(a,flags)
   self.assertNotIn('6913',(a/'build-lab/portable.js').read_text());self.assertNotIn('deadlock-codex-builds-v',(a/'build-lab/store.js').read_text());self.assertFalse((a/'docs/app.js').exists());self.assertFalse((a/'counter-advisor').exists())
   import hashlib
   seal=hashlib.sha256((a/'manifest.json').read_bytes()).hexdigest();verify_sealed(a,seal)
   (a/'docs/items.json').write_text('tampered')
   with self.assertRaises(ValueError):verify_sealed(a,seal)
   with self.assertRaises(ValueError):verify(a,flags)
 def test_independent_and_unqualified(self):
  with tempfile.TemporaryDirectory() as d:
   for name in ['combat','learn','build-lab']:
    out=Path(d)/name;build(out,[name]);verify(out,[name]);self.assertFalse((out/'counter-advisor').exists());self.assertFalse((out/'build-lab/portable.js').exists())
   with self.assertRaises(ValueError):build(Path(d)/'sharing-only',['sharing'])
   out=Path(d)/'invalid'
   with self.assertRaises(ValueError):build(out,['items'])
   self.assertFalse(out.exists())
if __name__=='__main__':unittest.main()
