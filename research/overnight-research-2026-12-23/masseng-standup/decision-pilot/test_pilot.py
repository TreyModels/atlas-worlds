"""Check scoring support and the frozen aggregate result without re-running simulations."""
import importlib.util,json,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pilot',P/'run.py')
pilot=importlib.util.module_from_spec(spec);spec.loader.exec_module(pilot)
class PilotTests(unittest.TestCase):
 def test_equal_indicator_weight_not_equal_row_weight(self):
  keys=[('NERT.1.CP',2000),('NERT.2.CP',2000),('NERT.2.CP',2005)]
  obs={k:0 for k in keys};pred={keys[0]:10,keys[1]:0,keys[2]:0}
  self.assertAlmostEqual(pilot.score(pred,obs,keys),50**.5)
 def test_later_values_do_not_change_training_score(self):
  keys=[('NERT.1.CP',2010),('NERT.2.CP',2010)]
  obs={keys[0]:10,keys[1]:20,('NERT.1.CP',2020):90}
  pred={keys[0]:15,keys[1]:24,('NERT.1.CP',2020):4}
  before=pilot.score(pred,obs,keys);obs['NERT.1.CP',2020]=1
  self.assertEqual(before,pilot.score(pred,obs,keys))
 def test_saved_results_have_full_bank_and_no_failures(self):
  x=json.loads((P/'results.json').read_text())
  self.assertEqual(x['status'],'complete_exploratory');self.assertEqual(len(x['runs']),27)
  self.assertEqual(len({(r['config'],r['seed']) for r in x['runs']}),27)
  self.assertEqual(x['warnings'],{});self.assertEqual(x['failures'],[])
if __name__=='__main__':unittest.main()
