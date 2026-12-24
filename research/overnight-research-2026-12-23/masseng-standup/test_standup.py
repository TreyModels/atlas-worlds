"""Verification of measurement arithmetic and reproducible aggregate runs."""
import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engine'))
from eduengine.measure import oos_admin

class StandupTests(unittest.TestCase):
    def test_any_level_age_group_denominator(self):
        e=SimpleNamespace(p={'start_year':2000,'entry_age':6,'N':100},
                          census={(4,6):80,(3,7):70,(2,8):60})
        self.assertAlmostEqual(1-oos_admin(e,6,8,2004),.7)
    def test_repeatable_complete_aggregate_output(self):
        run=Path(__file__).with_name('run.py')
        with tempfile.TemporaryDirectory() as d:
            outs=[]
            for i in range(2):
                path=Path(d)/f'{i}.json'
                subprocess.run([sys.executable,str(run),'--out',str(path),'--seeds','1',
                                '--cohort-size','200','--years','60'],check=True,
                               stdout=subprocess.DEVNULL,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
                outs.append(json.loads(path.read_text()))
            self.assertEqual(outs[0]['runs'],outs[1]['runs'])
            self.assertEqual(len(outs[0]['runs']),3)
            self.assertEqual(outs[0]['warnings'],{})
            for row in outs[0]['runs']:
                for item in row['series']:
                    for name,value in item.items():
                        if name.endswith('_any_level'):self.assertTrue(0<=value<=1)

if __name__=='__main__':unittest.main()
