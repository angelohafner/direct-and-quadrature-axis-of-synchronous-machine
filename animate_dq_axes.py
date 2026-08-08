"""Animate a salient two-pole synchronous machine and its d-q axes."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.patches import Circle, Polygon, Wedge


BACKGROUND = "#ffffff"
STATOR = "#b8b8b8"
ROTOR = "#d0d0d0"
EDGE = "#171717"
ALPHA = "#d95b63"
BETA = "#55a0bf"
DIRECT = "#1d1d1d"
QUADRATURE = "#1d1d1d"
CURRENT = "#d47b16"
FLUX = "#7f4a36"


def axis_vectors(angle: float) -> tuple[np.ndarray, np.ndarray]:
    """Return unit vectors for the direct and quadrature rotor axes."""
    direct = np.array([np.cos(angle), np.sin(angle)])
    quadrature = np.array([-np.sin(angle), np.cos(angle)])
    return direct, quadrature


def rotate_points(points: np.ndarray, angle: float) -> np.ndarray:
    """Rotate two-dimensional points counterclockwise about the origin."""
    rotation = np.array(
        [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
    )
    return np.asarray(points) @ rotation.T


def rotor_outline() -> np.ndarray:
    """Return a two-pole salient rotor outline aligned with the d axis."""
    return np.array(
        [
            [-0.92, 0.42],
            [-0.82, 0.56],
            [-0.48, 0.46],
            [-0.48, 0.31],
            [0.48, 0.31],
            [0.48, 0.46],
            [0.82, 0.56],
            [0.92, 0.42],
            [0.92, -0.42],
            [0.82, -0.56],
            [0.48, -0.46],
            [0.48, -0.31],
            [-0.48, -0.31],
            [-0.48, -0.46],
            [-0.82, -0.56],
            [-0.92, -0.42],
        ]
    )


def arrow_endpoint(vector: np.ndarray, length: float) -> tuple[float, float]:
    return float(vector[0] * length), float(vector[1] * length)


def configure_axis(axis: plt.Axes) -> None:
    axis.set_aspect("equal")
    axis.set_xlim(-1.34, 1.34)
    axis.set_ylim(-1.47, 1.47)
    axis.axis("off")


def create_animation(
    output_path: Path,
    duration: float,
    fps: int,
    dpi: int,
    revolutions: float,
) -> None:
    """Render a reference-inspired vertical animation to MP4."""
    frame_count = max(2, int(duration * fps))
    angles = np.linspace(np.deg2rad(48.0), np.deg2rad(48.0) - 2.0 * np.pi * revolutions, frame_count)

    figure, axis = plt.subplots(figsize=(7.2, 12.8), facecolor=BACKGROUND)
    figure.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.08)
    axis.set_facecolor(BACKGROUND)
    configure_axis(axis)

    axis.add_patch(Circle((0.0, 0.0), 1.18, facecolor=STATOR, edgecolor=EDGE, linewidth=2.7, zorder=0))
    axis.add_patch(Circle((0.0, 0.0), 0.88, facecolor=BACKGROUND, edgecolor="none", zorder=1))

    phase_positions = np.deg2rad([90.0, 30.0, -30.0, -90.0, -150.0, 150.0])
    phase_colors = ["#e7332a", "#2384b6", "#aa4e39", "#e7332a", "#2384b6", "#aa4e39"]
    phase_signs = ["×", "×", "×", "·", "·", "·"]
    for slot_angle, color, sign in zip(phase_positions, phase_colors, phase_signs):
        position = 0.93 * np.array([np.cos(slot_angle), np.sin(slot_angle)])
        axis.add_patch(Circle(position, 0.057, facecolor=BACKGROUND, edgecolor="#d8d8d8", linewidth=1.4, zorder=14))
        axis.text(position[0], position[1], sign, color=color, fontsize=18, ha="center", va="center", weight="bold", zorder=15)

    alpha_line, = axis.plot([0.0, 1.42], [0.0, 0.0], color=ALPHA, linewidth=1.7, zorder=4)
    beta_angle = np.deg2rad(120.0)
    beta_line, = axis.plot(
        [0.0, 1.38 * np.cos(beta_angle)],
        [0.0, 1.38 * np.sin(beta_angle)],
        color=BETA,
        linewidth=1.7,
        zorder=4,
    )
    axis.text(1.22, 0.03, r"$a_s$", color=ALPHA, fontsize=18, ha="left", va="center")
    axis.text(1.38 * np.cos(beta_angle), 1.38 * np.sin(beta_angle), r"$b_s$", color=BETA, fontsize=18, ha="center", va="bottom")

    rotor_patch = Polygon(rotor_outline(), closed=True, facecolor=ROTOR, edgecolor=EDGE, linewidth=2.7, zorder=5)
    axis.add_patch(rotor_patch)
    axis.add_patch(Circle((0.0, 0.0), 0.055, facecolor="#777777", edgecolor=EDGE, linewidth=1.2, zorder=10))

    d_line, = axis.plot([], [], color=DIRECT, linewidth=2.0, zorder=9)
    q_line, = axis.plot([], [], color=QUADRATURE, linewidth=1.7, zorder=9)
    flux_line, = axis.plot([], [], color=FLUX, linewidth=2.2, zorder=9)
    current_line, = axis.plot([], [], color=CURRENT, linewidth=2.4, zorder=9)
    current_projection_x, = axis.plot([], [], color=ALPHA, linewidth=1.2, linestyle="--", alpha=0.65, zorder=8)
    current_projection_y, = axis.plot([], [], color=BETA, linewidth=1.2, linestyle="--", alpha=0.65, zorder=8)
    theta_arc, = axis.plot([], [], color="#555555", linewidth=1.2, zorder=9)

    winding_base = np.column_stack([np.linspace(-0.43, 0.43, 7), np.full(7, 0.38)])
    winding_return_base = np.column_stack([np.linspace(-0.43, 0.43, 7), np.full(7, -0.38)])
    winding_dots = axis.scatter([], [], s=82, marker="o", facecolors=BACKGROUND, edgecolors=EDGE, linewidths=1.5, zorder=11)
    winding_cross_circles = axis.scatter([], [], s=82, marker="o", facecolors=BACKGROUND, edgecolors=EDGE, linewidths=1.5, zorder=11)
    winding_dot_symbols = axis.scatter([], [], s=25, marker=".", color=EDGE, zorder=12)
    winding_cross_symbols = axis.scatter([], [], s=48, marker="x", color=EDGE, linewidths=1.6, zorder=12)

    d_label = axis.text(0.0, 0.0, r"$d$", color=DIRECT, fontsize=18, zorder=13)
    q_label = axis.text(0.0, 0.0, r"$q$", color=QUADRATURE, fontsize=18, zorder=13)
    flux_label = axis.text(0.0, 0.0, r"$\lambda_r$", color=FLUX, fontsize=18, zorder=13)
    current_label = axis.text(0.0, 0.0, r"$i_s$", color=CURRENT, fontsize=18, zorder=13)
    theta_label = axis.text(0.0, 0.0, r"$\theta_r$", color="#555555", fontsize=16, zorder=13)

    axis.text(0.0, 1.42, "SALIENT TWO-POLE SYNCHRONOUS MACHINE", ha="center", va="bottom", fontsize=17, weight="bold", color=EDGE)
    axis.text(0.0, -1.38, "stationary a-b frame   •   rotating d-q frame", ha="center", va="top", fontsize=13, color="#555555")

    def update(frame: int):
        angle = angles[frame]
        direct, quadrature = axis_vectors(angle)
        rotor_patch.set_xy(rotate_points(rotor_outline(), angle))

        d_end = np.array(arrow_endpoint(direct, 1.22))
        q_end = np.array(arrow_endpoint(quadrature, 1.22))
        flux_end = direct * 0.92
        current_angle = angle + np.deg2rad(63.0)
        current_end = 0.95 * np.array([np.cos(current_angle), np.sin(current_angle)])

        d_line.set_data([-d_end[0], d_end[0]], [-d_end[1], d_end[1]])
        q_line.set_data([-q_end[0], q_end[0]], [-q_end[1], q_end[1]])
        flux_line.set_data([0.0, flux_end[0]], [0.0, flux_end[1]])
        current_line.set_data([0.0, current_end[0]], [0.0, current_end[1]])
        current_projection_x.set_data([current_end[0], current_end[0]], [0.0, current_end[1]])
        current_projection_y.set_data([0.0, current_end[0]], [current_end[1], current_end[1]])

        signed_angle = np.arctan2(direct[1], direct[0])
        arc_angles = np.linspace(0.0, signed_angle, 60)
        theta_arc.set_data(0.23 * np.cos(arc_angles), 0.23 * np.sin(arc_angles))

        dots = rotate_points(winding_base, angle)
        crosses = rotate_points(winding_return_base, angle)
        winding_dots.set_offsets(dots)
        winding_dot_symbols.set_offsets(dots)
        winding_cross_circles.set_offsets(crosses)
        winding_cross_symbols.set_offsets(crosses)

        d_label.set_position(d_end * 1.03)
        q_label.set_position(q_end * 1.03)
        flux_label.set_position(flux_end * 0.82 + quadrature * 0.06)
        current_label.set_position(current_end * 1.03)
        theta_mid = signed_angle / 2.0
        theta_label.set_position((0.3 * np.cos(theta_mid), 0.3 * np.sin(theta_mid)))
        return (
            rotor_patch,
            d_line,
            q_line,
            flux_line,
            current_line,
            current_projection_x,
            current_projection_y,
            theta_arc,
            winding_dots,
            winding_dot_symbols,
            winding_cross_circles,
            winding_cross_symbols,
            d_label,
            q_label,
            flux_label,
            current_label,
            theta_label,
        )

    animation = FuncAnimation(
        figure,
        update,
        frames=frame_count,
        interval=1000.0 / fps,
        blit=True,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    animation.save(output_path, writer=FFMpegWriter(fps=fps, bitrate=4500), dpi=dpi)
    plt.close(figure)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/salient_two_pole_dq_animation.mp4"))
    parser.add_argument("--duration", type=float, default=20.0)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--dpi", type=int, default=100)
    parser.add_argument("--revolutions", type=float, default=5.0)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    create_animation(
        arguments.output,
        arguments.duration,
        arguments.fps,
        arguments.dpi,
        arguments.revolutions,
    )
    print(f"Animation saved to {arguments.output.resolve()}")
