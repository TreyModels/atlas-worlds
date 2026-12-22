from collections import deque
import unittest
import numpy as np
from engine import load_grid
from initialization import make_map


class InitializationTests(unittest.TestCase):
    def test_fill_preserves_known_cells_and_forms_connected_governments(self):
        for region in ('Europe', 'East Asia'):
            grid = load_grid(region)
            old = grid['start']
            start = make_map(grid, 'fill', 20000, 501)
            np.testing.assert_array_equal(start[old > 0], old[old > 0])
            self.assertTrue((start[(old == 0) & (grid['people'] > 0)] > 0).all())
            for ident in np.unique(start[start > old.max()]):
                cells = set(np.flatnonzero(start == ident))
                queue = deque([cells.pop()])
                while queue:
                    for j in grid['adj'][:, queue.popleft()]:
                        if j in cells:
                            cells.remove(j)
                            queue.append(j)
                self.assertFalse(cells)

    def test_hidden_cells_were_known_and_target_is_approximated(self):
        grid = load_grid('Europe')
        old = grid['start']
        for share in (.25, .5):
            start = make_map(grid, 'hide', share, 501)
            self.assertTrue(((start == old) | ((old > 0) & (start == 0))).all())
            removed = grid['area'][(old > 0) & (start == 0)].sum() / grid['area'][old > 0].sum()
            self.assertLess(abs(removed - share), .05)

    def test_synthetic_map_is_reproducible_and_complete(self):
        grid = load_grid('East Asia')
        a = make_map(grid, 'synthetic', 60000, 501)
        np.testing.assert_array_equal(a, make_map(grid, 'synthetic', 60000, 501))
        self.assertTrue((a > 0).all())


if __name__ == '__main__':
    unittest.main()
