# Synchronous Machine Educational Animations

This repository contains two original educational Matplotlib animations for electrical-machines students.

## Rotating magnetic field and Clarke transformation

The new animation explains how balanced sinusoidal currents in three stator windings produce one rotating magnetic-field space vector. It synchronizes:

- three phase currents and their time-domain waveform cursor;
- stator axes `a`, `b`, and `c` separated by 120 electrical degrees;
- signed spatial flux vectors and their geometric sum;
- the constant-magnitude resultant trajectory;
- stationary orthogonal `alpha-beta` projections;
- the Clarke matrix, zero-sequence condition, and final `abc -> Clarke -> alpha-beta` equivalence.

The validated high-quality output is [`outputs/rotating_field_clarke_1080p_60fps.mp4`](outputs/rotating_field_clarke_1080p_60fps.mp4).

| Property | Value |
| --- | ---: |
| Container / codec | MP4 / H.264 |
| Resolution | 1920 x 1080 px |
| Aspect ratio | 16:9 landscape |
| Frame rate | 60 fps |
| Duration | 40 s |
| Electrical rotation | 2 revolutions |

The ideal model uses:

```text
i_a = I_m cos(omega t)
i_b = I_m cos(omega t - 120 deg)
i_c = I_m cos(omega t - 240 deg)

Phi_s = Phi_a + Phi_b + Phi_c
|Phi_s| = 3 Phi_m / 2

[i_alpha, i_beta, i_0]^T = Clarke(a, b, c)
i_0 = 0  for the balanced case
```

Generate it with:

```powershell
python animate_rotating_field_clarke.py
```

The three vector panels use the same `+/-1.78` visual limit, and every vector arrow uses the same line width so their geometric comparison is not distorted by panel scaling or stroke weight.

The high-quality render used for the validated artifact is:

```powershell
python animate_rotating_field_clarke.py --duration 40 --fps 60 --dpi 150 --revolutions 2 --output outputs/rotating_field_clarke_1080p_60fps.mp4
```

Example with custom rendering settings:

```powershell
python animate_rotating_field_clarke.py --duration 20 --fps 30 --dpi 100 --revolutions 1 --output outputs/custom_rotating_field.mp4
```

The renderer is an ideal sinusoidally distributed winding model. It does not calculate winding-slot harmonics, saturation, losses, torque ripple, or finite-element flux density.

## Direct and quadrature axis animation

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

Run all geometry and rotating-field tests:

```powershell
python -m unittest discover -s tests -v
```

Inspect the rotating-field video metadata:

```powershell
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 outputs/rotating_field_clarke_animation.mp4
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
|-- animate_rotating_field_clarke.py
|-- rotating_field_model.py
|-- outputs/
|   |-- rotating_field_clarke_animation.mp4
|   `-- salient_two_pole_dq_animation.mp4
|-- tests/
|   |-- test_animation_helpers.py
|   |-- test_geometry.py
|   `-- test_rotating_field_model.py
|-- docs/superpowers/specs/
|   `-- 2026-08-08-direct-quadrature-axis-animation-design.md
|-- PROJECT_CONTEXT.md
`-- README.md
```

## Scope

This is an original educational reconstruction, not a frame copy. It illustrates machine geometry, coordinate frames, and synchronous rotation; it is not a finite-element or electromagnetic transient simulation.

The diagram is geometric and qualitative. It does not calculate magnetic saturation, winding distribution, torque, induced voltage, losses, or transient electromagnetic behavior.
