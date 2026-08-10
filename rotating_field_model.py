"""Pure mathematical model for a balanced three-phase rotating field."""

from __future__ import annotations

import numpy as np


PHASE_AXES = np.array(
    [
        [1.0, 0.0],
        [-0.5, np.sqrt(3.0) / 2.0],
        [-0.5, -np.sqrt(3.0) / 2.0],
    ],
    dtype=float,
)
ALPHA_AXIS = np.array([1.0, 0.0], dtype=float)
BETA_AXIS = np.array([0.0, 1.0], dtype=float)


def phase_currents(theta: float, amplitude: float = 1.0) -> np.ndarray:
    """Return balanced phase currents in a, b, c order."""
    phase_angles = np.array(
        [theta, theta - 2.0 * np.pi / 3.0, theta - 4.0 * np.pi / 3.0],
        dtype=float,
    )
    return amplitude * np.cos(phase_angles)


def phase_flux_vectors(theta: float, phase_amplitude: float = 1.0) -> np.ndarray:
    """Return the three signed spatial flux vectors in a, b, c order."""
    currents = phase_currents(theta, amplitude=phase_amplitude)
    return currents[:, np.newaxis] * PHASE_AXES


def three_phase_resultant(theta: float, phase_amplitude: float = 1.0) -> np.ndarray:
    """Return the geometric sum of the three phase flux vectors."""
    return np.sum(phase_flux_vectors(theta, phase_amplitude), axis=0)


def quadrature_components(theta: float, amplitude: float = 1.0) -> np.ndarray:
    """Return stationary alpha and beta components in temporal quadrature."""
    return amplitude * np.array([np.cos(theta), np.sin(theta)], dtype=float)


def clarke_transform(currents: np.ndarray) -> np.ndarray:
    """Return alpha, beta, and zero-sequence components for three currents."""
    values = np.asarray(currents, dtype=float)
    if values.shape != (3,):
        raise ValueError("currents must contain exactly three phase values")

    matrix = np.array(
        [
            [1.0, -0.5, -0.5],
            [0.0, np.sqrt(3.0) / 2.0, -np.sqrt(3.0) / 2.0],
            [0.5, 0.5, 0.5],
        ],
        dtype=float,
    )
    return (2.0 / 3.0) * matrix @ values


def clarke_space_vector(currents: np.ndarray) -> np.ndarray:
    """Return the stationary alpha-beta space vector from phase currents."""
    values = np.asarray(currents, dtype=float)
    if values.shape != (3,):
        raise ValueError("currents must contain exactly three phase values")
    return (2.0 / 3.0) * np.sum(values[:, np.newaxis] * PHASE_AXES, axis=0)
