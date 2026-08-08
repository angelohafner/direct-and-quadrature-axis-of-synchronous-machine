import unittest

import numpy as np

from animate_dq_axes import axis_vectors, rotate_points, rotor_outline


class GeometryTests(unittest.TestCase):
    def test_d_and_q_axes_are_orthogonal_unit_vectors(self) -> None:
        d_axis, q_axis = axis_vectors(np.deg2rad(37.0))

        self.assertAlmostEqual(float(np.linalg.norm(d_axis)), 1.0)
        self.assertAlmostEqual(float(np.linalg.norm(q_axis)), 1.0)
        self.assertAlmostEqual(float(np.dot(d_axis, q_axis)), 0.0, places=12)

    def test_rotor_outline_rotates_rigidly_with_d_axis(self) -> None:
        angle = np.deg2rad(-42.0)
        expected = rotate_points(rotor_outline(), angle)

        self.assertTrue(np.allclose(expected[0], rotate_points(rotor_outline()[0:1], angle)[0]))
        self.assertTrue(np.allclose(np.linalg.norm(expected, axis=1), np.linalg.norm(rotor_outline(), axis=1)))


if __name__ == "__main__":
    unittest.main()
