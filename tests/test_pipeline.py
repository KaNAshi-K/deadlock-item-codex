import copy,io,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError
from scripts.data_engine.common import REPOSITORY
from scripts.data_engine.http import Client,RetrievalError
from scripts.data_engine.locking import LockBusy,PipelineLock
from scripts.data_engine.pipeline import acquire_bundle,read_input,restore,run,safe_root,PacedClient
from scripts.data_engine.pipeline_backup import retention_plan
from scripts.data_engine.snapshot import Store,SnapshotError
from urllib.error import HTTPError
from email.message import Message
def http_error(code,header):
 headers=Message();headers['Retry-After']=str(header);return HTTPError('https://api.deadlock-api.com/v1/test',code,'error',headers,None)
from tests.test_roster_acquisition import FakeClient

FIXTURE=REPOSITORY/'tests/fixtures/synthetic_engine.json'
ASOF='2026-01-04T00:00:00Z';AGE=2592000

def bundle():return json.loads(FIXTURE.read_text(encoding='utf-8-sig'))
class PipelineTests(unittest.TestCase):
 def test_cli_synthetic_and_private_backup_recovery(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';cmd=[sys.executable,'-m','scripts.data_engine.pipeline','refresh','--bundle',str(FIXTURE),'--root',str(root),'--as-of',ASOF,'--max-age-seconds',str(AGE)]
   report=json.loads(subprocess.run(cmd,capture_output=True,text=True,check=True).stdout)
   self.assertEqual(report['status'],'ok');self.assertEqual(report['heroes'],3);self.assertEqual(report['statistics_rows'],1);self.assertEqual(report['rankings']['rows_suppressed'],1);self.assertTrue(report['backup_verified']);self.assertEqual(report['upstream_freshness'],'unknown')
   output=Path(d)/'restored';restored=restore(root,report['snapshot_sha256'],output);self.assertEqual(restored['current'],report['snapshot_sha256']);self.assertEqual(Store(output).load()[1],report['snapshot_sha256'])
   with self.assertRaises(ValueError):restore(root,report['snapshot_sha256'],output)
 def test_cli_separate_private_sources_and_live_gate(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';data=bundle();data['provenance']['source_version']=1
   stats=Path(d)/'stats.json';stats.write_text(json.dumps({'window':data['window'],'build_stats':data.pop('build_stats'),'provenance':data['provenance']}),encoding='utf-8')
   source=Path(d)/'bundle.json';source.write_text(json.dumps(data),encoding='utf-8')
   items=Path(d)/'items.json';items.write_text(json.dumps({'provenance':{'source':'synthetic items','retrieved_at_utc':'2026-01-03T00:00:00Z','source_version':1},'records':[{'id':'synthetic-item','value':1}]}),encoding='utf-8')
   patchfile=Path(d)/'patch.json';patchfile.write_text(json.dumps({'id':'synthetic-patch','source':'synthetic feed','retrieved_at_utc':'2026-01-03T00:00:00Z'}),encoding='utf-8')
   cmd=[sys.executable,'-m','scripts.data_engine.pipeline','refresh','--bundle',str(source),'--stats',str(stats),'--items',str(items),'--patch-metadata',str(patchfile),'--root',str(root),'--as-of',ASOF,'--max-age-seconds',str(AGE)]
   result=json.loads(subprocess.run(cmd,capture_output=True,text=True,check=True).stdout);self.assertEqual(result['status'],'ok');self.assertEqual(result['item_count'],1);self.assertEqual(result['statistics_rows'],1);self.assertEqual(result['reported_patch_status'],'provided');self.assertEqual(result['patch_attribution'],'unknown')
   rejected=Path(d)/'rejected';p=subprocess.run([sys.executable,'-m','scripts.data_engine.pipeline','refresh','--live-roster','--root',str(rejected)],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertFalse(rejected.exists())
 def test_idempotent_refresh_and_sanitized_errors(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE);second=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   self.assertEqual(first['snapshot_sha256'],second['snapshot_sha256']);self.assertEqual(len(list((root/'backups').iterdir())),1)
   def failed():raise RuntimeError('private-sensitive-value')
   report=run(root,failed,as_of=ASOF,max_age_seconds=AGE);self.assertEqual(report['status'],'failed');self.assertNotIn('private-sensitive-value',json.dumps(report));self.assertNotIn('private-sensitive-value',(root/'last-report.json').read_text())
 def test_malformed_stale_and_network_failure_preserve_lkg(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE);self.assertEqual(first['status'],'ok');ident=first['snapshot_sha256']
   bad=bundle();bad['heroes'][0]['abilities'][0]['properties']=[]
   oldwindow=bundle();oldwindow['window']['end_utc']='2025-12-02T00:00:00Z'
   nobadge=bundle();del nobadge['window']['match_average_badge_min']
   for supplier,opts in [(lambda:bad,{}),(bundle,{'max_age_seconds':1}),(lambda:oldwindow,{}),(lambda:nobadge,{}),(lambda:(_ for _ in ()).throw(URLError('network unavailable')),{} )]:
    report=run(root,supplier,as_of=ASOF,**({'max_age_seconds':AGE}|opts));self.assertEqual(report['status'],'failed');self.assertTrue(report['last_known_good']);self.assertEqual(Store(root/'snapshots').load()[1],ident)
 def test_optional_item_adapter_and_version_guard(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=bundle();first['provenance']['source_version']=1
   first['items']={'provenance':{'source':'synthetic items','retrieved_at_utc':'2026-01-03T00:00:00Z','source_version':1},'records':[{'id':'synthetic-item','value':1}]}
   self.assertEqual(run(root,lambda:first,as_of=ASOF,max_age_seconds=AGE)['item_count'],1)
   second=copy.deepcopy(first);second['items']['records'][0]['value']=2;r=run(root,lambda:second,as_of=ASOF,max_age_seconds=AGE)
   self.assertEqual(r['changes']['items']['changed'],1)
   different=copy.deepcopy(second);different['items']['provenance']['source']='different synthetic source';cross=run(root,lambda:different,as_of=ASOF,max_age_seconds=AGE)
   self.assertIsNone(cross['changes']['items'])
   bad=copy.deepcopy(second);bad['items']['provenance']['source_version']=2
   self.assertEqual(run(root,lambda:bad,as_of=ASOF,max_age_seconds=AGE)['status'],'failed')
 def test_reported_patch_change_never_implies_match_attribution(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=bundle();first['reported_patch']={'id':'synthetic-a','source':'synthetic feed','retrieved_at_utc':'2026-01-03T00:00:00Z'}
   one=run(root,lambda:first,as_of=ASOF,max_age_seconds=AGE);self.assertEqual(one['status'],'ok')
   second=copy.deepcopy(first);second['reported_patch']['id']='synthetic-b';two=run(root,lambda:second,as_of=ASOF,max_age_seconds=AGE)
   self.assertEqual(two['status'],'ok');self.assertEqual(two['changes']['reported_patch'],'reported id changed');self.assertEqual(two['patch_attribution'],'unknown')
   self.assertIsNone(Store(root/'snapshots').load()[0]['build_stats'][0]['patch'])
   stale=copy.deepcopy(second);stale['reported_patch']['retrieved_at_utc']='2020-01-01T00:00:00Z'
   self.assertEqual(run(root,lambda:stale,as_of=ASOF,max_age_seconds=AGE)['status'],'failed')
 def test_private_mock_acquisition_and_provenance(self):
  with tempfile.TemporaryDirectory() as d:
   report=run(Path(d)/'data',lambda:acquire_bundle(FakeClient(),sleep=lambda _:None),max_age_seconds=3600)
   self.assertEqual(report['status'],'ok');self.assertEqual(report['heroes'],2);self.assertEqual(report['statistics_status'],'unavailable');self.assertEqual(report['source_version'],2);self.assertEqual(report['upstream_freshness'],'unknown')
   snap=Store(Path(d)/'data'/'snapshots').load()[0];self.assertIsNone(snap['reported_patch']);self.assertIsNone(snap['items']);self.assertEqual(snap['build_stats'],[]);self.assertEqual(len(snap['pipeline_provenance']['hero_sources']),2);self.assertIn('portrait',snap['heroes'][0])
 def test_single_writer_other_process_and_stale_lock(self):
  with tempfile.TemporaryDirectory() as d:
   root=safe_root(Path(d)/'data')
   (root/'last-report.json').write_text('unchanged')
   with PipelineLock(root):
    with self.assertRaises(LockBusy):run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
    self.assertEqual((root/'last-report.json').read_text(),'unchanged')
    code='from pathlib import Path\nfrom scripts.data_engine.locking import PipelineLock\nwith PipelineLock(Path('+repr(str(root))+')): pass'
    result=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True);self.assertNotEqual(result.returncode,0);self.assertIn('LockBusy',result.stderr)
   (root/'pipeline.lock').write_text('{}');
   with self.assertRaises(LockBusy):run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   self.assertTrue((root/'pipeline.lock').exists())
 def test_backup_failure_is_partial_and_retains_previous_backup(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   newer=bundle();newer['provenance']['source_version']=2
   with patch('scripts.data_engine.pipeline.backup_store',side_effect=OSError('failure')):r=run(root,lambda:newer,as_of=ASOF,max_age_seconds=AGE)
   self.assertEqual(r['status'],'partial');self.assertTrue(r['snapshot_promoted']);self.assertTrue((root/'backups'/first['snapshot_sha256']).exists());self.assertNotEqual(Store(root/'snapshots').load()[1],first['snapshot_sha256'])
 def test_corrupt_current_pointer_recovers_previous(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   newer=bundle();newer['provenance']['source_version']=2;second=run(root,lambda:newer,as_of=ASOF,max_age_seconds=AGE)
   (root/'snapshots'/'current.json').write_text('{broken')
   third=bundle();third['provenance']['source_version']=3;report=run(root,lambda:third,as_of=ASOF,max_age_seconds=AGE)
   self.assertEqual(report['status'],'ok');self.assertTrue(report['recovered_previous']);self.assertEqual(report['changes']['source_version'],'unknown');self.assertTrue(report['backup_verified'])
 def test_fallback_to_already_backed_up_snapshot(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   newer=bundle();newer['provenance']['source_version']=2;run(root,lambda:newer,as_of=ASOF,max_age_seconds=AGE)
   (root/'snapshots'/'current.json').write_text('{broken')
   recovered=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   self.assertEqual(recovered['status'],'ok');self.assertTrue(recovered['recovered_previous']);self.assertEqual(recovered['snapshot_sha256'],first['snapshot_sha256']);self.assertTrue(recovered['backup_verified'])
 def test_backup_retention_wont_delete_unexpected_content(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   (root/'backups'/first['snapshot_sha256']/'unrelated.txt').write_text('preserve')
   second=bundle();second['provenance']['source_version']=2;run(root,lambda:second,as_of=ASOF,max_age_seconds=AGE)
   third=bundle();third['provenance']['source_version']=3;r=run(root,lambda:third,as_of=ASOF,max_age_seconds=AGE,retain_backups=2)
   self.assertEqual(r['status'],'partial');self.assertTrue((root/'backups'/first['snapshot_sha256']/'unrelated.txt').exists());self.assertTrue((root/'backups'/r['last_snapshot_sha256']).exists())
 def test_retention_rejects_bad_unlinked_blob(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   foreign=root/'backups'/first['snapshot_sha256']/('a'*64+'.json');foreign.write_text('{"not":"the named hash"}')
   second=bundle();second['provenance']['source_version']=2;run(root,lambda:second,as_of=ASOF,max_age_seconds=AGE)
   third=bundle();third['provenance']['source_version']=3;r=run(root,lambda:third,as_of=ASOF,max_age_seconds=AGE,retain_backups=2)
   self.assertEqual(r['status'],'partial');self.assertTrue(foreign.exists())
 def test_explicit_retention_never_prunes_current(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';reports=[]
   for i in range(3):
    b=bundle();b['provenance']['source_version']=i+1
    reports.append(run(root,lambda b=b:b,as_of=ASOF,max_age_seconds=AGE,retain_backups=2 if i==2 else None))
   self.assertTrue(all(x['status']=='ok' for x in reports));self.assertEqual(reports[-1]['backups_pruned'],1)
   backups=root/'backups';self.assertEqual(len(list(backups.iterdir())),2);self.assertTrue((backups/reports[-1]['snapshot_sha256']).is_dir());self.assertEqual(retention_plan(backups,reports[-1]['snapshot_sha256'],2)['candidates'],[])
 def test_corrupt_backup_chain_is_not_restored(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'data';first=run(root,bundle,as_of=ASOF,max_age_seconds=AGE)
   newer=bundle();newer['provenance']['source_version']=2;second=run(root,lambda:newer,as_of=ASOF,max_age_seconds=AGE)
   backup=root/'backups'/second['snapshot_sha256'];(backup/(first['snapshot_sha256']+'.json')).unlink()
   target=Path(d)/'restore'
   with self.assertRaises(SnapshotError):restore(root,second['snapshot_sha256'],target)
   self.assertFalse(target.exists());self.assertEqual(Store(root/'snapshots').load()[1],second['snapshot_sha256'])
 def test_pacing_budget_and_504_retry(self):
  class Stub:
   def get(self,*a,**k):return 1
  with self.assertRaises(ValueError):PacedClient(Stub(),interval=float('nan'))
  with self.assertRaises(ValueError):PacedClient(Stub(),limit=True)
  sleeps=[];paced=PacedClient(Stub(),interval=1,limit=2,clock=lambda:0,sleep=sleeps.append);paced.get('/v1/x');paced.get('/v1/x');self.assertEqual(sleeps,[1]);self.assertRaises(RuntimeError,paced.get,'/v1/x')
  calls=[http_error(504,2),io.BytesIO(b'{"ok":true}')];wait=[]
  def opener(*a,**k):
   x=calls.pop(0)
   if isinstance(x,Exception):raise x
   return x
  self.assertEqual(Client(opener=opener,sleep=wait.append).get('/v1/x'),{'ok':True});self.assertEqual(wait,[2])
  calls=[http_error(429,0),io.BytesIO(b'{"ok":true}')];wait=[]
  self.assertEqual(Client(opener=opener,sleep=wait.append).get('/v1/x'),{'ok':True});self.assertEqual(wait,[1])
  calls=[ConnectionResetError('reset'),io.BytesIO(b'{"ok":true}')];wait=[]
  self.assertEqual(Client(opener=opener,sleep=wait.append).get('/v1/x'),{'ok':True});self.assertEqual(wait,[1])
  with self.assertRaises(RetrievalError):Client(opener=lambda *a,**k:(_ for _ in ()).throw(URLError('offline')),sleep=lambda _:None,attempts=2).get('/v1/x')
 def test_only_pinned_synthetic_repo_input(self):
  self.assertEqual(len(read_input(FIXTURE)['heroes']),3)
  with self.assertRaises(ValueError):read_input(REPOSITORY/'docs/items.json')
  with self.assertRaises(ValueError):safe_root(REPOSITORY)
if __name__=='__main__':unittest.main()
