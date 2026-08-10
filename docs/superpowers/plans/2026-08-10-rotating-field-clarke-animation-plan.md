# Rotating Field Clarke Animation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a synchronized 16:9 educational MP4 showing three-phase spatial windings, the rotating magnetic-field resultant, the equivalent alpha-beta system, and the geometric meaning of the Clarke transformation.

**Architecture:** Keep the existing `animate_dq_axes.py` renderer and MP4 unchanged. Put all new electrical equations and vector geometry in a small pure NumPy module, then let a dedicated Matplotlib renderer consume those functions to update the waveform, stator, vector-sum, and alpha-beta panels from one shared electrical-angle value.

**Tech Stack:** Python 3.10+, NumPy, Matplotlib `FuncAnimation`, FFmpeg, `unittest`.

## Global Constraints

- All visible animation labels and explanatory text must be in English.
- Phase axes must remain spatially separated by 120 electrical degrees and must never be drawn collinearly.
- The alpha-beta axes must remain stationary and orthogonal at 90 degrees.
- The animation must use one shared electrical angle for waveform cursor, phase vectors, resultant, and alpha-beta projections.
- The ideal three-phase resultant must use the explicit `3/2` amplitude factor.
- The Clarke transform must use the `2/3` matrix and must show `i_0 = 0` for the balanced case.
- Existing `animate_dq_axes.py`, its tests, and `outputs/salient_two_pole_dq_animation.mp4` must remain backward compatible.
- Code identifiers, filenames, and comments must use English ASCII names.

## File map

- Create: `rotating_field_model.py` — pure vector geometry, balanced currents, flux sum, quadrature components, and Clarke transform.
- Create: `animate_rotating_field_clarke.py` — 16:9 Matplotlib/FuncAnimation renderer and CLI.
- Create: `tests/test_rotating_field_model.py` — numerical tests for the electrical model.
- Create: `tests/test_animation_helpers.py` — deterministic tests for chapter timing and shared-angle sampling helpers.
- Create: `outputs/rotating_field_clarke_animation.mp4` — generated educational video.
- Modify: `README.md` — commands, output properties, equations, and validation instructions.
- Modify: `PROJECT_CONTEXT.md` — new animation scope, model conventions, validation evidence, and limits.

---

### Task 1: Build and test the pure rotating-field model

**Files:**
- Create: `tests/test_rotating_field_model.py`
- Create: `rotating_field_model.py`

**Interfaces:**
- Produces `PHASE_AXES: np.ndarray` with shape `(3, 2)`, `ALPHA_AXIS: np.ndarray`, and `BETA_AXIS: np.ndarray`.
- Produces `phase_currents(theta: float, amplitude: float = 1.0) -> np.ndarray`.
- Produces `phase_flux_vectors(theta: float, phase_amplitude: float = 1.0) -> np.ndarray` with shape `(3, 2)`.
- Produces `three_phase_resultant(theta: float, phase_amplitude: float = 1.0) -> np.ndarray`.
- Produces `quadrature_components(theta: float, amplitude: float = 1.0) -> np.ndarray` with `[alpha, beta]` order.
- Produces `clarke_transform(currents: np.ndarray) -> np.ndarray` with `[alpha, beta, zero]` order.
- Produces `clarke_space_vector(currents: np.ndarray) -> np.ndarray`.

- [ ] **Step 1: Write the failing geometry and balance tests**

