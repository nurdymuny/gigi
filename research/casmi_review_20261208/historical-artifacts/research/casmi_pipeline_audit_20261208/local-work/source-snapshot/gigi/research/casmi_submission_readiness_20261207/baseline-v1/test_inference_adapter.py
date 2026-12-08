"""Unlabeled adapter tests with analytically known feature/view answers."""
from contextlib import nullcontext
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace

import numpy as np
import pandas as pd

import inference_adapter as a


def row(mid="opaque", row_id=0, mode="positive", energy=(20.,), precursor=100.):
    return dict(molecule_id=mid, row_id=row_id, precursor_mz=precursor,
                adduct="[M+H]+", ionization_mode=mode, collision_energy_ev=list(energy),
                ms2_mzs=[10., 20.], ms2_normalized_intensities=[.25, 1.])


def helpers():
    chem = SimpleNamespace(neutral_mass=lambda masses, adducts: np.asarray(masses, float),
                           adduct_index=lambda adduct: 7,
                           parse_formula=lambda formula: {"C": int(formula[1:])})
    fpnet = SimpleNamespace(prep_peaks=lambda mz, it, prec: (np.asarray(mz, float), np.sqrt(np.asarray(it, float))))
    spectra = SimpleNamespace(merge_spectra=lambda pairs: (np.concatenate([p[0] for p in pairs]),
                                                           np.concatenate([p[1] for p in pairs])))
    frag = SimpleNamespace(frag_features=lambda masses, peaks: (0., float(masses[0]) / 100.))
    identities = {"S0": "identity-a", "S0dup": "identity-a", "S1": "identity-b", "outside": "identity-c"}
    return a.Helpers(chem, fpnet, spectra, frag, canonicalize=identities.get)


def assets():
    pool = pd.DataFrame(dict(mass=[100. * (1 - 10e-6), 100., 100.0005, 100.002],
                             smiles=["S0", "S0dup", "S1", "outside"], formula=["C1", "C1", "C3", "C1"]))
    packed = np.packbits(np.array([[1, 0], [1, 0], [0, 1], [1, 1]], dtype=np.uint8), axis=1)
    return a.CandidateAssets(pool, packed, np.array([20., 20., 80., 90.]), np.arange(5), 2)


