"""Observe the authors' realized histories without changing their transitions."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
sys.path.insert(0, str(REPO / 'macroregions/recurrence-experiments'))
from measurement import measure as regional_measure


def leader_series(owners, cell_area):
    largest, hhi = [], []
    for row in owners:
        _, counts = np.unique(row, return_counts=True)
        largest.append(counts.max() * cell_area)
        hhi.append(np.sum((counts / counts.sum()) ** 2))
    return np.asarray(largest), np.asarray(hhi)


def durable_identity(times, owners, cell_area, threshold=1e6, duration=50):
    """First sustained single-ID entry; ties: greatest current area, then ID."""
    candidates = {}
    for t, row in zip(times, owners):
        ids, counts = np.unique(row, return_counts=True)
        area = dict(zip(ids, counts * cell_area))
        eligible = {int(i) for i in ids if area[i] >= threshold}
        candidates = {i: candidates.get(i, int(t)) for i in eligible}
        ready = [i for i in eligible if t - candidates[i] >= duration]
        if ready:
            winner = min(ready, key=lambda i: (-area[i], i))
            return dict(polity_id=winner, onset=candidates[winner], confirmed=int(t))
    return None


def footprint_outcome(times, owners, cell_area, threshold=1e6, duration=50, share=.8):
    """First qualifying anchor, first fragmentation loss and first durable return.

    A displacement is the anchor losing its own share; it need not be regional
    fragmentation when another ID immediately controls the frozen territory.
    """
    times = np.asarray(times)
    owners = np.asarray(owners)
    if owners.ndim != 2 or len(times) != len(owners) or owners.shape[1] == 0:
        raise ValueError('Nonempty time-major owner panel required')
    if np.any(np.diff(times) <= 0) or not np.isfinite(times).all() or (owners <= 0).any():
        raise ValueError('Times must increase; observation IDs must be positive')
    end = int(times[-1])
    result = dict(anchor_qualified=False, anchor_id=None, anchor_onset=None,
                  anchor_confirmed=None, anchor_footprint_km2=None,
                  followup_after_anchor=None, first_displacement=None,
                  displacement_without_fragmentation=None, first_fragmentation_loss=None,
                  recovery_observed=False, recovery_id=None, recovery_identity=None,
                  recovery_onset=None, recovery_confirmed=None, return_wait=None,
                  return_onset_wait=None, possible_followup_after_loss=None,
                  time_at_risk=None, loss_right_censored=None,
                  endpoint_largest_footprint_share=None, endpoint_anchor_share=None)
    anchor = durable_identity(times, owners, cell_area, threshold, duration)
    if anchor is None:
        return result
    a = int(np.flatnonzero(times == anchor['confirmed'])[0])
    footprint = owners[a] == anchor['polity_id']
    count = int(footprint.sum())
    result.update(anchor_qualified=True, anchor_id=anchor['polity_id'],
                  anchor_onset=anchor['onset'], anchor_confirmed=anchor['confirmed'],
                  anchor_footprint_km2=count*cell_area, followup_after_anchor=end-anchor['confirmed'])
    candidate = {}
    for index in range(a, len(times)):
        t = int(times[index])
        ids, counts = np.unique(owners[index, footprint], return_counts=True)
        fractions = dict(zip((int(i) for i in ids), counts / count))
        maximum = max(fractions.values())
        original = fractions.get(anchor['polity_id'], 0.)
        if result['first_displacement'] is None and original < share:
            result['first_displacement'] = t
            result['displacement_without_fragmentation'] = bool(maximum >= share)
        if result['first_fragmentation_loss'] is None and maximum < share:
            result['first_fragmentation_loss'] = t
            result['possible_followup_after_loss'] = end-t
        if result['first_fragmentation_loss'] is not None and not result['recovery_observed']:
            eligible = {i for i, fraction in fractions.items() if fraction >= share}
            candidate = {i: candidate.get(i, t) for i in eligible}
            ready = [i for i in eligible if t-candidate[i] >= duration]
            if ready:
                winner = min(ready, key=lambda i: (-fractions[i], i))
                result.update(recovery_observed=True, recovery_id=winner,
                    recovery_identity='original_id' if winner == anchor['polity_id'] else 'other_id',
                    recovery_onset=candidate[winner], recovery_confirmed=t,
                    return_wait=t-result['first_fragmentation_loss'],
                    return_onset_wait=candidate[winner]-result['first_fragmentation_loss'])
        if index == len(times)-1:
            result.update(endpoint_largest_footprint_share=maximum, endpoint_anchor_share=original)
    if result['first_fragmentation_loss'] is not None:
        result['loss_right_censored'] = not result['recovery_observed']
        result['time_at_risk'] = (result['recovery_confirmed'] if result['recovery_observed'] else end)-result['first_fragmentation_loss']
    return result


def load_panel(path, count, periods):
    data = np.fromfile(path, dtype='<i4')
    expected = (periods+1)*count
    if len(data) != expected:
        raise ValueError(f'{path}: {len(data)} IDs; expected {expected}; incomplete or incompatible observation panel, not padded')
    panel = data.reshape(periods+1, count)
    if (panel <= 0).any():
        raise ValueError(f'{path}: nonpositive observation ID')
    return panel


def load_observed_panel(folder, region, mode, count, periods):
    """Prefer raw observations; accept lossless archived panels when absent."""
    binary=folder/f'{region}-{mode}.bin'
    if binary.exists():
        return load_panel(binary,count,periods),binary
    archive=folder/'owners.npz'
    if not archive.exists():
        raise ValueError(f'Missing {binary} and lossless owners.npz archive')
    key=f'{region}_{mode}'
    with np.load(archive,allow_pickle=False) as stored:
        if key not in stored.files:
            raise ValueError(f'{archive}: missing array {key}')
        panel=stored[key]
    if panel.dtype!=np.dtype('<i4'):
        raise ValueError(f'{archive}:{key}: expected little-endian int32, got {panel.dtype}')
    if panel.shape!=(periods+1,count) or (panel<=0).any():
        raise ValueError(f'{archive}:{key}: invalid shape or nonpositive observation IDs')
    return panel,archive


def equivalent_partitions(first, second):
    for a, b in zip(first, second):
        pairs = np.unique(np.column_stack((a, b)), axis=0)
        if len(pairs) != len(np.unique(a)) or len(pairs) != len(np.unique(b)):
            return False
    return True


def analyze_run(folder, attributes, cell_area):
    regional = pd.read_csv(folder/'regional.csv')
    info = pd.read_csv(folder/'run.csv').iloc[0]
    periods = len(regional)
    if periods != int(info.periods) or not np.array_equal(regional.period, np.arange(1, periods+1)):
        raise ValueError(f'{folder}: early termination or noncontiguous periods; no fabricated panel')
    if not np.array_equal(regional.elapsed_year, np.arange(1, periods+1)*5):
        raise ValueError('Unexpected period-to-calendar conversion')
    times = np.arange(periods+1)*5
    series, recurrence, events, footprints = [], [], [], []
    for region in ('China', 'Europe'):
        mask = attributes[region].to_numpy() == 1
        count = int(mask.sum())
        if not count:
            raise ValueError(f'Empty {region} mask')
        panels = {mode: load_observed_panel(folder,region,mode,count,periods)[0] for mode in ('strict','largest')}
        if not equivalent_partitions(panels['strict'], panels['largest']):
            raise ValueError('ID conventions changed realized government partitions')
        mask_hash = hashlib.sha256(np.flatnonzero(mask).astype('<i8').tobytes()).hexdigest()
        for mode, panel in panels.items():
            key = dict(run=str(folder.resolve()), seed=int(info.seed), setting=str(info.setting), region=region,
                       id_convention=mode, periods=periods, horizon_years=int(times[-1]),
                       complete_500_periods=periods == 500, mask_cells=count,
                       nominal_cell_area_km2=cell_area, mask_nominal_km2=count*cell_area,
                       mask_indices_sha256=mask_hash)
            largest, hhi = leader_series(panel, cell_area)
            # Published HHI uses area shares, equal nominal cells in supplied map.
            observed_hhi = regional[f'HHI_{region}'].to_numpy(float)
            observed_largest = regional[f'largest_{region}_cells'].to_numpy(float)
            if not np.isfinite(observed_hhi).all() or not np.isfinite(observed_largest).all():
                raise ValueError('Original outputs contain missing/nonfinite periods; no padded history')
            np.testing.assert_allclose(hhi[1:], observed_hhi, rtol=1e-8, atol=1e-10)
            np.testing.assert_allclose(largest[1:]/cell_area, observed_largest, rtol=0, atol=1e-8)
            for t, area, concentration in zip(times, largest, hhi):
                series.append({**key, 'elapsed_year':int(t), 'largest_km2':float(area),
                               'HHI':float(concentration), 'original_period_observed':bool(t>0)})
            for threshold in (500000, 1000000, 2000000):
                for duration in (0,50):
                    for ratio in (1.,.8):
                        result = regional_measure(times, largest, threshold, duration, ratio)
                        losses = result.pop('losses')
                        identity = {**key,'threshold_km2':threshold,'duration':duration,'exit_ratio':ratio}
                        recurrence.append({**identity,**result})
                        events.extend({**identity,'event':i+1,**e} for i,e in enumerate(losses))
            footprints.append({**key,**footprint_outcome(times,panel,cell_area)})
    return series,recurrence,events,footprints


def export(folders, attributes_path, area, output):
    attributes = pd.read_csv(attributes_path)
    all_rows = [[],[],[],[]]
    for folder in folders:
        for destination, rows in zip(all_rows, analyze_run(folder, attributes, area)):
            destination.extend(rows)
    output.mkdir(parents=True,exist_ok=True)
    for name, rows in zip(('regional-series','recurrence-runs','recurrence-losses','footprint-runs'),all_rows):
        frame=pd.DataFrame(rows)
        if name=='recurrence-losses' and frame.empty:
            frame=pd.DataFrame(columns=['run','seed','setting','region','id_convention','periods',
                'horizon_years','complete_500_periods','mask_cells','nominal_cell_area_km2',
                'mask_nominal_km2','mask_indices_sha256','threshold_km2','duration','exit_ratio',
                'event','loss','return_onset','return_confirmed','possible_followup',
                'observed_return','exposure','onset_wait'])
        frame.to_csv(output/f'{name}.csv',index=False)
    recurrence = pd.DataFrame(all_rows[1]); footprints = pd.DataFrame(all_rows[3])
    grouping = ['setting','region','id_convention','threshold_km2','duration','exit_ratio','horizon_years','complete_500_periods']
    summary = recurrence.groupby(grouping).agg(histories=('seed','size'),formed=('formed','sum'),
        histories_with_loss=('n_losses',lambda z:(z>0).sum()),histories_with_return=('n_returns',lambda z:(z>0).sum()),
        loss_events=('n_losses','sum'),return_events=('n_returns','sum'))
    summary['censored_loss_events']=summary.loss_events-summary.return_events
    summary.to_csv(output/'recurrence-summary.csv')
    rows=[]
    for key,g in footprints.groupby(['setting','region','id_convention','horizon_years','complete_500_periods']):
        eligible=g[g.first_fragmentation_loss.notna()]
        returned=eligible[eligible.recovery_observed]
        rows.append(dict(zip(['setting','region','id_convention','horizon_years','complete_500_periods'],key)) |
                    dict(histories=len(g),anchors=int(g.anchor_qualified.sum()),
                    histories_with_displacement=int(g.first_displacement.notna().sum()),
                    eligible_fragmentation_losses=len(eligible),observed_recoveries=len(returned),
                    original_id_recoveries=int((returned.recovery_identity=='original_id').sum()),
                    other_id_recoveries=int((returned.recovery_identity=='other_id').sum()),
                    censored_losses=len(eligible)-len(returned),time_at_risk=float(eligible.time_at_risk.sum()),
                    median_completed_wait=returned.return_wait.median()))
    pd.DataFrame(rows).to_csv(output/'footprint-summary.csv',index=False)
    (output/'measurement-provenance.json').write_text(json.dumps(dict(
        cell_area_km2=area,attributes_sha256=hashlib.sha256(attributes_path.read_bytes()).hexdigest(),
        recurrence_source_sha256=hashlib.sha256((REPO/'macroregions/recurrence-experiments/measurement.py').read_bytes()).hexdigest(),
        run_directories=[str(p) for p in folders],
        observed_input_sha256={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for p in folders
            for f in {p/'regional.csv',p/'run.csv',*[load_observed_panel(p,region,mode,int((attributes[region]==1).sum()),len(pd.read_csv(p/'regional.csv')))[1] for region in ('China','Europe') for mode in ('strict','largest')]}},
        note='Mask totals use nominal equal cell area, not inferred modern boundaries; ID conventions are sensitivity readings of identical realized partitions.'),indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--runs',type=Path,required=True)
    parser.add_argument('--attributes',type=Path,default=ROOT/'inputs/attributes.csv')
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--cell-area-km2',type=float)
    group.add_argument('--area-metadata',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'measurement')
    args=parser.parse_args()
    area=args.cell_area_km2 if args.cell_area_km2 is not None else json.loads(args.area_metadata.read_text())['cell_area_km2']
    if not np.isfinite(area) or area<=0:raise ValueError('Positive explicit cell area required')
    folders=sorted({p.parent for p in args.runs.rglob('regional.csv')})
    if not folders:raise ValueError('No observed runs found')
    export(folders,args.attributes,float(area),args.output)


if __name__=='__main__':
    main()
