import unittest
import numpy as np

from screen import frame_time, pose_observations


class Screen(unittest.TestCase):
    def fixture(self):
        a = np.zeros((3,8))
        a[:,0] = [0,.01,.02]
        a[:,5] = np.sqrt(.5)
        a[:,-1] = np.sqrt(.5)
        return a

    def test_quaternion_convention(self):
        _, axis, _, _ = pose_observations(self.fixture())
        np.testing.assert_allclose(axis, np.tile([1,0,0], (3,1)), atol=1e-14)

    def test_refuse_pose_gap(self):
        a = self.fixture()
        a[-1,0] = .04
        with self.assertRaisesRegex(ValueError, 'gap'):
            pose_observations(a)

    def test_refuse_wrong_quaternion(self):
        a = self.fixture()
        a[-1,-1] = 1.2
        with self.assertRaisesRegex(ValueError, 'quaternion norm'):
            pose_observations(a)

    def test_edges_are_not_extrapolated(self):
        ans = frame_time(np.array([0,.01,.02]),np.array([-.01,0,.019,.02,.030]))
        self.assertEqual(ans['bracketed'],3)
        self.assertEqual(ans['outside_pose_span'],2)

    def test_long_bracket_is_not_counted(self):
        ans = frame_time(np.array([0,.01,.04]),np.array([.005,.025]))
        self.assertEqual(ans['bracketed'],1)
        self.assertEqual(ans['long_brackets'],1)


if __name__ == '__main__':
    unittest.main()
