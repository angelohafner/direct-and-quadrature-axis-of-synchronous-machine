"""Animate the rotating magnetic field and its Clarke representation."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.patches import Circle, FancyArrowPatch

from rotating_field_model import (
    PHASE_AXES,
    clarke_space_vector,
    clarke_transform,
    phase_currents,
    phase_flux_vectors,
    three_phase_resultant,
)


BACKGROUND = "#f7f8fa"
PANEL = "#ffffff"
INK = "#18212b"
MUTED = "#65717d"
GRID = "#dce2e8"
PHASE_COLORS = ["#e45756", "#3e7cb1", "#3aa76d"]
RESULTANT = "#18212b"
ALPHA_COLOR = "#b45f06"
BETA_COLOR = "#7846a8"
ACCENT = "#0b7285"
VECTOR_PANEL_LIMIT = 1.78
VECTOR_ARROW_WIDTH = 2.4


def representative_angles() -> np.ndarray:
    """Return one cycle of representative angles in 30-degree steps."""
    return np.deg2rad(np.arange(0.0, 360.0, 30.0))


def electrical_angle(elapsed: float, duration: float, revolutions: float) -> float:
    """Map elapsed animation time to a monotonically increasing electrical angle."""
    if duration <= 0.0:
        raise ValueError("duration must be positive")
    return 2.0 * np.pi * revolutions * float(elapsed) / duration


def chapter_for_time(elapsed: float, duration: float) -> str:
    """Return the active teaching chapter for elapsed time."""
    if duration <= 0.0:
        raise ValueError("duration must be positive")
    fraction = float(elapsed) / duration
    if fraction < 0.10:
        return "intro"
    if fraction < 0.42:
        return "three_phase"
    if fraction < 0.62:
        return "quadrature"
    if fraction < 0.84:
        return "clarke"
    return "synthesis"


def opaque_white_bbox(pad: float = 2.0) -> dict[str, object]:
    """Return a borderless opaque white background for labels over geometry."""
    return {
        "facecolor": "white",
        "edgecolor": "none",
        "alpha": 1.0,
        "pad": pad,
    }


def alpha_beta_label_positions() -> dict[str, tuple[float, float]]:
    """Return alpha-beta label positions just outside the resultant circle."""
    return {
        "alpha": (1.66, 0.08),
        "beta": (0.08, 1.66),
    }


def chapter_title(chapter: str) -> str:
    """Return the visible title for a teaching chapter."""
    titles = {
        "intro": "SPATIAL WINDING AXES",
        "three_phase": "THREE PHASES  |  FIXED AXES  |  VECTOR SUM",
        "quadrature": "ONE ROTATING VECTOR  |  TWO ORTHOGONAL COMPONENTS",
        "clarke": "CLARKE  |  SAME VECTOR, NEW COORDINATES",
        "synthesis": r"$abc\;\rightarrow\;\mathrm{Clarke}\;\rightarrow\;\alpha\beta$",
    }
    return titles[chapter]


def chapter_formula(chapter: str) -> str:
    """Return chapter equations with all mathematical quantities in MathText."""
    formulas = {
        "intro": (
            r"$\hat a=(1,0)$    "
            r"$\hat b=(-1/2,\sqrt{3}/2)$    "
            r"$\hat c=(-1/2,-\sqrt{3}/2)$"
        ),
        "three_phase": (
            r"$\vec{\Phi}_s=\vec{\Phi}_a+\vec{\Phi}_b+\vec{\Phi}_c$"
            r"    $i_a+i_b+i_c=0$"
        ),
        "quadrature": (
            r"$\Phi_\alpha=\Phi_m\cos(\omega t)$    "
            r"$\Phi_\beta=\Phi_m\sin(\omega t)$    "
            r"$|\vec{\Phi}_s|=\sqrt{\Phi_\alpha^2+\Phi_\beta^2}=\Phi_m$"
            "\n"
            r"scale-matched tip: $\Phi_{s,\mathrm{peak}}=\frac{3}{2}\Phi_m$"
        ),
        "clarke": (
            "Clarke matrix\n"
            r"$[i_\alpha\;i_\beta\;i_0]^T=\frac{2}{3}$ "
            r"$[\,1\;\;-\frac{1}{2}\;\;-\frac{1}{2}\,]$"
            "\n"
            r"$[\,0\;\;\frac{\sqrt{3}}{2}\;\;-\frac{\sqrt{3}}{2}\,]$"
            "\n"
            r"$[\,\frac{1}{2}\;\;\frac{1}{2}\;\;\frac{1}{2}\,]$ "
            r"$[i_a\;i_b\;i_c]^T$    $i_0=0$"
        ),
        "synthesis": (
            r"$\vec{i}_s=\frac{2}{3}(i_a\hat a+i_b\hat b+i_c\hat c)$"
            r"$=i_\alpha\hat\alpha+i_\beta\hat\beta$"
            "    same rotating tip"
        ),
    }
    return formulas[chapter]


def make_arrow(axis: plt.Axes, color: str, linewidth: float = 2.0, alpha: float = 1.0) -> FancyArrowPatch:
    """Create an arrow patch whose endpoints can be updated frame by frame."""
    arrow = FancyArrowPatch(
        (0.0, 0.0),
        (0.0, 0.0),
        arrowstyle="-|>",
        mutation_scale=13.0,
        linewidth=linewidth,
        color=color,
        alpha=alpha,
        zorder=8,
    )
    axis.add_patch(arrow)
    return arrow


def set_arrow(arrow: FancyArrowPatch, start: np.ndarray, end: np.ndarray) -> None:
    """Move an existing arrow patch to new two-dimensional endpoints."""
    arrow.set_positions(tuple(start), tuple(end))


def configure_spatial_axis(axis: plt.Axes, limit: float = 1.75) -> None:
    axis.set_aspect("equal")
    axis.set_xlim(-limit, limit)
    axis.set_ylim(-limit, limit)
    axis.set_facecolor(PANEL)
    axis.axis("off")


def configure_waveform_axis(axis: plt.Axes) -> None:
    axis.set_facecolor(PANEL)
    axis.set_xlim(0.0, 4.0 * np.pi)
    axis.set_ylim(-1.22, 1.22)
    axis.set_yticks([-1.0, 0.0, 1.0])
    axis.set_yticklabels([r"$-I_m$", "0", r"$I_m$"], color=MUTED, fontsize=8)
    tick_positions = np.linspace(0.0, 4.0 * np.pi, 9)
    tick_labels = [f"{int(value)}°" for value in np.linspace(0.0, 720.0, 9)]
    axis.set_xticks(tick_positions)
    axis.set_xticklabels(tick_labels, color=MUTED, fontsize=8)
    axis.grid(True, color=GRID, linewidth=0.7, alpha=0.75)
    axis.spines[["top", "right", "left", "bottom"]].set_color(GRID)
    axis.tick_params(length=0)
    axis.set_ylabel("balanced phase currents", color=MUTED, fontsize=8)


def create_animation(
    output_path: Path,
    duration: float = 40.0,
    fps: int = 30,
    dpi: int = 100,
    revolutions: float = 2.0,
) -> None:
    """Render the synchronized three-phase and Clarke teaching animation."""
    if duration <= 0.0:
        raise ValueError("duration must be positive")
    if fps <= 0:
        raise ValueError("fps must be positive")
    if revolutions <= 0.0:
        raise ValueError("revolutions must be positive")

    frame_count = max(2, int(round(duration * fps)))
    elapsed_values = np.linspace(0.0, duration, frame_count)
    wave_angles = np.linspace(0.0, 4.0 * np.pi, 600)
    wave_currents = np.array([phase_currents(angle) for angle in wave_angles])

    figure = plt.figure(figsize=(12.8, 7.2), facecolor=BACKGROUND)
    grid_spec = figure.add_gridspec(
        3,
        3,
        height_ratios=[0.92, 1.0, 1.0],
        left=0.035,
        right=0.965,
        top=0.89,
        bottom=0.14,
        hspace=0.36,
        wspace=0.18,
    )
    waveform_axis = figure.add_subplot(grid_spec[0, :])
    abc_axis = figure.add_subplot(grid_spec[1:, 0])
    resultant_axis = figure.add_subplot(grid_spec[1:, 1])
    alpha_beta_axis = figure.add_subplot(grid_spec[1:, 2])

    configure_waveform_axis(waveform_axis)
    configure_spatial_axis(abc_axis, limit=VECTOR_PANEL_LIMIT)
    configure_spatial_axis(resultant_axis, limit=VECTOR_PANEL_LIMIT)
    configure_spatial_axis(alpha_beta_axis, limit=VECTOR_PANEL_LIMIT)

    figure.text(
        0.035,
        0.948,
        "ROTATING MAGNETIC FIELD",
        color=INK,
        fontsize=17,
        weight="bold",
        ha="left",
    )
    chapter_text = figure.text(
        0.965,
        0.948,
        "",
        color=ACCENT,
        fontsize=10,
        weight="bold",
        ha="right",
    )
    waveform_axis.set_title(
        r"$i_a=I_m\cos(\omega t)$   "
        r"$i_b=I_m\cos(\omega t-120^\circ)$   "
        r"$i_c=I_m\cos(\omega t-240^\circ)$",
        loc="left",
        color=INK,
        fontsize=10,
        pad=7,
    )
    abc_axis.set_title("STATOR: THREE FIXED SPATIAL AXES", color=INK, fontsize=10, pad=4)
    resultant_axis.set_title("VECTOR SUM: CONSTANT MAGNITUDE", color=INK, fontsize=10, pad=4)
    alpha_beta_axis.set_title(r"EQUIVALENT STATIONARY $\alpha$-$\beta$ AXES", color=INK, fontsize=10, pad=4)

    phase_lines = []
    phase_labels = []
    phase_marker_plus = []
    phase_marker_minus = []
    for index, axis_vector in enumerate(PHASE_AXES):
        color = PHASE_COLORS[index]
        endpoint = 1.05 * axis_vector
        abc_axis.plot(
            [-endpoint[0], endpoint[0]],
            [-endpoint[1], endpoint[1]],
            color=color,
            linewidth=1.5,
            alpha=0.65,
            zorder=2,
        )
        phase_lines.append(
            abc_axis.plot(
                [0.84 * axis_vector[0], 1.0 * axis_vector[0]],
                [0.84 * axis_vector[1], 1.0 * axis_vector[1]],
                color=color,
                linewidth=4.0,
                alpha=0.45,
                solid_capstyle="round",
                zorder=3,
            )[0]
        )
        label_position = 1.14 * axis_vector
        phase_labels.append(
            abc_axis.text(
                label_position[0],
                label_position[1],
                [r"$a$", r"$b$", r"$c$"][index],
                color=color,
                fontsize=14,
                weight="bold",
                ha="center",
                va="center",
                zorder=9,
            )
        )
        phase_marker_plus.append(
            abc_axis.scatter(
                [0.91 * axis_vector[0]],
                [0.91 * axis_vector[1]],
                s=32,
                facecolor=color,
                edgecolor="white",
                linewidth=0.7,
                zorder=7,
            )
        )
        phase_marker_minus.append(
            abc_axis.scatter(
                [-0.91 * axis_vector[0]],
                [-0.91 * axis_vector[1]],
                s=42,
                marker="x",
                color=color,
                linewidth=1.8,
                zorder=7,
            )
        )

    abc_axis.add_patch(Circle((0.0, 0.0), 1.04, facecolor="#edf1f4", edgecolor=GRID, linewidth=1.2, zorder=0))
    abc_axis.add_patch(Circle((0.0, 0.0), 0.76, facecolor=PANEL, edgecolor=GRID, linewidth=1.0, zorder=1))
    abc_axis.text(0.0, 0.0, "stator\ncenter", color=MUTED, fontsize=7, ha="center", va="center", zorder=4)

    phase_arrows = [make_arrow(abc_axis, color, linewidth=VECTOR_ARROW_WIDTH, alpha=0.92) for color in PHASE_COLORS]
    abc_resultant_arrow = make_arrow(abc_axis, RESULTANT, linewidth=VECTOR_ARROW_WIDTH, alpha=1.0)
    abc_resultant_arrow.set_zorder(10)
    phase_vector_text = abc_axis.text(0.0, -1.22, "", color=INK, fontsize=7.3, ha="center", va="top")
    abc_note = abc_axis.text(0.0, 1.22, "", color=ACCENT, fontsize=7.5, ha="center", va="bottom", weight="bold")

    resultant_axis.add_patch(Circle((0.0, 0.0), 1.5, facecolor="none", edgecolor=ACCENT, linewidth=1.1, linestyle="--", alpha=0.55, zorder=1))
    resultant_axis.plot([-1.62, 1.62], [0.0, 0.0], color=GRID, linewidth=0.8, zorder=0)
    resultant_axis.plot([0.0, 0.0], [-1.62, 1.62], color=GRID, linewidth=0.8, zorder=0)
    resultant_axis.text(1.58, -0.12, r"$x$", color=MUTED, fontsize=8, ha="right")
    resultant_axis.text(0.08, 1.61, r"$y$", color=MUTED, fontsize=8, va="top")
    sum_arrows = [make_arrow(resultant_axis, color, linewidth=VECTOR_ARROW_WIDTH, alpha=0.78) for color in PHASE_COLORS]
    resultant_arrow = make_arrow(resultant_axis, RESULTANT, linewidth=VECTOR_ARROW_WIDTH, alpha=1.0)
    resultant_arrow.set_zorder(10)
    resultant_tip = resultant_axis.scatter([0.0], [0.0], s=34, color=ACCENT, zorder=11)
    resultant_axis.text(-1.68, -1.69, r"$|\vec{\Phi}_s|=\frac{3}{2}\Phi_m$", color=INK, fontsize=9, ha="left")
    resultant_axis.text(1.68, 1.66, r"$\omega_s$", color=ACCENT, fontsize=9, ha="right", va="top", weight="bold")
    resultant_readout = resultant_axis.text(0.0, -1.51, "", color=INK, fontsize=8, ha="center", va="top")

    alpha_beta_axis.plot([-1.62, 1.62], [0.0, 0.0], color=ALPHA_COLOR, linewidth=1.5, alpha=0.75, zorder=1)
    alpha_beta_axis.plot([0.0, 0.0], [-1.62, 1.62], color=BETA_COLOR, linewidth=1.5, alpha=0.75, zorder=1)
    label_positions = alpha_beta_label_positions()
    alpha_beta_axis.text(
        *label_positions["alpha"],
        r"$\alpha$",
        color=ALPHA_COLOR,
        fontsize=12,
        ha="center",
        va="center",
        weight="bold",
        bbox=opaque_white_bbox(2.5),
        zorder=12,
    )
    alpha_beta_axis.text(
        *label_positions["beta"],
        r"$\beta$",
        color=BETA_COLOR,
        fontsize=12,
        ha="center",
        va="center",
        weight="bold",
        bbox=opaque_white_bbox(2.5),
        zorder=12,
    )
    alpha_beta_axis.add_patch(Circle((0.0, 0.0), 1.5, facecolor="none", edgecolor=ACCENT, linewidth=1.1, linestyle="--", alpha=0.55, zorder=1))
    alpha_arrow = make_arrow(alpha_beta_axis, ALPHA_COLOR, linewidth=VECTOR_ARROW_WIDTH, alpha=0.95)
    beta_arrow = make_arrow(alpha_beta_axis, BETA_COLOR, linewidth=VECTOR_ARROW_WIDTH, alpha=0.95)
    alpha_beta_resultant_arrow = make_arrow(alpha_beta_axis, RESULTANT, linewidth=VECTOR_ARROW_WIDTH, alpha=1.0)
    alpha_beta_resultant_arrow.set_zorder(10)
    projection_vertical, = alpha_beta_axis.plot([], [], color=ALPHA_COLOR, linestyle="--", linewidth=1.1, alpha=0.7, zorder=4)
    projection_horizontal, = alpha_beta_axis.plot([], [], color=BETA_COLOR, linestyle="--", linewidth=1.1, alpha=0.7, zorder=4)
    alpha_beta_tip = alpha_beta_axis.scatter([0.0], [0.0], s=34, color=ACCENT, zorder=11)
    alpha_beta_readout = alpha_beta_axis.text(
        0.0,
        -1.53,
        "",
        color=INK,
        fontsize=7.5,
        ha="center",
        va="top",
        bbox=opaque_white_bbox(2.5),
        zorder=12,
    )
    alpha_beta_axis.text(-1.68, 1.64, r"$i_0=0$", color=ACCENT, fontsize=9, ha="left", va="top", weight="bold")

    waveform_lines = [
        waveform_axis.plot(wave_angles, wave_currents[:, index], color=PHASE_COLORS[index], linewidth=1.9, label=[r"$i_a$", r"$i_b$", r"$i_c$"][index])[0]
        for index in range(3)
    ]
    waveform_legend = waveform_axis.legend(
        loc="upper right",
        frameon=True,
        facecolor="white",
        framealpha=1.0,
        edgecolor="none",
        borderpad=0.65,
        ncol=3,
        fontsize=8,
        handlelength=1.8,
    )
    waveform_legend.set_zorder(12)
    waveform_cursor = waveform_axis.axvline(0.0, color=RESULTANT, linewidth=1.4, alpha=0.82, zorder=5)
    waveform_points = [
        waveform_axis.plot([0.0], [0.0], marker="o", markersize=5.2, color=PHASE_COLORS[index], zorder=8)[0]
        for index in range(3)
    ]
    waveform_readout = waveform_axis.text(
        0.01,
        0.08,
        "",
        transform=waveform_axis.transAxes,
        color=INK,
        fontsize=8,
        va="bottom",
        bbox=opaque_white_bbox(3.0),
        zorder=12,
    )

    formula_text = figure.text(0.5, 0.075, "", color=INK, fontsize=10, ha="center", va="center")

    def update(frame: int):
        elapsed = elapsed_values[frame]
        theta = electrical_angle(elapsed, duration, revolutions)
        currents = phase_currents(theta)
        flux_vectors = phase_flux_vectors(theta)
        flux_resultant = three_phase_resultant(theta)
        current_space_vector = clarke_space_vector(currents)
        clarke_values = clarke_transform(currents)
        alpha_beta_vector = 1.5 * current_space_vector
        current_chapter = chapter_for_time(elapsed, duration)

        waveform_cursor.set_xdata([theta, theta])
        for index, point in enumerate(waveform_points):
            point.set_data([theta], [currents[index]])
        waveform_readout.set_text(
            rf"$\omega t={np.rad2deg(theta) % 360.0:05.1f}^\circ$    "
            rf"$[i_a,i_b,i_c]=[{currents[0]:+.2f},{currents[1]:+.2f},{currents[2]:+.2f}]I_m$    "
            r"$\sum i=0$"
        )

        for index, arrow in enumerate(phase_arrows):
            set_arrow(arrow, np.zeros(2), flux_vectors[index])
        set_arrow(abc_resultant_arrow, np.zeros(2), flux_resultant)
        phase_vector_text.set_text(
            rf"$\vec{{\Phi}}_a={currents[0]:+.2f}\hat a$   "
            rf"$\vec{{\Phi}}_b={currents[1]:+.2f}\hat b$   "
            rf"$\vec{{\Phi}}_c={currents[2]:+.2f}\hat c$"
        )
        if abs(np.rad2deg(theta) % 360.0) < 8.0 or abs((np.rad2deg(theta) % 360.0) - 360.0) < 8.0:
            abc_note.set_text(r"$i_a=I_m$    $i_b=-I_m/2$    $i_c=-I_m/2$    negative vectors reverse along b, c")
        else:
            abc_note.set_text(r"scalar balance does not mean spatial vector cancellation")

        first_end = flux_vectors[0]
        second_end = first_end + flux_vectors[1]
        set_arrow(sum_arrows[0], np.zeros(2), first_end)
        set_arrow(sum_arrows[1], first_end, second_end)
        set_arrow(sum_arrows[2], second_end, flux_resultant)
        set_arrow(resultant_arrow, np.zeros(2), flux_resultant)
        resultant_tip.set_offsets([flux_resultant])
        resultant_readout.set_text(rf"$\theta={np.rad2deg(theta) % 360.0:05.1f}^\circ$    $|\vec{{\Phi}}_s|={np.linalg.norm(flux_resultant):.2f}$")

        alpha_end = np.array([alpha_beta_vector[0], 0.0])
        beta_end = np.array([0.0, alpha_beta_vector[1]])
        set_arrow(alpha_arrow, np.zeros(2), alpha_end)
        set_arrow(beta_arrow, np.zeros(2), beta_end)
        set_arrow(alpha_beta_resultant_arrow, np.zeros(2), alpha_beta_vector)
        projection_vertical.set_data([alpha_beta_vector[0], alpha_beta_vector[0]], [0.0, alpha_beta_vector[1]])
        projection_horizontal.set_data([0.0, alpha_beta_vector[0]], [alpha_beta_vector[1], alpha_beta_vector[1]])
        alpha_beta_tip.set_offsets([alpha_beta_vector])
        alpha_beta_readout.set_text(
            rf"$\Phi_\alpha^\star={alpha_beta_vector[0]:+.2f}$    "
            rf"$\Phi_\beta^\star={alpha_beta_vector[1]:+.2f}$"
            + "\n"
            + rf"$i_\alpha={clarke_values[0]:+.2f}$    $i_\beta={clarke_values[1]:+.2f}$"
        )

        chapter_text.set_text(chapter_title(current_chapter))
        formula_text.set_text(chapter_formula(current_chapter))

        return (
            *waveform_lines,
            waveform_cursor,
            *waveform_points,
            waveform_readout,
            *phase_arrows,
            abc_resultant_arrow,
            phase_vector_text,
            abc_note,
            *sum_arrows,
            resultant_arrow,
            resultant_tip,
            resultant_readout,
            alpha_arrow,
            beta_arrow,
            alpha_beta_resultant_arrow,
            projection_vertical,
            projection_horizontal,
            alpha_beta_tip,
            alpha_beta_readout,
            chapter_text,
            formula_text,
        )

    animation = FuncAnimation(
        figure,
        update,
        frames=frame_count,
        interval=1000.0 / fps,
        blit=False,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    animation.save(output_path, writer=FFMpegWriter(fps=fps, bitrate=5000), dpi=dpi)
    plt.close(figure)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/rotating_field_clarke_animation.mp4"))
    parser.add_argument("--duration", type=float, default=40.0)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--dpi", type=int, default=100)
    parser.add_argument("--revolutions", type=float, default=2.0)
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
