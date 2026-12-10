from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import run_buoyancy as R


class RunnerTests(unittest.TestCase):
    def test_empty_candidate_list(self):
        with tempfile.TemporaryDirectory() as d, patch.object(R, 'FP', np.empty((0, 1279), np.uint8), create=True):
            error = None
            try:
                info = R.score_query((0, [], [], np.zeros(0), [], d))
            except ValueError as exc:
                error = exc
            self.assertIsNone(error, 'an empty candidate list must be scored as unavailable, not sent to the solver')
            self.assertEqual(info['max_iterations'], 0)
            with np.load(Path(d)/'0000.npz', allow_pickle=False) as z:
                self.assertEqual(z['original'].shape, (0, 25))
                self.assertEqual(z['kernel'].shape, (0, 0))
                metric, order = R.metrics(z['b0'], z['identities'], None)
                self.assertEqual(metric['rr'], 0.)
                self.assertIsNone(metric['nll'])
                self.assertEqual(len(order), 0)


if __name__ == '__main__':
    unittest.main()
