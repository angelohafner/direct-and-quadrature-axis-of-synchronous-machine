# Rotating Magnetic Field and Clarke Transformation Animation

## Objective

Extend the existing synchronous-machine visualization project with a new educational MP4 that explains how three spatially displaced sinusoidal windings produce one rotating magnetic-field space vector, and how the same physical vector is represented by two stationary orthogonal components through the Clarke transformation.

The existing direct/quadrature-axis MP4 remains unchanged. The new animation is an additional, self-contained deliverable.

## Audience and presentation constraints

- Audience: electrical-engineering students studying electrical machines, rotating magnetic fields, and reference-frame transformations.
- All visible labels and explanatory text are in English.
- Mathematical notation, diagrams, vectors, waveforms, projections, and motion carry the explanation.
- Explanatory prose is short and limited to necessary captions or transition labels.
- The animation is a rigorous geometric teaching aid, not a finite-element or electromagnetic-transient simulation.

## Recommended visual architecture

Use a 16:9 horizontal Matplotlib/FuncAnimation composition with a persistent synchronized layout:

1. A top waveform strip plots `i_a`, `i_b`, and `i_c` against electrical angle. A moving cursor marks the current instant and a compact readout shows `omega t`, the three current values, and `i_a + i_b + i_c = 0`.
2. The lower area contains three persistent panels:
   - left: the three-phase stator cross-section and spatial phase axes;
   - center: geometric vector addition and the rotating resultant trace;
   - right: the stationary orthogonal `alpha-beta` representation and component projections.
3. Chapter overlays selectively emphasize the active concept without destroying the common spatial and temporal context.

The default video is approximately 35--40 seconds, with readable geometry and synchronized motion at a practical render resolution. The script accepts duration, frame rate, DPI, revolution count, and output path arguments.

## Educational sequence

### Chapter 1: Three spatial phase axes

Show a top-view stator cross-section with magnetic axes `a`, `b`, and `c` separated by 120 electrical degrees. Each phase is a fixed spatial axis. Winding polarity markers and color-coded labels make the axes distinct.

The phase quantities are:

\[
i_a = I_m\cos(\omega t),\qquad
i_b = I_m\cos(\omega t-120^\circ),\qquad
i_c = I_m\cos(\omega t-240^\circ).
\]

### Chapter 2: Instantaneous spatial flux vectors

For each phase, draw a vector aligned with its own fixed winding axis:

\[
\vec{\Phi}_a = \Phi_m\cos(\omega t)\,\hat a,
\quad
\vec{\Phi}_b = \Phi_m\cos(\omega t-120^\circ)\,\hat b,
\quad
\vec{\Phi}_c = \Phi_m\cos(\omega t-240^\circ)\,\hat c.
\]

The vector directions remain tied to the winding axes; only their signed magnitudes change. Negative scalar values reverse the corresponding spatial vector along that axis.

At representative electrical angles 0, 30, 60, 90, 120 degrees, and continuing through the cycle, update the waveform cursor, instantaneous values, three spatial vectors, and resultant simultaneously.

At 0 degrees, explicitly display:

\[
i_a=I_m,\qquad i_b=-\frac{I_m}{2},\qquad i_c=-\frac{I_m}{2}.
\]

The negative `b` and `c` contributions are drawn reversed along their axes so that their vector contributions reinforce the `a` direction. This visually separates scalar cancellation from vector cancellation.

### Chapter 3: Resultant rotating field

Compute and draw:

\[
\vec{\Phi}_s = \vec{\Phi}_a+\vec{\Phi}_b+\vec{\Phi}_c.
\]

For ideal sinusoidal windings and balanced currents, the geometric sum is:

\[
\vec{\Phi}_s = \frac{3}{2}\Phi_m
\begin{bmatrix}\cos(\omega t)\\\sin(\omega t)\end{bmatrix},
\qquad
|\vec{\Phi}_s|=\frac{3}{2}\Phi_m.
\]

The central panel shows the head-to-tail or origin-based vector addition, a circular trace of the resultant tip, and the synchronous angular velocity label `omega_s`. The field magnitude remains constant while the direction advances continuously.

### Chapter 4: Equivalent two-axis system

Show fixed orthogonal axes `alpha` and `beta` separated by 90 degrees, representing fictitious stationary windings. First show the normalized teaching pair requested for the geometry:

\[
\Phi_\alpha=\Phi_m\cos(\omega t),\qquad
\Phi_\beta=\Phi_m\sin(\omega t).
\]

