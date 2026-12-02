import json,unittest
from run import ROOT,runs,render
class TestDrawdown(unittest.TestCase):
 def test_runs_are_distinct(self):
  rows=[{'month':str(i),'alert':i in (0,1,3)} for i in range(4)]
  self.assertEqual(runs(rows,'alert'),[{'start_month':'0','end_month':'1','months':2},{'start_month':'3','end_month':'3','months':1}])
 def test_published_release(self):
  d=json.loads((ROOT/'report.json').read_text(encoding='utf-8'))
  self.assertEqual((d['monthly_observations'],len(d['quarterly'])),(420,140))
  self.assertEqual(d['joint_drawdown_alert_months'],sum(r['months'] for r in d['joint_drawdown_episodes']))
  self.assertEqual(d['coupling_alert_months'],sum(r['months'] for r in d['value_coupling_episodes']))
  self.assertAlmostEqual(d['quarterly'][-1]['rolling_hml_us_ex_us'],.596598)
  self.assertIsNone(d['quarterly'][0]['rolling_hml_us_ex_us'])
  self.assertTrue(all(r['us_drawdown_pct']<=0 for r in d['quarterly']))
  self.assertEqual((ROOT/'index.html').read_text(encoding='utf-8'),render(d))
