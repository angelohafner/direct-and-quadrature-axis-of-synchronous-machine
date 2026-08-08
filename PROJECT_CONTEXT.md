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
