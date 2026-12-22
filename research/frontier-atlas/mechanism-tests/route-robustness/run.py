"""Bounded initiation-rule sensitivity; original model source is never modified."""
from pathlib import Path
import argparse, csv, hashlib, json, sys, types
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
HYDRAULIC = REPO / 'research/frontier-atlas/model/hydraulic'
SOURCE = REPO / 'route-experiment/attempts-and-wins/stage_model.py'
sys.path.insert(0, str(HYDRAULIC))


def load_model(hook=None):
    source = SOURCE.read_text()
    marker = '        challengers = border.any(axis=2) & (opportunity[t] < pressure_to_challenge)'
    assert source.count(marker) == 1
    if hook is not None:
        source = source.replace(marker, '        pressure_to_challenge = decision_hook(t, pressure_to_challenge, attempt_margin, attempt_access, current_loss, local_debt, border.any(axis=2))\n' + marker)
    module = types.ModuleType('route_rule_model')
    module.__file__ = str(SOURCE)
    module.decision_hook = hook
    exec(compile(source, str(SOURCE), 'exec'), module.__dict__)
    return module


def probability(rule, value, margin, access, loss, debt):
    if rule == 'margin_only':
        raw = .018 + .21*np.clip(margin-.10, 0, .7) + .075*loss + .065*np.clip(debt, 0, 1)
        return np.clip(value*raw, 0, 1)
    if rule == 'logistic':
        score = value + 4*margin + np.log(np.maximum(access, 1e-300)) + 2*loss + 2*np.clip(debt, 0, 1)
        return 1 / (1 + np.exp(-np.clip(score, -700, 700)))
    raise ValueError(rule)


def calibrate(rule, captured):
    archived, margin, access, loss, debt, eligible = captured
    target = archived[eligible].sum()
    low, high = (0., 1000.) if rule == 'margin_only' else (-100., 100.)
    for _ in range(100):
        middle = (low + high) / 2
        volume = probability(rule, middle, margin, access, loss, debt)[eligible].sum()
        if volume < target:
            low = middle
        else:
            high = middle
    value = (low + high) / 2
    fitted = probability(rule, value, margin, access, loss, debt)
    np.testing.assert_allclose(fitted[eligible].sum(), target, rtol=1e-12, atol=1e-12)
    return value


def setup(region, seeds, years=2000):
    model = load_model()
    import polity_experiment
    # The pinned checkout omits generated catchment inputs. Read identical
    # retained inputs from this experiment, never write into the original model.
    polity_experiment.HERE = HERE / 'inputs'
    geo = model.Geography.load(region)
    world = model.scenarios(seeds, years)
    initial = model.starts(geo, seeds, 7)
    regional = model.layers(geo)
    components = model.compile_network(regional[2])
    from cascade_geography import SpatialDefense, physical_graph
    paths, anchors = physical_graph(geo, 1)
    scale = 2000 / np.median(paths[:, anchors][np.triu_indices(len(anchors), 1)])
    def spatial(profile, equalized):
        obj = SpatialDefense(geo, paths, anchors, 'terrain', profile, 'severe', world[0]['frontier'])
        natural = obj.distance.copy()
        obj.challenger_distance = natural
        obj.attempt_distance = natural * (scale if equalized else 1)
        obj.win_distance = natural
        obj.defender_distance = natural
        obj.absorption_distance = natural
        return obj
    return model, geo, world, initial, regional, components, spatial, scale


class Captured(Exception):
    pass


def capture_initial(config, profile):
    _, geo, world, initial, regional, components, spatial, _ = config
    captured = []
    def hook(t, *args):
        assert t == 0
        captured.extend(np.array(a, copy=True) for a in args)
        raise Captured
    try:
        load_model(hook).simulate(geo, regional, components, initial, world, 1, 1, 1, spatial(profile, False))
    except Captured:
        pass
    assert len(captured) == 6
    return captured


def run_region(region, years=2000):
    seeds = list(range(109, 117))
    config = setup(region, seeds, years)
    _, geo, world, initial, regional, components, spatial, scale = config
    rows, diagnostics = [], []
    for profile in ('concentrated', 'distributed'):
        captured = capture_initial(config, profile)
        for rule in ('archived', 'margin_only', 'logistic'):
            value = None if rule == 'archived' else calibrate(rule, captured)
            for equalized in (False, True):
                first = []
                def hook(t, old, margin, access, loss, debt, eligible):
                    result = old if rule == 'archived' else probability(rule, value, margin, access, loss, debt)
                    assert np.isfinite(result).all() and ((result >= 0) & (result <= 1)).all()
                    if t == 0:
                        first.append(dict(region=region, profile=profile, rule=rule, equalized=equalized,
                            parameter=value, route_scale=float(scale), eligible=int(eligible.sum()),
                            expected_attempts=float(result[eligible].sum()),
                            mean_probability=float(result[eligible].mean()),
                            min_probability=float(result[eligible].min()), max_probability=float(result[eligible].max()),
                            expected_by_seed=[float(x) for x in (result*eligible).sum(axis=1)]))
                    return result
                result, _, _ = load_model(hook).simulate(geo, regional, components, initial, world, 1, 1, 1, spatial(profile, equalized))
                diagnostics.extend(first)
                for i, seed in enumerate(seeds):
                    rows.append(dict(region=region, profile=profile, rule=rule, equalized=equalized,
                                     seed=seed, **{k: v[i] for k, v in result.items()}))
                print(region, profile, rule, equalized, 'complete', flush=True)
    return rows, diagnostics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--region', choices=('europe', 'china'), required=True)
    parser.add_argument('--years', type=int, default=2000)
    args = parser.parse_args()
    if args.years != 2000:
        raise ValueError('Declared batch horizon is 2000; use tests for cheap correctness checks')
    rows, diagnostic = run_region(args.region, args.years)
    with (HERE / f'{args.region}.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)
    (HERE / f'{args.region}-calibration.json').write_text(json.dumps(diagnostic, indent=2) + '\n')
    (HERE / 'source-sha256.txt').write_text(hashlib.sha256(SOURCE.read_bytes()).hexdigest() + '  ' + str(SOURCE.relative_to(REPO)) + '\n')


if __name__ == '__main__':
    main()
