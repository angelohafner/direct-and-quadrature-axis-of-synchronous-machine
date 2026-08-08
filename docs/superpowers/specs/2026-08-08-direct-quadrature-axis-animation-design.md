# Direct and Quadrature Axis Animation

## Objective

Create a Python animation with Matplotlib/FuncAnimation that explains the direct (`d`) and quadrature (`q`) axes of a synchronous machine.

## Approved design

- Show a stationary three-phase reference frame (`a`, `b`, `c`).
- Animate a rotor rotating at synchronous speed.
- Align the `d` axis with the rotor magnetic axis.
- Draw the `q` axis 90 electrical degrees from the `d` axis.
- Show rotating phasor/vector indicators and the electrical angle `theta`.
- Use a 16:9 technical visual style with English labels.
- Export an MP4 using FFmpeg when available.

## Reference correction

Visual inspection of the supplied Short showed that the central subject is a physical salient two-pole synchronous-machine cross-section rather than a generic phasor diagram. The revised implementation therefore uses a vertical 9:16 canvas, stationary stator ring and phase markers, rotating salient rotor, field-winding dot/cross symbols, stationary `a_s/b_s` axes, rotating `d/q` axes, rotor flux, current vector, and projected components.

## Implementation boundary

The animation is an educational visualization, not a full electromagnetic simulation. The rotor angle, synchronous speed, pole count, and output settings will be configurable. The phase axes are stationary while the rotor axes rotate.

## Validation

- Run the Python script successfully.
- Confirm that the output MP4 exists and is non-empty.
- Render a representative PNG frame for visual inspection.