```python
def test_phase_axes_are_unit_vectors_separated_by_120_degrees():
    axes = PHASE_AXES
    assert np.allclose(np.linalg.norm(axes, axis=1), 1.0)
    assert np.isclose(np.dot(axes[0], axes[1]), -0.5)
    assert np.isclose(np.dot(axes[1], axes[2]), -0.5)

def test_balanced_currents_sum_to_zero():
    for theta in np.linspace(0.0, 2.0 * np.pi, 13):
        assert np.isclose(np.sum(phase_currents(theta)), 0.0, atol=1e-12)

def test_zero_degree_flux_vectors_reinforce_phase_a():
    vectors = phase_flux_vectors(0.0)
    resultant = three_phase_resultant(0.0)
    assert np.allclose(resultant, np.array([1.5, 0.0]))
    assert np.allclose(np.sum(vectors, axis=0), resultant)
    assert vectors[1, 1] < 0.0
    assert vectors[2, 1] > 0.0

def test_three_phase_resultant_has_constant_magnitude_and_rotates():
    values = np.array([three_phase_resultant(theta) for theta in np.linspace(0.0, 2.0 * np.pi, 25)])
    assert np.allclose(np.linalg.norm(values, axis=1), 1.5)
    assert np.allclose(values[6], np.array([0.0, 1.5]), atol=1e-12)
```

- [ ] **Step 2: Run the focused tests to verify the missing-model failure**

Run:

```powershell
python -m unittest tests.test_rotating_field_model -v
```

Expected: import failure because `rotating_field_model.py` and its functions do not exist yet.

- [ ] **Step 3: Implement the minimal model**

Use fixed axes:

```python
PHASE_AXES = np.array(
    [
        [1.0, 0.0],
        [-0.5, np.sqrt(3.0) / 2.0],
        [-0.5, -np.sqrt(3.0) / 2.0],
    ],
    dtype=float,
)
ALPHA_AXIS = np.array([1.0, 0.0], dtype=float)
BETA_AXIS = np.array([0.0, 1.0], dtype=float)
```

Implement the phase angles exactly as `theta`, `theta - 2*pi/3`, and `theta - 4*pi/3`. Compute phase vectors by multiplying each scalar phase flux by its own row of `PHASE_AXES`. Compute the resultant by summing the three vectors. Implement the Clarke rows exactly as the matrix in the specification and implement `clarke_space_vector` as `2/3` times the weighted sum of the three phase axes.

- [ ] **Step 4: Run the focused tests to verify the model**

Run:

```powershell
python -m unittest tests.test_rotating_field_model -v
```

Expected: all model tests pass with no warnings.

- [ ] **Step 5: Commit the model**

```powershell
git add tests/test_rotating_field_model.py rotating_field_model.py
git commit -m "feat: add rotating field vector model"
```

---

### Task 2: Add deterministic animation timing helpers

**Files:**
- Create: `tests/test_animation_helpers.py`
- Create: `animate_rotating_field_clarke.py`

**Interfaces:**
- Produces `chapter_for_time(elapsed: float, duration: float) -> str` with the values `"intro"`, `"three_phase"`, `"quadrature"`, `"clarke"`, or `"synthesis"`.
- Produces `electrical_angle(elapsed: float, duration: float, revolutions: float) -> float`.
- Produces `representative_angles() -> np.ndarray` containing 0, 30, 60, 90, 120, ..., 330 degrees in radians.

- [ ] **Step 1: Write failing timing tests**

```python
def test_representative_angles_cover_30_degree_steps():
    angles = representative_angles()
    assert len(angles) == 12
    assert np.allclose(angles, np.deg2rad(np.arange(0.0, 360.0, 30.0)))

def test_electrical_angle_completes_requested_revolutions():
    assert np.isclose(electrical_angle(0.0, 40.0, 2.0), 0.0)
    assert np.isclose(electrical_angle(40.0, 40.0, 2.0), 4.0 * np.pi)

def test_chapters_are_ordered_and_bounded():
    assert chapter_for_time(0.0, 40.0) == "intro"
    assert chapter_for_time(10.0, 40.0) == "three_phase"
    assert chapter_for_time(22.0, 40.0) == "quadrature"
    assert chapter_for_time(30.0, 40.0) == "clarke"
    assert chapter_for_time(38.0, 40.0) == "synthesis"
```

- [ ] **Step 2: Run the focused tests and confirm they fail for missing helpers**

Run:

```powershell
python -m unittest tests.test_animation_helpers -v
```

