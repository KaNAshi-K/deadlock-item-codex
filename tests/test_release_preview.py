import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from scripts.build_release_preview import build,verify,verify_sealed,ROOT,MAX_FILE,MAX_TOTAL

class ReleasePreviewTests(unittest.TestCase):
 def test_reproducibility_and_self_contained_data(self):
  with tempfile.TemporaryDirectory() as d,patch('scripts.build_release_preview.check',return_value=0):
   a,b=Path(d)/'a',Path(d)/'b';ma=build(a);mb=build(b);self.assertEqual(ma,mb);result=verify(a)
   self.assertLessEqual(result['bytes'],MAX_TOTAL);self.assertLessEqual(result['max_file_bytes'],MAX_FILE)
   items=json.loads((a/'docs/items.json').read_text(encoding='utf-8'));self.assertEqual(len(items),156);self.assertTrue(all(x['image']=='../assets/item-placeholder.svg' for x in items))
   self.assertNotIn('fonts.googleapis.com',(a/'docs/style.css').read_text(encoding='utf-8'))
   self.assertLess((a/'analytics-preview/demo.json').stat().st_size,(ROOT/'analytics-preview/demo.json').stat().st_size)
   self.assertEqual(ma['publication'],'not-authorized')
 def test_tampering_and_rollback(self):
  with tempfile.TemporaryDirectory() as d,patch('scripts.build_release_preview.check',return_value=0):
   root=Path(d)/'preview';build(root);original=(root/'docs/app.js').read_bytes()
   with self.assertRaises(ValueError):build(root)
   self.assertEqual((root/'docs/app.js').read_bytes(),original)
   manifest_path=root/'manifest.json';manifest=json.loads(manifest_path.read_text());manifest['item_catalog']='cleared';manifest_path.write_text(json.dumps(manifest))
   with self.assertRaises(ValueError):verify(root)
   manifest['item_catalog']='existing-unqualified-build-6913';manifest_path.write_text(json.dumps(manifest))
   (root/'docs/app.js').write_bytes(b'tampered')
   manifest=json.loads((root/'manifest.json').read_text());import hashlib
   manifest['files']['docs/app.js']={'bytes':8,'sha256':hashlib.sha256(b'tampered').hexdigest()};(root/'manifest.json').write_text(json.dumps(manifest))
   with self.assertRaises(ValueError):verify(root)
 def test_sealed_rollback_and_tampering(self):
  import hashlib
  from scripts import build_release_preview as module
  with tempfile.TemporaryDirectory() as d,patch('scripts.build_release_preview.check',return_value=0):
   old,new=Path(d)/'old',Path(d)/'new';build(old)
   seal=hashlib.sha256((old/'manifest.json').read_bytes()).hexdigest()
   original=module._reviewed_source
   with patch('scripts.build_release_preview._reviewed_source',side_effect=lambda name:original(name)+(b'\n/* local alternate */\n' if name=='integrated-preview/shell.css' else b'')):
    build(new);verify(new)
    with self.assertRaises(ValueError):verify(old)
    verify_sealed(old,seal)
    (new/'docs/app.js').write_bytes(b'broken')
    with self.assertRaises(ValueError):verify(new)
    verify_sealed(old,seal)
   (old/'manifest.json').write_bytes((old/'manifest.json').read_bytes()+b' ')
   with self.assertRaises(ValueError):verify_sealed(old,seal)
 def test_sealed_rejects_traversal(self):
  import hashlib
  with tempfile.TemporaryDirectory() as d,patch('scripts.build_release_preview.check',return_value=0):
   root=Path(d)/'old';build(root);path=root/'manifest.json';manifest=json.loads(path.read_text());manifest['files']['../outside']={'bytes':0,'sha256':'0'*64};data=json.dumps(manifest).encode();path.write_bytes(data)
   with self.assertRaises(ValueError):verify_sealed(root,hashlib.sha256(data).hexdigest())
 def test_unstaged_runtime_source_rejected(self):
  from scripts import build_release_preview as module
  original=module._source
  with tempfile.TemporaryDirectory() as d,patch('scripts.build_release_preview.check',return_value=0),patch('scripts.build_release_preview._source',side_effect=lambda name: original(name)+(b'changed' if name=='docs/app.js' else b'')):
   output=Path(d)/'candidate'
   with self.assertRaises(ValueError):build(output)
   self.assertFalse(output.exists())
 def test_rejects_inside_repo_and_failed_provenance(self):
  with self.assertRaises(ValueError):build(ROOT/'not-created')
  with tempfile.TemporaryDirectory() as d,patch('scripts.build_release_preview.check',return_value=1):
   output=Path(d)/'candidate'
   with self.assertRaises(ValueError):build(output)
   self.assertFalse(output.exists())
if __name__=='__main__':unittest.main()
