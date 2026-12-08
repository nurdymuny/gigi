"""Corruption checks for the independent, read-only artifact inventory."""
import unittest
import numpy as np
import torch
from artifact_manifest import validate_completion,validate_identity,validate_epoch,validate_scores,validate_state


class ArtifactManifestTests(unittest.TestCase):
    def test_incomplete_final_report_is_refused(self):
        with self.assertRaisesRegex(ValueError,'only 7/25'):validate_completion(7,25,True)
        validate_completion(7,25,False)
        validate_completion(25,25,True)

    def test_relabelled_method_is_refused(self):
        with self.assertRaisesRegex(ValueError,'method'):
            validate_identity(dict(fold=0,method='greedy',freeze_sha256='abc'),0,'voracity','abc')

    def test_relabelled_fold_is_refused(self):
        with self.assertRaisesRegex(ValueError,'fold'):
            validate_identity(dict(fold=1,method='greedy',freeze_sha256='abc'),0,'greedy','abc')

    def test_wrong_epoch_is_refused(self):
        with self.assertRaisesRegex(ValueError,'epoch'):validate_epoch(dict(epoch=4),2)

    def test_changed_score_mask_is_refused(self):
        with self.assertRaisesRegex(ValueError,'availability mask'):
            validate_scores(np.array([1.,2.]),np.array([1.,np.nan]),2)

    def test_changed_epoch_zero_score_is_refused(self):
        with self.assertRaisesRegex(ValueError,'epoch-zero'):
            validate_scores(np.array([2.,np.nan]),np.array([1.,np.nan]),0)

    def test_wrong_tensor_shape_is_refused(self):
        with self.assertRaisesRegex(ValueError,'shape/dtype'):
            validate_state({'head':torch.zeros(2)}, {'head':torch.zeros(3)})

    def test_nonfinite_tensor_is_refused(self):
        with self.assertRaisesRegex(ValueError,'nonfinite'):
            validate_state({'head':torch.tensor([float('nan')])},{'head':torch.zeros(1)})

    def test_valid_states_and_masks_are_accepted(self):
        validate_state({'head':torch.ones(3)},{'head':torch.zeros(3)})
        validate_scores(np.array([2.,np.nan]),np.array([1.,np.nan]),2)


if __name__=='__main__':unittest.main()
