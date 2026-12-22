"""Correlate transfers within jurisdictions without increasing expected volume."""
import numpy as np


def coordinate_transfers(owner, ordinary, area, districts, rng):
    eligible = (districts > 0) & (owner > 0)
    result = ordinary.copy()
    base = float(area[eligible & (ordinary != owner)].sum())
    expected = 0.
    bound = int(max(owner.max(), ordinary.max())) + 1
    ordinary_by = np.bincount(ordinary, weights=area * eligible * (ordinary != owner), minlength=bound)
    expected_by = np.zeros(bound)
    realized_by = np.zeros(bound)
    active_parts = 0
    stride = int(owner.max()) + 1
    indices = np.flatnonzero(eligible)
    keys = districts[indices] * stride + owner[indices]
    order = np.argsort(keys, kind='stable')
    indices, keys = indices[order], keys[order]
    cuts = np.flatnonzero(np.diff(keys)) + 1
    for members in np.split(indices, cuts):
        if not len(members):
            continue
        incumbent = owner[members[0]]
        total_area = float(area[members].sum())
        bidders, inverse = np.unique(ordinary[members], return_inverse=True)
        transferred = np.bincount(inverse, weights=area[members], minlength=len(bidders))
        keep = (bidders != incumbent) & (bidders > 0)
        bidders, transferred = bidders[keep], transferred[keep]
        result[members] = incumbent
        if not len(bidders):
            continue
        active_parts += 1
        probabilities = transferred / total_area
        assert probabilities.sum() <= 1 + 1e-12
        expected += float(total_area * probabilities.sum())
        expected_by[bidders] += transferred
        draw = rng.random()
        selection = int(np.searchsorted(np.cumsum(probabilities), draw, side='right'))
        if selection < len(bidders):
            result[members] = bidders[selection]
            realized_by[bidders[selection]] += total_area
    np.testing.assert_allclose(expected, base, rtol=1e-12, atol=1e-7)
    np.testing.assert_allclose(expected_by, ordinary_by, rtol=1e-12, atol=1e-7)
    return result, dict(ordinary_gross_area=base, coordinated_expected_area=expected,
                        coordinated_realized_area=float(area[eligible & (result != owner)].sum()),
                        active_parts=active_parts,
                        bidder_rows=[dict(bidder=int(i), ordinary_area=float(ordinary_by[i]),
                                          expected_area=float(expected_by[i]), realized_area=float(realized_by[i]))
                                     for i in np.flatnonzero((ordinary_by + realized_by) > 0)])
