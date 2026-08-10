import unittest

import numpy as np

from rotating_field_model import (
    PHASE_AXES,
    clarke_space_vector,
    clarke_transform,
    phase_currents,
    phase_flux_vectors,
    quadrature_components,
    three_phase_resultant,
)


class RotatingFieldModelTests(unittest.TestCase):
    def test_phase_axes_are_unit_vectors_separated_by_120_degrees(self) -> None:
        self.assertTrue(np.allclose(np.linalg.norm(PHASE_AXES, axis=1), 1.0))
        self.assertAlmostEqual(float(np.dot(PHASE_AXES[0], PHASE_AXES[1])), -0.5)
        self.assertAlmostEqual(float(np.dot(PHASE_AXES[1], PHASE_AXES[2])), -0.5)

    def test_balanced_currents_sum_to_zero(self) -> None:
        for theta in np.linspace(0.0, 2.0 * np.pi, 13):
            self.assertAlmostEqual(float(np.sum(phase_currents(theta))), 0.0, places=12)

    def test_zero_degree_flux_vectors_reinforce_phase_a(self) -> None:
        vectors = phase_flux_vectors(0.0)
        resultant = three_phase_resultant(0.0)

        self.assertTrue(np.allclose(resultant, np.array([1.5, 0.0])))
        self.assertTrue(np.allclose(np.sum(vectors, axis=0), resultant))
        self.assertLess(vectors[1, 1], 0.0)
        self.assertGreater(vectors[2, 1], 0.0)

    def test_three_phase_resultant_has_constant_magnitude_and_rotates(self) -> None:
        angles = np.linspace(0.0, 2.0 * np.pi, 25)
        values = np.array([three_phase_resultant(theta) for theta in angles])

        self.assertTrue(np.allclose(np.linalg.norm(values, axis=1), 1.5))
        self.assertTrue(np.allclose(values[6], np.array([0.0, 1.5]), atol=1e-12))

    def test_quadrature_components_have_constant_magnitude(self) -> None:
        angles = np.linspace(0.0, 2.0 * np.pi, 25)
        values = np.array([quadrature_components(theta) for theta in angles])

        self.assertTrue(np.allclose(np.linalg.norm(values, axis=1), 1.0))
        self.assertTrue(np.allclose(values[6], np.array([0.0, 1.0]), atol=1e-12))

    def test_clarke_transform_matches_geometric_space_vector(self) -> None:
        currents = phase_currents(np.deg2rad(37.0))
        transformed = clarke_transform(currents)
        geometric = clarke_space_vector(currents)

        self.assertTrue(np.allclose(transformed[:2], geometric, atol=1e-12))
        self.assertAlmostEqual(float(transformed[2]), 0.0, places=12)


if __name__ == "__main__":
    unittest.main()