Expected: import failure because the new renderer and helper functions are not defined.

- [ ] **Step 3: Implement timing helpers and CLI defaults**

Use a single angle sequence for every visual panel. Partition the normalized duration into five fixed fractions: intro 0.00--0.10, three-phase 0.10--0.42, quadrature 0.42--0.62, Clarke 0.62--0.84, and synthesis 0.84--1.00. Use a counterclockwise mathematical angle and expose `--duration`, `--fps`, `--dpi`, `--revolutions`, and `--output` arguments.

- [ ] **Step 4: Run timing tests**

```powershell
python -m unittest tests.test_animation_helpers -v
```

Expected: all helper tests pass.

- [ ] **Step 5: Commit timing helpers**

```powershell
git add tests/test_animation_helpers.py animate_rotating_field_clarke.py
git commit -m "feat: add synchronized animation timing"
```

---

### Task 3: Implement the synchronized 16:9 visual composition

**Files:**
- Modify: `animate_rotating_field_clarke.py`

**Interfaces:**
- Consumes all functions from `rotating_field_model.py` and the timing helpers from Task 2.
- Produces `create_animation(output_path: Path, duration: float = 40.0, fps: int = 30, dpi: int = 100, revolutions: float = 2.0) -> None`.

- [ ] **Step 1: Create the static figure and panel layout**

Create a landscape figure with a waveform axis spanning the top and three lower axes named `abc`, `resultant`, and `alpha_beta`. Configure equal aspect for spatial panels, clear engineering colors, light grid lines only where they aid reading, and English titles. Draw the stator ring, air-gap opening, fixed phase axes, winding polarity markers, fixed alpha-beta axes, and the resultant circular trace before animation begins.

- [ ] **Step 2: Add the waveform layer**

Plot two electrical cycles of `i_a`, `i_b`, and `i_c` with phase colors. Add a moving vertical cursor, point markers at the current values, a compact `omega t` readout, and a balance readout showing `i_a + i_b + i_c = 0`. Keep the waveform cursor synchronized with the angle used by the spatial panels.

- [ ] **Step 3: Add the three-phase spatial vectors**

At each frame, draw `vec(Phi)_a`, `vec(Phi)_b`, and `vec(Phi)_c` from the stator center using each fixed phase axis and its signed scalar magnitude. Use arrow direction to show negative values. Draw a bold resultant `vec(Phi)_s` and a small frame-local vector-sum annotation. At the 0-degree representative instant, display `i_a = I_m`, `i_b = -I_m/2`, and `i_c = -I_m/2` near the panel.

- [ ] **Step 4: Add the resultant and alpha-beta projections**

In the center panel, draw the resultant vector, its circular tip trace, a synchronous-speed label, and optional component arrows for the vector addition. In the right panel, draw alpha and beta component arrows, dashed rectangular projections, the resultant tip, and a compact component readout. Use the scale-matched amplitude `3 Phi_m / 2` for the shared physical tip while displaying the normalized quadrature equation in the chapter overlay.

- [ ] **Step 5: Add chapter overlays and Clarke transition**

Use short English chapter labels and mathtext overlays:

```text
THREE SPATIAL AXES
NEGATIVE SCALARS REVERSE SPATIAL VECTORS
CONSTANT MAGNITUDE — ROTATING DIRECTION
ONE ROTATING VECTOR = TWO ORTHOGONAL COMPONENTS
abc  ->  Clarke  ->  alpha beta
```

During the Clarke chapter, display the matrix, `i_0 = 0`, phase unit vectors, and the geometric relation `vec(i)_s = 2/3 (i_a a_hat + i_b b_hat + i_c c_hat)`. Use fade or alpha changes to focus attention without hiding the shared resultant. The final synthesis overlay must show the same tip and circular trace in the three-phase and alpha-beta panels.

- [ ] **Step 6: Add animation update and MP4 export**

