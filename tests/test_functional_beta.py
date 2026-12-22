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
 def test_traversal_and_extra_files_are_rejected(self):
  import json,hashlib
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'candidate';build(root,['about']);manifest=root/'manifest.json';data=json.loads(manifest.read_text());data['files']['../outside']='0'*64
   raw=json.dumps(data).encode();manifest.write_bytes(raw)
   with self.assertRaises(ValueError):verify_sealed(root,hashlib.sha256(raw).hexdigest())
   other=Path(d)/'other';build(other,['about']);(other/'extra.txt').write_text('unexpected')
   with self.assertRaises(ValueError):verify(other,['about'])
 def test_sharing_disabled_has_no_controls(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'candidate';build(root,['build-lab']);page=(root/'build-lab/index.html').read_text();self.assertNotIn('id="sharing"',page);self.assertNotIn('portable.js',page)
 def test_changed_source_fails_closed(self):
  from unittest.mock import patch
  from scripts import build_functional_beta as module
  source=module._reviewed_source
  def changed(path):
   data=source(path)
   return data.replace(b'deadlock-codex-builds-v',b'changed-key-v') if path=='build-lab/store.js' else data
  with tempfile.TemporaryDirectory() as d,patch.object(module,'_reviewed_source',side_effect=changed):
   output=Path(d)/'candidate'
   with self.assertRaises(ValueError):build(output,['build-lab'])
   self.assertFalse(output.exists())
 def test_independent_and_unqualified(self):
  with tempfile.TemporaryDirectory() as d:
   for name in ['combat','learn','build-lab']:
    out=Path(d)/name;build(out,[name]);verify(out,[name]);self.assertFalse((out/'counter-advisor').exists());self.assertFalse((out/'build-lab/portable.js').exists())
   with self.assertRaises(ValueError):build(Path(d)/'sharing-only',['sharing'])
   out=Path(d)/'invalid'
   with self.assertRaises(ValueError):build(out,['items'])
   self.assertFalse(out.exists())
if __name__=='__main__':unittest.main()
