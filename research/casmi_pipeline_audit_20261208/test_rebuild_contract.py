"""Boundary tests for the new explicit reader, using invented identities only."""
import tempfile
from pathlib import Path
import unittest
from unittest import mock
import numpy as np
import rebuild_inputs as reader
from rebuild_inputs import admit_identities, make_mask, checked, project_joint


class RebuildContractTests(unittest.TestCase):
    def test_reserved_identity_refused_before_measurements(self):
        with self.assertRaisesRegex(ValueError,'Reserved identity'):
            admit_identities([dict(key='sealed',candidates=['a'])],{'sealed'},1)

    def test_duplicate_query_refused(self):
        with self.assertRaisesRegex(ValueError,'Duplicate query'):
            admit_identities([dict(key='q',candidates=['a'])]*2,set(),2)

    def test_duplicate_candidate_refused(self):
        with self.assertRaisesRegex(ValueError,'Duplicate candidate'):
            admit_identities([dict(key='q',candidates=['a','a'])],set(),1)

    def test_opened_identity_and_unique_candidates_admitted(self):
        admit_identities([dict(key='opened',candidates=['a','b'])],{'sealed'},1)

    def test_invalid_digest_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'input';path.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'Digest mismatch'):checked(path,'0'*64)

    def test_missing_candidate_certificate_disables_entire_query(self):
        self.assertFalse(make_mask(True,1,np.array([True,True,False]),np.array([True,False,False])))

    def test_solved_complete_query_is_available(self):
        self.assertTrue(make_mask(True,1,np.array([True,True]),np.array([True,True])))

    def test_unattempted_cannot_be_certified(self):
        with self.assertRaisesRegex(ValueError,'Unattempted'):
            make_mask(True,1,np.array([True,False]),np.array([False,True]))

    def test_invalid_pair_counts_refused(self):
        for count in [-1,.5,float('nan'),float('inf')]:
            with self.subTest(count=count), self.assertRaisesRegex(ValueError,'Pair count'):
                make_mask(True,count,np.array([True]),np.array([True]))

    def test_pairs_without_original_measurements_refused(self):
        with self.assertRaisesRegex(ValueError,'Pairs without'):
            make_mask(False,1,np.array([False]),np.array([False]))

    def test_changed_cache_and_manifest_refused_against_freeze(self):
        with self.assertRaisesRegex(ValueError,'Frozen opened-input'):
            reader.bind_opened_manifest({'files':dict.fromkeys(['groups.json','layout.npz','base8.npz'],'changed')},
                                       dict.fromkeys(['groups.json','layout.npz','base8.npz'],'original'))

    def test_frozen_cache_manifest_admitted(self):
        expected=dict.fromkeys(['groups.json','layout.npz','base8.npz'],'original')
        reader.bind_opened_manifest({'files':expected.copy()},expected)

    def test_certificate_count_matches_candidate_count(self):
        with self.assertRaisesRegex(ValueError,'Candidate certificate count'):
            reader.check_certificate_axes(np.array([True]),np.array([True]),2)

    def test_load_refuses_reserved_before_any_measurement(self):
        # This exercises load(), rather than trusting the admission helper alone.
        pinned=dict.fromkeys(['groups.json','layout.npz','base8.npz'],'original')
        groups=[dict(key='sealed',candidates=['a'])]+[dict(key=f'q{i}',candidates=['a']) for i in range(1279)]
        def fake_read(path):
            name=Path(path).name
            if name=='source-inventory.json':return {'preserved_artifacts':{}}
            if name=='ranking-freeze.json':return {'inputs':{'old_inputs':{'opened_inputs':pinned}}}
            if name=='manifest.json':return {'files':pinned.copy()}
            if name=='groups.json':return groups
            raise AssertionError('Unexpected read before identity rejection: '+name)
        with tempfile.TemporaryDirectory() as directory:
            reservation=Path(directory)/'reservation.csv';reservation.write_text('official_key\nsealed\n')
            def fake_checked(path,digest):return reservation if Path(path).name=='reservation.csv' else path
            with mock.patch.object(reader,'read',side_effect=fake_read),mock.patch.object(reader,'checked',side_effect=fake_checked),mock.patch.object(reader.np,'load',side_effect=AssertionError('Measurements opened too early')) as measurement:
                with self.assertRaisesRegex(ValueError,'Reserved identity'):reader.load()
                measurement.assert_not_called()

    def test_load_binds_encoder_before_measurements(self):
        pinned=dict.fromkeys(['groups.json','layout.npz','base8.npz'],'original')
        groups=[dict(key=f'q{i}',candidates=['a']) for i in range(1280)]
        def fake_read(path):
            name=Path(path).name
            if name=='source-inventory.json':return {'preserved_artifacts':{}}
            if name=='ranking-freeze.json':return {'inputs':{'old_inputs':{'opened_inputs':pinned}}}
            if name=='manifest.json':return {'files':pinned.copy()}
            if name=='groups.json':return groups
            raise AssertionError('Unexpected read before encoder binding: '+name)
        with tempfile.TemporaryDirectory() as directory:
            reservation=Path(directory)/'reservation.csv';reservation.write_text('official_key\nsealed\n')
            def fake_checked(path,digest):return reservation if Path(path).name=='reservation.csv' else path
            with mock.patch.object(reader,'read',side_effect=fake_read),mock.patch.object(reader,'checked',side_effect=fake_checked),mock.patch.object(reader,'verify_encoder_binding',create=True,side_effect=ValueError('encoder cache binding mismatch')) as binding,mock.patch.object(reader.np,'load',side_effect=AssertionError('Measurements opened too early')) as measurement:
                with self.assertRaisesRegex(ValueError,'encoder cache'):reader.load()
                binding.assert_called_once()
                measurement.assert_not_called()

    def test_attempt_after_failure_refused(self):
        with self.assertRaisesRegex(ValueError,'Failure'):
            make_mask(True,1,np.array([True,True,True]),np.array([True,False,True]))

    def test_scalar_changes_survive_projection(self):
        result=project_joint(np.zeros((2,38)),np.array([1.,3.]),np.array([True,True]))
        np.testing.assert_array_equal(result[:,38],[1.,3.])

    def test_mask_preserves_common_features(self):
        rich=np.arange(76.).reshape(2,38)
        result=project_joint(rich,np.array([1.,3.]),np.array([False,False]))
        np.testing.assert_array_equal(result[:,:38],rich)
        np.testing.assert_array_equal(result[:,38],[0.,0.])

    def test_numeric_mask_refused(self):
        with self.assertRaisesRegex(ValueError,'Boolean'):
            project_joint(np.zeros((2,38)),np.array([1.,3.]),np.array([1,0]))


if __name__=='__main__':unittest.main()