Use `FuncAnimation` with one `update(frame)` function. Return every changed artist when blitting. Create the output directory, save with `FFMpegWriter`, close the figure, and print the resolved output path. Keep rendering deterministic for a fixed duration, frame rate, DPI, and revolution count.

- [ ] **Step 7: Run a short smoke render**

```powershell
python animate_rotating_field_clarke.py --duration 2 --fps 10 --dpi 80 --revolutions 0.25 --output outputs/rotating_field_clarke_smoke.mp4
```

Expected: exit code 0 and a non-empty MP4. Inspect one extracted frame before proceeding to the full render.

- [ ] **Step 8: Commit the renderer**

```powershell
git add animate_rotating_field_clarke.py
git commit -m "feat: animate three phase rotating field and Clarke view"
```

---

### Task 4: Render and validate the educational MP4

**Files:**
- Create: `outputs/rotating_field_clarke_animation.mp4`

- [ ] **Step 1: Run all automated tests**

```powershell
python -m unittest discover -s tests -v
```

Expected: the existing `d/q` geometry tests and all new rotating-field tests pass.

- [ ] **Step 2: Render the full animation**

```powershell
python animate_rotating_field_clarke.py --duration 40 --fps 30 --dpi 100 --revolutions 2 --output outputs/rotating_field_clarke_animation.mp4
```

Expected: exit code 0 and a non-empty landscape MP4.

- [ ] **Step 3: Inspect media metadata**

```powershell
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 outputs/rotating_field_clarke_animation.mp4
```

Expected: H.264 MP4, 1280 x 720 or the configured landscape equivalent, 30 fps, approximately 40 seconds, and positive file size.

- [ ] **Step 4: Sample representative frames**

Extract frames near 0, 8, 16, 24, 32, and 38 seconds with FFmpeg or an available image tool. Check that the waveform cursor, three fixed phase axes, signed phase vectors, circular resultant trace, alpha-beta projections, Clarke matrix, and final synthesis remain visible and legible. Correct any layout or clipping issue before documentation.

- [ ] **Step 5: Commit the validated output**

```powershell
git add outputs/rotating_field_clarke_animation.mp4
git commit -m "feat: add rotating field Clarke MP4"
```

---

### Task 5: Update project continuity documentation

**Files:**
- Modify: `README.md`
- Modify: `PROJECT_CONTEXT.md`

- [ ] **Step 1: Document the new deliverable**

Add the new MP4 to the generated-animation section, describe its landscape format and synchronized panels, and include the exact generation command.

- [ ] **Step 2: Document the mathematical conventions**

Record the 120-degree phase axes, 90-degree alpha-beta axes, phase current equations, `3/2` resultant, `2/3` Clarke scaling, and `i_0 = 0` balanced-system condition. State that the alpha-beta scale-matched pair shares the same physical resultant tip.

- [ ] **Step 3: Document validation evidence and limits**

Record the commands run, test result summary, FFprobe metadata, representative-frame inspection, and the limits of the ideal sinusoidally distributed model.

- [ ] **Step 4: Run final checks**

```powershell
git diff --check
python -m unittest discover -s tests -v
git status --short
```

Expected: no whitespace errors, all tests passing, and only the intended documented/rendered files changed.

- [ ] **Step 5: Commit documentation**

```powershell
git add README.md PROJECT_CONTEXT.md
git commit -m "docs: document rotating field Clarke animation"
```

## Plan self-review

- Spec coverage: the plan covers three-phase axes, spatial vectors, explicit negative-current example, constant resultant, quadrature representation, Clarke matrix, geometric projection, synchronized waveform cursor, final equivalence scene, tests, render validation, and documentation.
- Placeholder scan: no `TBD`, `TODO`, or unspecified implementation step is used.
- Type consistency: model function signatures are defined in Task 1 and consumed by the renderer in Task 3; timing helper signatures are defined in Task 2 and tested before use.
- Scope: the existing animation is preserved; the new model, renderer, tests, output, and documentation form one independently testable feature.