class InferenceAdapterTests(unittest.TestCase):
    def evidence(self, records=None):
        h = helpers()
        records = records or [row(row_id=10, energy=(20.,)), row(row_id=11, mode="negative", energy=(40.,))]
        plan = a.prepare_views(records, h)
        z = np.array([[2., 4.], [6., 8.], [10., 12.], [14., 16.]])
        e = np.zeros((4, 10))
        return a.build_evidence(plan.groups[0], z, e, assets(), h)

    def test_exact_eight_features_and_baseline(self):
        result = self.evidence()
        np.testing.assert_array_equal(result.pids, [0, 2])
        self.assertEqual(result.identities, ("identity-a", "identity-b"))
        p = 1. / (1. + np.exp(-np.array([4., 6.])))
        expected = np.array([[4., 6., 2., 12., p[0] / (1. + p[1]), -np.log(2.) / 10., -10., .2],
                             [6., 8., 4., 14., p[1] / (1. + p[0]), -np.log(4.) / 10., -5., .8]])
        np.testing.assert_allclose(result.raw_base8, expected, rtol=1e-9, atol=1e-9)
        mean, sd = expected.mean(axis=0), expected.std(axis=0)
        np.testing.assert_allclose(result.base8, (expected - mean) / sd, rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(result.baseline, [12., 14.], rtol=1e-14)
        np.testing.assert_allclose(result.context, [.5, 1., 1.])
        np.testing.assert_allclose(result.context32, np.column_stack([result.base8, result.base8 * .5, result.base8, result.base8]))

    def test_view_selection_keeps_first_eight_per_mode_in_source_order(self):
        records = [row(row_id=i, mode="positive" if i % 2 == 0 else "negative", energy=(i,)) for i in range(20)]
        plan = a.prepare_views(list(reversed(records)), helpers())
        group = plan.groups[0]
        self.assertEqual([r["row_id"] for r in group.rows], list(range(16)))
        self.assertEqual((group.start, group.singles, group.merges), (0, 16, 2))
        self.assertEqual(len(plan.items), 18)
        # Merges sorted by mode: negative then positive; single views stay source-ordered.
        self.assertEqual(plan.items[16]["mode"], -1.)
        self.assertEqual(plan.items[17]["mode"], 1.)
        self.assertEqual(plan.items[16]["ce"], 8.)
        self.assertEqual(plan.items[17]["ce"], 7.)
        self.assertEqual(plan.items[16]["n_merged"], 8)

    def test_missing_row_ids_use_input_order(self):
        records = [row(row_id=i, energy=(i,)) for i in range(10)]
        for record in records:
            del record["row_id"]
        plan = a.prepare_views(records, helpers())
        self.assertEqual([r["row_id"] for r in plan.groups[0].rows], list(range(8)))
        self.assertEqual([item["ce"] for item in plan.items[:8]], list(map(float, range(8))))

    def test_opaque_molecule_ids_and_global_view_slices(self):
        records = [row(mid="z", row_id=2), row(mid="a", row_id=1)]
        plan = a.prepare_views(records, helpers())
        self.assertEqual([g.molecule_id for g in plan.groups], ["a", "z"])
        self.assertEqual([(g.start, g.singles, g.merges) for g in plan.groups], [(0, 1, 1), (2, 1, 1)])
        z = np.array([[0., 1.], [2., 3.], [4., 5.], [6., 7.]])
        e = np.zeros((4, 10))
        first = a.build_evidence(plan.groups[0], z, e, assets(), helpers())
        second = a.build_evidence(plan.groups[1], z, e, assets(), helpers())
        np.testing.assert_array_equal(first.raw_base8[:, 3], [2., 3.])
        np.testing.assert_array_equal(second.raw_base8[:, 3], [6., 7.])

    def test_query_structure_columns_are_refused(self):
        for field in ("official_key", "smiles", "normalized_smiles", "inchikey14", "truth", "role", "candidate_hit"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "column"):
                a.prepare_views([{**row(), field: "answer"}], helpers())

    def test_duplicate_or_mixed_row_ids_are_refused(self):
        for records in ([row(), row()], [row(), {k:v for k,v in row(row_id=1).items() if k != "row_id"}]):
            with self.assertRaisesRegex(ValueError, "row_id"):
                a.prepare_views(records, helpers())

    def test_missing_energy_stays_unknown(self):
        record = row(energy=())
        record["collision_energy_ev"] = None
        plan = a.prepare_views([record], helpers())
        for item in plan.items:
            self.assertEqual(item["ce"], 0.)
            self.assertEqual(item["ce_known"], 0.)
            self.assertEqual(item["n_merged"], 1)

    def test_mass_window_and_identity_dedup_are_both_required(self):
        result = self.evidence()
        np.testing.assert_array_equal(result.pids, [0, 2])
        self.assertNotIn("identity-c", result.identities)
        lower, upper = 100. * (1 - 10e-6), 100. * (1 + 10e-6)
        indices = a.mass_candidates(np.array([lower - .0001, lower, 100., upper, upper + .0001]), [100., np.nan])
        np.testing.assert_array_equal(indices, [1, 2, 3])

    def test_candidate_mass_union(self):
        np.testing.assert_array_equal(a.mass_candidates(np.array([100., 200., 300.]), [100., 200.]), [0, 1])

    def test_empty_candidates_refuse_without_inventing_guesses(self):
        plan = a.prepare_views([row(precursor=500.)], helpers())
        with self.assertRaises(a.NoCandidatesError):
            a.build_evidence(plan.groups[0], np.ones((2, 2)), np.zeros((2, 10)), assets(), helpers())

    def test_numerical_arrays_and_source_peaks_are_validated(self):
        bad = row()
        bad["ms2_normalized_intensities"] = [1., float("nan")]
        with self.assertRaisesRegex(ValueError, "peak"):
            a.prepare_views([bad], helpers())
        plan = a.prepare_views([row()], helpers())
        with self.assertRaisesRegex(ValueError, "finite"):
            a.build_evidence(plan.groups[0], np.full((2, 2), np.nan), np.zeros((2, 10)), assets(), helpers())

    def test_cached_encoder_alignment_is_required(self):
        plan = a.prepare_views([row()], helpers())
        with self.assertRaisesRegex(ValueError, "align"):
            a.build_evidence(plan.groups[0], np.ones((1, 2)), np.zeros((2, 10)), assets(), helpers())

    def test_permutation_with_stable_row_ids_does_not_change_features(self):
        records = [row(row_id=10, energy=(20.,)), row(row_id=11, mode="negative", energy=(40.,))]
        forward = self.evidence(records)
        backward = self.evidence(list(reversed(records)))
        np.testing.assert_array_equal(forward.raw_base8, backward.raw_base8)
        np.testing.assert_array_equal(forward.context32, backward.context32)

    def test_fragment_coverage_receives_original_intensity_not_sqrt(self):
        h = helpers()
        h.frag.frag_features = lambda masses, peaks: (0., sum(float(np.sum(intensity)) for _, intensity, _ in peaks))
        plan = a.prepare_views([row(row_id=0), row(row_id=1)], h)
        result = a.build_evidence(plan.groups[0], np.ones((3, 2)), np.zeros((3, 10)), assets(), h)
        np.testing.assert_allclose(result.raw_base8[:, 7], [2.5, 2.5])

    def test_encoder_checkpoint_digest_refuses_before_load(self):
        fake_torch = SimpleNamespace(cuda=SimpleNamespace(is_available=lambda: False), load=Mock())
        with tempfile.TemporaryDirectory() as directory, patch.dict("sys.modules", {"torch": fake_torch}):
            checkpoint = Path(directory) / "synthetic.pt"
            checkpoint.write_bytes(b"synthetic checkpoint")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                a.FPNetEncoder(checkpoint, "0" * 64, helpers())
            fake_torch.load.assert_not_called()

    def test_encoder_batches_preserve_order_and_use_inference_only_loading(self):
        class Tensor:
            def __init__(self, value): self.value = value
            def float(self): return self
            def cpu(self): return self
            def numpy(self): return self.value

        class Model:
            def __init__(self): self.strict = None; self.evaluated = False; self.batches = []
            def load_state_dict(self, state, strict): self.strict = strict
            def to(self, device): return self
            def eval(self): self.evaluated = True; return self
            def __call__(self, items):
                self.batches.append(len(items))
                return Tensor(np.array([[item, -item] for item in items], float)), Tensor(np.zeros((len(items), 10)))

        model = Model()
        fake_torch = SimpleNamespace(cuda=SimpleNamespace(is_available=lambda: False),
            set_num_threads=Mock(), manual_seed=Mock(), load=Mock(return_value=dict(nbits=2,d=1,layers=1,model={})),
            inference_mode=lambda: nullcontext(), autocast=lambda *args, **kwargs: nullcontext())
        h = helpers()
        h.fpnet.FPNet = lambda *args, **kwargs: model
        h.fpnet.autocast_dtype = lambda device: "synthetic"
        h.fpnet.collate = lambda items, device: (items,)
        with tempfile.TemporaryDirectory() as directory, patch.dict("sys.modules", {"torch": fake_torch}):
            checkpoint = Path(directory) / "synthetic.pt"
            checkpoint.write_bytes(b"synthetic checkpoint")
            encoder = a.FPNetEncoder(checkpoint, hashlib.sha256(checkpoint.read_bytes()).hexdigest(), h, batch_size=2)
            z, e = encoder.infer([1., 2., 3., 4., 5.])
            np.testing.assert_array_equal(z[:, 0], [1., 2., 3., 4., 5.])
            self.assertEqual(model.batches, [2, 2, 1])
            self.assertTrue(model.strict)
            self.assertTrue(model.evaluated)
            self.assertEqual(e.shape, (5, 10))
            self.assertTrue(fake_torch.load.call_args.kwargs["weights_only"])


if __name__ == "__main__":
    unittest.main()
