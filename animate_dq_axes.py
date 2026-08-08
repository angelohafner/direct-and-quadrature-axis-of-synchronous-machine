"""Animate the direct and quadrature axes of a synchronous machine."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation, PillowWriter


def create_animation(output_path: Path, duration: float, fps: int, dpi: int) -> None:
    """Create and save the educational dq-axis animation."""
    frame_count = int(duration * fps)
    time = np.linspace(0.0, duration, frame_count, endpoint=False)
    electrical_frequency = 1.0
    angles = 2.0 * np.pi * electrical_frequency * time

    figure, axis = plt.subplots(figsize=(12.8, 7.2), facecolor="#08111f")
    axis.set_facecolor("#08111f")
    axis.set_aspect("equal")
    axis.set_xlim(-1.35, 1.35)
    axis.set_ylim(-1.35, 1.35)
    axis.axis("off")

    phase_angles = np.deg2rad([0.0, 120.0, 240.0])
    phase_colors = ["#ff6b6b", "#51cf66", "#4dabf7"]
    phase_labels = ["a-axis", "b-axis", "c-axis"]
    for phase_angle, color, label in zip(phase_angles, phase_colors, phase_labels):
        axis.arrow(
            0.0,
            0.0,
            1.05 * np.cos(phase_angle),
            1.05 * np.sin(phase_angle),
            width=0.006,
            head_width=0.055,
            head_length=0.08,
            color=color,
            alpha=0.75,
            length_includes_head=True,
        )
        axis.text(
            1.16 * np.cos(phase_angle),
            1.16 * np.sin(phase_angle),
            label,
            color=color,
            fontsize=13,
            ha="center",
            va="center",
        )

    rotor = plt.Circle((0.0, 0.0), 0.48, fill=False, linewidth=3.0, color="#dbe4f0")
    rotor_core = plt.Circle((0.0, 0.0), 0.08, color="#dbe4f0")
    axis.add_patch(rotor)
    axis.add_patch(rotor_core)

    d_line, = axis.plot([], [], color="#ffd43b", linewidth=4.0, label="d-axis (direct)")
    q_line, = axis.plot([], [], color="#da77f2", linewidth=4.0, label="q-axis (quadrature)")
    rotor_bar, = axis.plot([], [], color="#f8f9fa", linewidth=8.0, solid_capstyle="round")
    emf_vector, = axis.plot([], [], color="#20c997", linewidth=3.0, linestyle="--", label="rotating vector")
    theta_arc, = axis.plot([], [], color="#adb5bd", linewidth=1.8)
    theta_text = axis.text(0.0, -1.22, "", color="#adb5bd", fontsize=13, ha="center")
    title = axis.text(0.0, 1.25, "SYNCHRONOUS MACHINE — d-q REFERENCE FRAME", color="#f8f9fa", fontsize=18, ha="center", weight="bold")
    subtitle = axis.text(0.0, 1.10, "Rotor axes rotate synchronously with the electrical field", color="#adb5bd", fontsize=11, ha="center")
    axis.legend(loc="lower left", bbox_to_anchor=(-0.02, -0.02), frameon=False, labelcolor="#f8f9fa", fontsize=10)

    def update(frame: int):
        angle = angles[frame]
        q_angle = angle + np.pi / 2.0
        d_line.set_data([0.0, 0.95 * np.cos(angle)], [0.0, 0.95 * np.sin(angle)])
        q_line.set_data([0.0, 0.95 * np.cos(q_angle)], [0.0, 0.95 * np.sin(q_angle)])
        rotor_bar.set_data([0.48 * np.cos(angle), -0.48 * np.cos(angle)], [0.48 * np.sin(angle), -0.48 * np.sin(angle)])
        emf_vector.set_data([0.0, 0.82 * np.cos(q_angle)], [0.0, 0.82 * np.sin(q_angle)])
        arc_angles = np.linspace(0.0, angle, 80)
        theta_arc.set_data(0.22 * np.cos(arc_angles), 0.22 * np.sin(arc_angles))
        theta_degrees = np.degrees(angle) % 360.0
        theta_text.set_text(f"θ = {theta_degrees:05.1f}° electrical")
        return d_line, q_line, rotor_bar, emf_vector, theta_arc, theta_text

    animation = FuncAnimation(figure, update, frames=frame_count, interval=1000.0 / fps, blit=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        animation.save(output_path, writer=FFMpegWriter(fps=fps, bitrate=3000), dpi=dpi)
    except (FileNotFoundError, RuntimeError):
        fallback_path = output_path.with_suffix(".gif")
        animation.save(fallback_path, writer=PillowWriter(fps=fps), dpi=dpi)
        raise RuntimeError(f"FFmpeg was not available. GIF fallback created at {fallback_path}")
    finally:
        plt.close(figure)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/dq_axes_synchronous_machine.mp4"))
    parser.add_argument("--duration", type=float, default=8.0)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--dpi", type=int, default=120)
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    create_animation(arguments.output, arguments.duration, arguments.fps, arguments.dpi)
    print(f"Animation saved to {arguments.output.resolve()}")
