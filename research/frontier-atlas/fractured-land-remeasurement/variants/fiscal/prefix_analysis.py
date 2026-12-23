"""Descriptive comparison of the common logged prefix; never a full run."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
sys.path.insert(0,str(ROOT))
from measure import leader_series, regional_measure, footprint_outcome, equivalent_partitions


def main():
    attrs=pd.read_csv(ROOT/'inputs/attributes.csv',usecols=['China','Europe'])
    area=json.loads((ROOT/'inputs/cell-area.json').read_text())['cell_area_km2']
    records={};hashes={}
    for arm in ('baseline','fiscal'):
        for region in ('China','Europe'):
            count=int((attrs[region]==1).sum())
            for mode in ('strict','largest'):
                path=HERE/'pair-1001'/arm/f'{region}-{mode}.bin'
                data=np.fromfile(path,dtype='<i4')
                assert len(data)%count==0 and (data>0).all()
                records[arm,region,mode]=data.reshape(-1,count)
                hashes[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
    frames=min(len(v) for v in records.values())
    assert frames==242, 'Revisit declared shared-prefix horizon if inputs change'
    times=np.arange(frames)*5
    rows=[];footprints=[];series=[]
    for arm in ('baseline','fiscal'):
        for region in ('China','Europe'):
            a=records[arm,region,'strict'][:frames]
            b=records[arm,region,'largest'][:frames]
            assert equivalent_partitions(a,b)
            largest,hhi=leader_series(a,area)
            recurrence=regional_measure(times,largest,1e6,50,.8)
            rows.append(dict(arm=arm,region=region,horizon_years=int(times[-1]),
                endpoint_largest_km2=float(largest[-1]),endpoint_hhi=float(hhi[-1]),
                maximum_largest_km2=float(largest.max()),
                **{k:v for k,v in recurrence.items() if k!='losses'}))
            series.extend(dict(arm=arm,region=region,elapsed_year=int(t),largest_km2=float(z),hhi=float(h))
                          for t,z,h in zip(times,largest,hhi))
            for mode,panel in [('strict',a),('largest',b)]:
                footprints.append(dict(arm=arm,region=region,id_convention=mode,
                    horizon_years=int(times[-1]),**footprint_outcome(times,panel,area)))
    out=HERE/'shared-prefix';out.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'outcomes.csv',index=False)
    pd.DataFrame(footprints).to_csv(out/'footprints.csv',index=False)
    pd.DataFrame(series).to_csv(out/'series.csv',index=False)
    (out/'provenance.json').write_text(json.dumps(dict(seed=1001,histories_per_arm=1,
        completed_full_histories=0,common_frames=frames,horizon_years=int(times[-1]),
        nominal_cell_area_km2=area,input_sha256=hashes,
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        note='Exploratory shared prefix after the noon resource deadline, not a completed 500-period experiment.'),indent=2)+'\n')
    print(pd.DataFrame(rows).to_string(index=False))
    print(pd.DataFrame(footprints)[['arm','region','id_convention','anchor_qualified',
          'first_fragmentation_loss','recovery_observed','endpoint_largest_footprint_share']].to_string(index=False))


if __name__=='__main__':main()
