import unittest
from complete_candidate_comparison import candidate_union


class CandidateUnionTests(unittest.TestCase):
    def test_originals_survive_alternative(self):
        keys, added = candidate_union(['original'], [4], {'4': 'alternative'})
        self.assertEqual(keys, {'original', 'alternative'})
        self.assertEqual(added, ['alternative'])

    def test_identity_not_pid_defines_duplicates(self):
        keys, added = candidate_union(['old'], [1, 2, 3, 4],
                                     {'1': 'new', '2': 'new', '3': 'old', '4': None})
        self.assertEqual(keys, {'old', 'new'})
        self.assertEqual(added, ['new'])

    def test_incomplete_cache_refused(self):
        with self.assertRaisesRegex(ValueError, 'missing'):
            candidate_union(['old'], [1], {})


if __name__ == '__main__':
    unittest.main()
