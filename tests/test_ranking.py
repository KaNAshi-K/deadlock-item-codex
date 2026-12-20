import copy
from pathlib import Path
import unittest
from scripts.data_engine.normalize import normalize_build_stats
from scripts.data_engine.ranking import rank_builds
from scripts.data_engine.validation import SchemaError

START='2026-01-01T00:00:00Z'; END='2026-01-08T00:00:00Z'; NOW='2026-01-09T00:00:00Z'
def row(i, wins, losses, **kw):
    return normalize_build_stats({'hero_id': 1, 'hero_build_id': i, 'wins': wins, 'losses': losses, 'matches': wins+losses}, start=START, end=END, badge_min=kw.get('badge'), source='synthetic', retrieved_at=END)
def run(rows, **kw):
    opts=dict(hero_id=1,start=START,end=END,badge_min=None,source='synthetic',as_of=NOW,min_matches=20,max_age_seconds=172800,qualified=True); opts.update(kw)
    return rank_builds(rows, **opts)
class RankingTests(unittest.TestCase):
    def test_orders_and_math(self):
        out=run([row(1,60,40), row(2,15,5), row(3,130,120)])
        self.assertEqual([x['build_id'] for x in out['popularity']], [3,1,2])
        self.assertEqual([x['build_id'] for x in out['observed_win_rate']], [2,1,3])
        self.assertAlmostEqual(out['adjusted'][0]['adjusted_score'], .531299, places=5)
        self.assertIsNone(out['coverage'])
    def test_sparse_qualification_freshness(self):
        self.assertEqual(run([row(1,1,1)])['exclusions']['insufficient sample'],1)
        self.assertFalse(run([row(1,20,0)],qualified=False)['adjusted'])
        self.assertFalse(run([row(1,20,0)],max_age_seconds=0)['adjusted'])
    def test_duplicates_conflicts_and_missing(self):
        a=row(1,12,8); b=copy.deepcopy(a); b['wins']=13; b['losses']=7
        self.assertEqual(len(run([a,a])['adjusted']),1)
        self.assertFalse(run([a,b])['adjusted'])
        bad=copy.deepcopy(a); del bad['source']
        self.assertEqual(run([bad])['exclusions']['malformed'],1)
    def test_missing_badge_source_and_old_window(self):
        a=row(1,20,0)
        missing=copy.deepcopy(a); del missing['match_average_badge_min']
        self.assertEqual(run([missing])['exclusions']['malformed'],1)
        other=copy.deepcopy(a); other['source']='other'
        self.assertEqual(run([other])['exclusions']['different cohort'],1)
        recent=copy.deepcopy(a); recent['retrieved_at_utc']=NOW
        self.assertEqual(run([recent],max_age_seconds=1)['exclusions']['stale'],1)
    def test_synthetic_output_is_reproducible(self):
        import subprocess, sys
        from pathlib import Path
        path=Path('analytics-preview/demo.json'); before=path.read_bytes()
        subprocess.run([sys.executable,'-m','scripts.generate_analytics_demo'],check=True)
        self.assertEqual(before,path.read_bytes())
    def test_publication_gate_and_roster(self):
        import json
        from scripts.data_engine.publication import require_demo_publication, PublicationBlocked
        require_demo_publication('synthetic')
        for kind in ('real', None, True, 'qualified'):
            with self.assertRaises(PublicationBlocked): require_demo_publication(kind)
        data=json.loads(Path('analytics-preview/demo.json').read_text(encoding='utf-8-sig'))
        self.assertTrue(data['demo'])
        self.assertEqual(len(data['heroes']), len(json.loads(Path('hero-preview/heroes.json').read_text(encoding='utf-8-sig'))['heroes']))
        for hero in data['heroes']:
            for cohort in hero['cohorts'].values():
                for method in ('popularity','observed_win_rate','adjusted'):
                    self.assertLessEqual(len(cohort[method]),10)
                    self.assertTrue(all(x['matches'] >= 20 for x in cohort[method]))
                self.assertIsNone(cohort['coverage'])
    def test_cohort_badge_and_determinism(self):
        a,b=row(1,10,10),row(2,10,10,badge=80)
        self.assertEqual([x['build_id'] for x in run([a,b])['adjusted']],[1])
        self.assertEqual(run([a,b]),run([b,a]))
        with self.assertRaises(SchemaError): run([a], min_matches=0)
        self.assertEqual([x['build_id'] for x in run([a,b],badge_min=80)['adjusted']],[2])
if __name__ == '__main__': unittest.main()