Draw:

\[
\vec{\Phi}_s=\Phi_\alpha\hat\alpha+\Phi_\beta\hat\beta,
\qquad
|\vec{\Phi}_s|=\sqrt{\Phi_\alpha^2+\Phi_\beta^2}=\Phi_m,
\qquad
\theta=\omega t.
\]

The component arrows and dashed projections update with the same time cursor as the three-phase panel. The visual message is that a rotating vector is resolved into two stationary orthogonal components.

To keep the physical resultant identical to the three-phase sum, the animation also shows the scale-matched form with `Phi_s,peak = 3 Phi_m / 2`:

\[
\Phi_\alpha^{\star}=\Phi_{s,\mathrm{peak}}\cos(\omega t),\qquad
\Phi_\beta^{\star}=\Phi_{s,\mathrm{peak}}\sin(\omega t).
\]

The normalized pair has magnitude `Phi_m`; the scale-matched pair has magnitude `3 Phi_m / 2` and shares the exact same tip as the three-phase resultant. Both labels appear briefly so the normalization choice is explicit rather than hidden.

### Chapter 5: Clarke transformation

Introduce the stationary orthogonal coordinate change with:

\[
\begin{bmatrix}i_\alpha\\i_\beta\\i_0\end{bmatrix}
=\frac{2}{3}
\begin{bmatrix}
1 & -\frac12 & -\frac12\\
0 & \frac{\sqrt3}{2} & -\frac{\sqrt3}{2}\\
\frac12 & \frac12 & \frac12
\end{bmatrix}
\begin{bmatrix}i_a\\i_b\\i_c\end{bmatrix}.
\]

For the balanced case:

\[
i_a+i_b+i_c=0\quad\Longrightarrow\quad i_0=0.
\]

Show the phase unit vectors:

\[
\hat a=(1,0),\quad
\hat b=\left(-\frac12,\frac{\sqrt3}{2}\right),\quad
\hat c=\left(-\frac12,-\frac{\sqrt3}{2}\right).
\]

Animate the space-vector construction:

\[
\vec i_s=\frac23\left(i_a\hat a+i_b\hat b+i_c\hat c\right)
=i_\alpha\hat\alpha+i_\beta\hat\beta.
\]

The transformation is shown as a change of coordinates describing the same resultant, not as the physical cause of the rotating field. The three-phase vector and the alpha-beta vector share the same origin, tip, angle, and circular trajectory.

## Geometry and sign conventions

- The stationary plane uses mathematical positive rotation counterclockwise.
- Phase axes are fixed at 0, +120, and +240 electrical degrees.
- `alpha` is fixed at 0 degrees and `beta` at +90 degrees.
- Currents and flux magnitudes are normalized for visualization.
- The current space vector uses the 2/3 Clarke scaling.
- The ideal three-phase flux resultant uses the explicit 3/2 factor.
- The animation must never draw the three phase contributions collinearly.

## Software structure

- Add `animate_rotating_field_clarke.py` for the new renderer and its reusable geometry/calculation helpers.
- Extend or add tests under `tests/` for phase-axis geometry, balanced currents, spatial-vector summation, constant resultant magnitude, quadrature components, and Clarke projections.
- Keep `animate_dq_axes.py` and its output backward compatible.
- Update `README.md` and `PROJECT_CONTEXT.md` with the new command, output filename, equations, validation procedure, and known normalization limits.

## Validation strategy

Automated tests must verify:

- phase-axis unit vectors have the intended 120-degree separations;
- the balanced current sum is zero over representative angles;
- the spatial sum at 0 degrees points along phase `a` with magnitude 3/2 in normalized phase-flux units;
- the three-phase resultant magnitude is constant over one electrical cycle;
- the alpha-beta quadrature pair has constant magnitude;
- the implemented Clarke matrix equals the geometric space-vector projections;
- the zero-sequence component is zero for the balanced case.

Render validation must verify:

- the MP4 exists and is non-empty;
- the encoded video has the requested landscape dimensions and frame rate;
- representative frames show the waveform cursor, three spatial vectors, resultant trace, alpha-beta projections, and final equivalence scene;
- all visible text is in English and mathematical signs/directions are legible.

## Out of scope

The animation does not model winding-slot harmonics, distributed winding factors, saturation, losses, torque ripple, spatial harmonics, transient imbalance, or finite-element field density. It represents the ideal sinusoidally distributed balanced three-phase system requested for instruction.
