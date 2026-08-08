# Salient Two-Pole Synchronous Machine Animation

Educational Python animation inspired by the visual composition of [Salient Two-Pole Synchronous Electric Machine](https://www.youtube.com/shorts/BIG1pi7Tc2I). It shows the physical cross-section of a salient two-pole machine, stationary stator axes, rotating direct (`d`) and quadrature (`q`) axes, rotor flux, field winding symbols, and current projections.

Repository: [github.com/angelohafner/direct-and-quadrature-axis-of-synchronous-machine](https://github.com/angelohafner/direct-and-quadrature-axis-of-synchronous-machine)

## Generated animation

The validated MP4 is stored at [`outputs/salient_two_pole_dq_animation.mp4`](outputs/salient_two_pole_dq_animation.mp4).

| Property | Value |
| --- | ---: |
| Container / codec | MP4 / H.264 |
| Resolution | 720 x 1280 px |
| Aspect ratio | 9:16 vertical |
| Frame rate | 30 fps |
| Duration | 20 s |
| Rotor motion | 5 clockwise revolutions |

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

Example with custom settings:

```powershell
python animate_dq_axes.py --duration 10 --fps 30 --dpi 100 --revolutions 2.5 --output outputs/custom_animation.mp4
```

## Test and validate

Run the geometry tests:

```powershell
python -m unittest discover -s tests -v
```

Inspect the encoded video when FFprobe is available:

```powershell
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 outputs/salient_two_pole_dq_animation.mp4
```

The tests verify that the `d` and `q` axes remain orthogonal unit vectors and that the salient rotor rotates rigidly with the direct axis.

## Project structure

```text
.
|-- animate_dq_axes.py
|-- outputs/
|   `-- salient_two_pole_dq_animation.mp4
|-- tests/
|   `-- test_geometry.py
|-- docs/superpowers/specs/
|   `-- 2026-08-08-direct-quadrature-axis-animation-design.md
|-- PROJECT_CONTEXT.md
`-- README.md
```

## Scope

This is an original educational reconstruction, not a frame copy. It illustrates machine geometry, coordinate frames, and synchronous rotation; it is not a finite-element or electromagnetic transient simulation.

The diagram is geometric and qualitative. It does not calculate magnetic saturation, winding distribution, torque, induced voltage, losses, or transient electromagnetic behavior.
