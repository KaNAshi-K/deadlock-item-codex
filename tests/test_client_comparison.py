import unittest
from scripts.data_engine.compare_client import compare
from scripts.data_engine.validation import SchemaError

class ComparisonTests(unittest.TestCase):
 def test_match_cross_version_and_unknown(self):
  snapshot={'heroes':[{'id':1,'provenance':{'source_version':10},'abilities':[{'name':'Example','cooldown':{'value':3,'unit':'s'}}]}]}
  data={'client_build':11,'observed_at_utc':'2026-01-01T00:00:00Z','observations':[{'hero_id':1,'ability':'Example','cooldown_seconds':3},{'hero_id':1,'ability':'Missing','cooldown_seconds':1}]}
  result=compare(snapshot,data)['results'];self.assertEqual(result[0]['result'],'match');self.assertFalse(result[0]['same_version']);self.assertEqual(result[1]['result'],'uncomparable')
 def test_bad_values_are_rejected(self):
  with self.assertRaises(SchemaError):compare({'heroes':[]},{'client_build':True,'observed_at_utc':'2026-01-01T00:00:00Z','observations':[]})

if __name__=='__main__':unittest.main()
