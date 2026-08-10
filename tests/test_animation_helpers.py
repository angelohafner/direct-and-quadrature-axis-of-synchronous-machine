import unittest

import numpy as np

from animate_rotating_field_clarke import (
    chapter_for_time,
    electrical_angle,
    representative_angles,
)


class AnimationHelperTests(unittest.TestCase):
    def test_representative_angles_cover_30_degree_steps(self) -> None:
        angles = representative_angles()

        self.assertEqual(len(angles), 12)
        self.assertTrue(np.allclose(angles, np.deg2rad(np.arange(0.0, 360.0, 30.0))))

    def test_electrical_angle_completes_requested_revolutions(self) -> None:
        self.assertAlmostEqual(electrical_angle(0.0, 40.0, 2.0), 0.0)
        self.assertAlmostEqual(electrical_angle(40.0, 40.0, 2.0), 4.0 * np.pi)

    def test_chapters_are_ordered_and_bounded(self) -> None:
        self.assertEqual(chapter_for_time(0.0, 40.0), "intro")
        self.assertEqual(chapter_for_time(10.0, 40.0), "three_phase")
        self.assertEqual(chapter_for_time(22.0, 40.0), "quadrature")
        self.assertEqual(chapter_for_time(30.0, 40.0), "clarke")
        self.assertEqual(chapter_for_time(38.0, 40.0), "synthesis")


if __name__ == "__main__":
    unittest.main()
