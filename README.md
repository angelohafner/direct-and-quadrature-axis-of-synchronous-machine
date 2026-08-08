# Salient Two-Pole Synchronous Machine Animation

Educational Python animation inspired by the visual composition of [Salient Two-Pole Synchronous Electric Machine](https://www.youtube.com/shorts/BIG1pi7Tc2I). It shows the physical cross-section of a salient two-pole machine, stationary stator axes, rotating direct (`d`) and quadrature (`q`) axes, rotor flux, field winding symbols, and current projections.

## Requirements

- Python 3.10+
- `numpy`
- `matplotlib`
- FFmpeg available on `PATH` for MP4 export

Install the Python dependencies:

```powershell
python -m pip install numpy matplotlib
```

## Run

```powershell
python animate_dq_axes.py
```

The default output is `outputs/salient_two_pole_dq_animation.mp4`. Parameters can be changed with `--duration`, `--fps`, `--dpi`, `--revolutions`, and `--output`.

Default rendering settings reproduce the Short format: 20 seconds, 30 fps, five clockwise rotor revolutions, and a vertical 9:16 canvas.

## Scope

This is an original educational reconstruction, not a frame copy. It illustrates machine geometry, coordinate frames, and synchronous rotation; it is not a finite-element or electromagnetic transient simulation.
