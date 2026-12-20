import hashlib,json,subprocess,tempfile,unittest
from pathlib import Path
from scripts.check_private_data import looks_private,validate_artifact,check

def entry(data,kind='synthetic'):
 return {'sha256':hashlib.sha256(data).hexdigest(),'kind':kind,'origin':'test fixture only'}
class ArtifactPolicyTests(unittest.TestCase):
 def test_nested_demo_bypass_and_build_rows(self):
  row={'hero_id':1,'hero_build_id':2,'wins':6,'losses':4,'matches':10}
  for obj in ([row],{'demo':True,'data':[row]},{'demo':True,'heroes':[],'build_stats':[{'hero_id':1,'build_id':2,'wins':1,'losses':1,'matches':2}]}):
   self.assertTrue(looks_private(obj))
   raw=json.dumps(obj).encode();self.assertIsNotNone(validate_artifact('new.json',raw,{}))
   self.assertIsNotNone(validate_artifact('new.json',raw,{'new.json':entry(raw)}))
 def test_forged_synthetic_marker_and_registry(self):
  path='analytics-preview/demo.json';raw=json.dumps({'demo':True,'stats':[{'hero_id':1,'build_id':2,'wins':1,'losses':0,'matches':1}]}).encode()
  self.assertIsNotNone(validate_artifact(path,raw,{path:entry(raw)}))
  self.assertIsNotNone(validate_artifact(path,raw,{path:entry(raw,'existing-unqualified')}))
 def test_provenance_digest_json_and_line_endings(self):
  raw=b'{"demo": true}\n';registry={'allowed.json':entry(raw,'existing-unqualified')};pins={'allowed.json':(entry(raw)['sha256'],'existing-unqualified','test fixture only')}
  self.assertIsNone(validate_artifact('allowed.json',raw.replace(b'\n',b'\r\n'),registry,pins))
  self.assertIsNotNone(validate_artifact('allowed.json',b'{"demo": false}\n',registry,pins))
  bad=b'{broken';self.assertIsNotNone(validate_artifact('allowed.json',bad,{'allowed.json':entry(bad,'existing-unqualified')},{'allowed.json':(entry(bad)['sha256'],'existing-unqualified','test fixture only')}))
  self.assertIsNotNone(validate_artifact('allowed.json',raw,{'allowed.json':{**entry(raw,'existing-unqualified'),'origin':''}},pins))
  self.assertIsNotNone(validate_artifact('allowed.json',raw,{'allowed.json':{**entry(raw,'existing-unqualified'),'origin':'forged approval'}},pins))
 def test_index_and_worktree_checked(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);subprocess.run(['git','init','-q',d],check=True)
   raw=b'{"demo":true}\n';(root/'allowed.json').write_bytes(raw);subprocess.run(['git','add','allowed.json'],cwd=d,check=True)
   registry={'allowed.json':entry(raw,'existing-unqualified')};pins={'allowed.json':(entry(raw)['sha256'],'existing-unqualified','test fixture only')};self.assertEqual(check(root,registry,pins),0)
   (root/'allowed.json').write_bytes(b'{"demo":false}\n');self.assertEqual(check(root,registry,pins),1)
   subprocess.run(['git','add','allowed.json'],cwd=d,check=True);self.assertEqual(check(root,registry,pins),1)
   (root/'unlisted.csv').write_text('private,unknown\n');subprocess.run(['git','add','unlisted.csv'],cwd=d,check=True);self.assertEqual(check(root,registry,pins),1)
   (root/'concealed.md').write_text(json.dumps({'demo':True,'data':[{'hero_id':1,'hero_build_id':2,'wins':6,'losses':4,'matches':10}]}));subprocess.run(['git','add','concealed.md'],cwd=d,check=True);self.assertEqual(check(root,registry,pins),1)
if __name__=='__main__':unittest.main()
