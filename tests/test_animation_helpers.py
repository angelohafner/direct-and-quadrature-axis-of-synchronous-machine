import unittest

import numpy as np

from animate_rotating_field_clarke import (
    VECTOR_ARROW_WIDTH,
    VECTOR_PANEL_LIMIT,
    alpha_beta_label_positions,
    chapter_formula,
    chapter_title,
    chapter_for_time,
    electrical_angle,
    opaque_white_bbox,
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

    def test_label_background_is_opaque_white(self) -> None:
        bbox = opaque_white_bbox()

        self.assertEqual(bbox["facecolor"], "white")
        self.assertEqual(bbox["edgecolor"], "none")
        self.assertEqual(bbox["alpha"], 1.0)

    def test_alpha_beta_labels_are_offset_from_resultant_circle(self) -> None:
        positions = alpha_beta_label_positions()

        self.assertGreater(positions["alpha"][0], 1.5)
        self.assertGreater(positions["beta"][1], 1.5)

    def test_vector_panels_use_one_common_scale(self) -> None:
        self.assertEqual(VECTOR_PANEL_LIMIT, 1.78)

    def test_vector_arrows_use_one_common_linewidth(self) -> None:
        self.assertEqual(VECTOR_ARROW_WIDTH, 2.4)

    def test_clarke_formula_uses_mathtext_for_symbols(self) -> None:
        formula = chapter_formula("clarke")

        self.assertIn(r"i_\alpha", formula)
        self.assertIn(r"i_\beta", formula)
        self.assertIn(r"i_0", formula)
        self.assertIn(r"\frac{2}{3}", formula)
        self.assertIn(r"\sqrt{3}", formula)
        self.assertNotIn("i_alpha", formula)

    def test_synthesis_title_uses_mathtext_for_alpha_beta(self) -> None:
        title = chapter_title("synthesis")

        self.assertIn(r"\alpha", title)
        self.assertIn(r"\beta", title)


if __name__ == "__main__":
    unittest.main()
