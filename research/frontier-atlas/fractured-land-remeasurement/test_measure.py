import unittest
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from measure import durable_identity, footprint_outcome, leader_series, equivalent_partitions, load_panel, load_observed_panel, regional_measure, export


class Measurements(unittest.TestCase):
    def test_changing_leaders_cannot_make_same_id_anchor(self):
        times=np.arange(0,101,5)
        owners=np.array([[1 if t<40 else 2 if t<80 else 3]*10 for t in times])
        largest,_=leader_series(owners,100000)
        self.assertTrue(regional_measure(times,largest,1e6,50,.8)['formed'])
        self.assertIsNone(durable_identity(times,owners,100000))

    def test_recovery_elsewhere_is_not_frozen_footprint_recovery(self):
        times=np.arange(0,121,5)
        owners=[]
        for t in times:
            if t<=50: row=[1]*10+list(range(20,30))
            else: row=[2]*5+[3]*5+[4]*10
            owners.append(row)
        result=footprint_outcome(times,np.array(owners),100000)
        self.assertEqual(result['anchor_confirmed'],50)
        self.assertEqual(result['first_fragmentation_loss'],55)
        self.assertFalse(result['recovery_observed'])
        self.assertEqual(result['time_at_risk'],65)
        self.assertTrue(result['loss_right_censored'])

    def test_other_id_recovery_and_confirmation_wait(self):
        times=np.arange(0,131,5)
        owners=np.array([[1]*10 if t<=50 else [2]*5+[3]*5 if t<70 else [4]*10 for t in times])
        result=footprint_outcome(times,owners,100000)
        self.assertEqual(result['first_fragmentation_loss'],55)
        self.assertEqual(result['recovery_onset'],70)
        self.assertEqual(result['recovery_confirmed'],120)
        self.assertEqual(result['return_wait'],65)
        self.assertEqual(result['recovery_identity'],'other_id')

    def test_direct_replacement_is_displacement_not_fragmentation(self):
        times=np.arange(0,121,5)
        owners=np.array([[1 if t<=50 else 2]*10 for t in times])
        result=footprint_outcome(times,owners,100000)
        self.assertEqual(result['first_displacement'],55)
        self.assertTrue(result['displacement_without_fragmentation'])
        self.assertIsNone(result['first_fragmentation_loss'])
        self.assertFalse(result['recovery_observed'])

    def test_exact_boundary_and_unconfirmed_return(self):
        times=np.arange(0,101,5)
        owners=np.array([[1]*10 if t<=50 else [1]*8+[2]*2 if t==55 else [1]*5+[2]*5 if t==60 else [1]*10 for t in times])
        result=footprint_outcome(times,owners,100000)
        self.assertEqual(result['first_fragmentation_loss'],60)
        self.assertFalse(result['recovery_observed'])

    def test_partition_labels_and_incomplete_binary(self):
        self.assertTrue(equivalent_partitions(np.array([[1,1,2]]),np.array([[7,7,8]])))
        self.assertFalse(equivalent_partitions(np.array([[1,1,2]]),np.array([[7,8,8]])))
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'panel.bin';np.array([1,2],dtype='<i4').tofile(path)
            with self.assertRaises(ValueError):load_panel(path,2,1)

    def test_tie_chooses_greatest_current_area(self):
        times=np.arange(0,56,5)
        owners=np.array([[1]*10+[2]*11 for t in times])
        self.assertEqual(durable_identity(times,owners,100000)['polity_id'],2)

    def test_compressed_panels_require_exact_dtype_shape_and_positive_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);archive=folder/'owners.npz'
            good=np.array([[1,2],[3,3]],dtype='<i4')
            np.savez_compressed(archive,China_strict=good)
            panel,source=load_observed_panel(folder,'China','strict',2,1)
            np.testing.assert_array_equal(panel,good);self.assertEqual(source,archive)
            for bad in [good.astype('int64'),good.astype('float64'),good[:1],np.array([[1,0],[3,3]],dtype='<i4')]:
                np.savez_compressed(archive,China_strict=bad)
                with self.assertRaises(ValueError):load_observed_panel(folder,'China','strict',2,1)
            np.savez_compressed(archive,wrong=good)
            with self.assertRaises(ValueError):load_observed_panel(folder,'China','strict',2,1)

    def test_pipeline_keeps_masks_modes_and_empty_denominators(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);run=root/'seed1';run.mkdir()
            attributes=root/'attributes.csv'
            pd.DataFrame({'China':[1,1,1,0],'Europe':[0,0,1,1]}).to_csv(attributes,index=False)
            china=np.array([[1,2,3],[1,1,3],[1,1,1]],dtype='<i4')
            europe=np.array([[3,4],[3,4],[3,3]],dtype='<i4')
            records={'period':[1,2],'elapsed_year':[5,10]}
            for region,panel in [('China',china),('Europe',europe)]:
                largest,hhi=leader_series(panel,100000)
                records[f'HHI_{region}']=hhi[1:]
                records[f'largest_{region}_cells']=largest[1:]/100000
                panel.tofile(run/f'{region}-strict.bin')
                (panel+100).astype('<i4').tofile(run/f'{region}-largest.bin')
            pd.DataFrame(records).to_csv(run/'regional.csv',index=False)
            pd.DataFrame([dict(seed=1,setting='toy',periods=2)]).to_csv(run/'run.csv',index=False)
            export([run],attributes,100000,root/'out')
            summary=pd.read_csv(root/'out/footprint-summary.csv')
            self.assertEqual(len(summary),4)
            self.assertTrue((summary.histories==1).all())
            self.assertTrue((summary.anchors==0).all())
            self.assertTrue((summary.eligible_fragmentation_losses==0).all())
            self.assertTrue(summary.median_completed_wait.isna().all())
            self.assertEqual(len(pd.read_csv(root/'out/recurrence-losses.csv')),0)
            series=pd.read_csv(root/'out/regional-series.csv')
            self.assertEqual(set(series.mask_cells),{2,3})
            self.assertFalse(series.complete_500_periods.any())
            before=pd.read_csv(root/'out/footprint-runs.csv')
            np.savez_compressed(run/'owners.npz',China_strict=china,China_largest=(china+100).astype('<i4'),
                                Europe_strict=europe,Europe_largest=(europe+100).astype('<i4'))
            for binary in run.glob('*.bin'):binary.unlink() # only artificial fixture files
            export([run],attributes,100000,root/'compressed')
            pd.testing.assert_frame_equal(before,pd.read_csv(root/'compressed/footprint-runs.csv'))
            import json
            hashes=json.loads((root/'compressed/measurement-provenance.json').read_text())['observed_input_sha256']
            self.assertIn(str(run/'owners.npz'),hashes)
            self.assertFalse(any(name.endswith('.bin') for name in hashes))


if __name__=='__main__':unittest.main()
