# Direct and Quadrature Axis of a Synchronous Machine

Educational Python animation showing the stationary three-phase axes and the rotating direct (`d`) and quadrature (`q`) axes of a synchronous machine.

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

The default output is `outputs/dq_axes_synchronous_machine.mp4`. Parameters can be changed with `--duration`, `--fps`, `--dpi`, and `--output`.

## Scope

This is an educational geometric visualization. It illustrates the coordinate transformation and synchronous rotation; it is not a finite-element or electromagnetic transient simulation.
