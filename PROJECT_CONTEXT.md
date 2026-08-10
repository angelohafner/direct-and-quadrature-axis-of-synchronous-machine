# Project Context

## Goal

Create a reproducible Matplotlib/FuncAnimation reconstruction of the supplied salient two-pole synchronous-machine Short, emphasizing the physical rotor/stator geometry and the relationship between stationary and rotating reference axes.

## Current implementation

`animate_dq_axes.py` builds all visual elements from Matplotlib primitives. No external image assets are required. The animation includes:

- stationary stator ring and six phase-terminal markers;
- rotating two-pole salient rotor;
- rotor field winding represented by dot and cross symbols;
- stationary `a_s` and `b_s` axes;
- rotating orthogonal `d` and `q` axes;
- rotor flux `lambda_r`, current vector `i_s`, electrical angle, and projections.

The rotor angle is generated from a linear sequence. A positive mathematical rotation is counterclockwise, so the animation subtracts the requested number of revolutions to obtain clockwise motion.

## Geometry conventions

- The direct axis is aligned with the salient-pole magnetic axis.
- The quadrature axis is 90 electrical degrees ahead of the direct axis in the mathematical coordinate definition.
- All plotted quantities are normalized geometric values; they are not SI or per-unit electrical results.
- The rotor is fixed as a two-pole model.

## Commands

Install dependencies:

```powershell
python -m pip install numpy matplotlib
```

Generate the default MP4:

```powershell
python animate_dq_axes.py
```

Run tests:

```powershell
python -m unittest discover -s tests -v
```

## Validated artifact

`outputs/salient_two_pole_dq_animation.mp4` was validated as H.264, 720 x 1280 pixels, 30 fps, and 20 seconds. The geometry tests verify rigid rotor rotation and orthogonality of the `d/q` axes.

## Known limits

This project is an educational visualization. It does not model winding factors, magnetic saturation, flux-density distribution, torque, losses, induced voltage, or electromagnetic transients. Similarity to the reference concerns composition and motion; the graphics are an original reconstruction.

## Repository state

The canonical public repository is:

https://github.com/angelohafner/direct-and-quadrature-axis-of-synchronous-machine

## Rotating-field and Clarke animation

The repository now also contains `animate_rotating_field_clarke.py`, a synchronized 16:9 educational MP4 renderer. It preserves the existing salient-machine `d/q` animation and adds a separate model for balanced three-phase rotating fields.

### Current implementation

- `rotating_field_model.py` contains the pure NumPy model for phase currents, phase-axis flux vectors, the ideal `3/2` three-phase resultant, quadrature components, the Clarke matrix, and the geometric alpha-beta space vector.
- `animate_rotating_field_clarke.py` synchronizes a waveform strip, a top-view stator cross-section, a vector-sum panel, and an alpha-beta projection panel from one electrical angle.
- The animation chapters cover fixed `a/b/c` axes, signed flux-vector addition, constant-magnitude rotation, stationary orthogonal components, Clarke geometry, and the final `abc -> Clarke -> alpha-beta` synthesis.
- All visible animation labels are in English and all equations are represented with Matplotlib mathtext or explicit mathematical text.
- Geometry-overlaid labels use opaque white backgrounds and the alpha-beta labels are offset beyond the resultant circle so traces remain legible.
- The three vector panels share the `+/-1.78` spatial scale and all vector arrows share one line width, preserving visual comparability across the stator, vector-sum, and alpha-beta views.

### Geometry and equations

The fixed phase axes are:

```text
a = (1, 0)
b = (-1/2, sqrt(3)/2)
c = (-1/2, -sqrt(3)/2)
```

The balanced currents are `cos(theta)`, `cos(theta - 120 deg)`, and `cos(theta - 240 deg)`. Each current scales a vector on its own fixed phase axis. Their sum has magnitude `3/2` in normalized phase-flux units and rotates at the electrical angular velocity.

The Clarke implementation uses the `2/3` matrix from the specification. For the balanced system, `i_a + i_b + i_c = 0`, so the zero-sequence component is `i_0 = 0`. The alpha-beta panel uses a scale-matched flux vector so that the three-phase and orthogonal descriptions share the same physical tip; the normalized quadrature pair is also shown in the chapter formula.

### Validated artifacts

The current high-quality artifact is `outputs/rotating_field_clarke_1080p_60fps.mp4`, rendered with:

- H.264 in MP4;
- 1920 x 1080 pixels;
- 60 fps;
- 40 seconds;
- two electrical revolutions;
- 2,400 frames;
- non-empty output size of 18,899,035 bytes at the last validation.

The earlier preview artifact `outputs/rotating_field_clarke_animation.mp4` was rendered with:

- H.264 in MP4;
- 1280 x 720 pixels;
- 30 fps;
- 40 seconds;
- two electrical revolutions;
- non-empty output size of 8,544,140 bytes at the last validation.

Validation commands:

```powershell
python -m unittest discover -s tests -v
python animate_rotating_field_clarke.py --duration 40 --fps 60 --dpi 150 --revolutions 2 --output outputs/rotating_field_clarke_1080p_60fps.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name,nb_frames -show_entries format=duration,size -of default=noprint_wrappers=1 outputs/rotating_field_clarke_1080p_60fps.mp4
python animate_rotating_field_clarke.py --duration 40 --fps 30 --dpi 100 --revolutions 2 --output outputs/rotating_field_clarke_animation.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 outputs/rotating_field_clarke_animation.mp4
```

Representative frames at 0, 8, 16, 24, 32, and 38 seconds were inspected. The final animation is an ideal educational model; it does not include slot harmonics, winding factors, saturation, finite-element field density, losses, torque ripple, or transient imbalance.
