# 🌌 RAUM27

> Question everything.
> Benchmark everything.
> Keep only what survives.

RAUM27 is an open research project exploring prediction, pattern recognition and reproducible benchmarking.

The objective is not to prove a theory.

The objective is to break it.

Every hypothesis must survive objective benchmarks before it becomes part of the framework.

## What this repository does and doesn't claim

Everything interpretive here — what a piece of geometry *means*, whether
it connects to physics, prediction, or anything past the arithmetic
itself — is the current, subjective reading of whoever wrote it down
that day. None of it is asserted as settled science, established fact,
or a final answer. *Alles kann, nichts muss:* nothing here is law,
nothing is binding, and nothing should be taken as authoritative without
checking it yourself.

One distinction worth stating precisely, because it's easy to blur: a
chain of reasoning can be locally valid — every individual step correct —
while the overall conclusion still doesn't hold, because it rests on a
premise that turns out to be wrong. Being right about each step in
between (process-correct) does not guarantee the conclusion is right
(system-correct), and it can go the other way too: a conclusion can end
up right for reasons that don't actually support it. Verifying one
computation in isolation is not the same as certifying everything built
on top of it — that depends on assumptions which stay open to revision,
same as the computation itself once did.

This isn't a disclaimer to dodge scrutiny — it's the reason every claim
here is meant to come with its own runnable check (`pytest`), so anyone
can rerun it and challenge it directly instead of taking it on say-so.
What's written here is a snapshot of current understanding, one step in
an ongoing process (see `notes/`) — not a verdict, and not a claim that
any of this is the last word on whatever it turns out to mean.

## Research Areas

- **Prediction Benchmarks** — active, see below.
- Pattern Recognition — not started.
- Multi-Agent Systems — not started.
- Information Geometry — not started.
- Reproducible Experiments — not started.

Listed for direction, not as a claim of coverage: per the principle below,
nothing here counts until it has actual benchmarked work behind it.

## Research Principle

If a new idea does not outperform the baseline,

it does not stay.

## Module: `raum27` — Rational-Space Geometry & Fractal Attractors

This package implements the parts of the project's source notes that are
ordinary, checkable mathematics:

- **`rational_space`** — the multiplicative group of positive rationals
  Q+, with the involution I(x) = 1/x and its fixed point at X = 1.
- **`scale_hierarchy`** — the 3-adic/9-adic scale ladder
  L_k = 3^k, A_k = 9^k, V_k = 27^k, and the digital-root invariance of
  powers of 9.
- **`cube_symmetry`** — the 6 face directions and 8 corner directions of
  a cube, their vector equilibrium, and the coupling constant
  C = 8/6 = 4/3. Also the cube's diagonals, in exact rational arithmetic:
  the third face direction as the cross product of the other two
  (`ex × ey = ez`), the 8 corner directions collapsing into 4 unique
  space diagonals, and a correction of a claim from the notes — the 4
  diagonals that meet at the cube's center have squared length 3
  (i.e. **√3**), not √2. √2 is real (it's the *face* diagonal, legs 1
  and 1 via Pythagoras), but the face diagonal's midpoint is its own
  face's center, not the cube's center — only the space (body) diagonal,
  corner to opposite corner, passes through the cube's center. Verified
  by comparing exact midpoints and squared lengths, never a float `sqrt`.
  Also: the cube decomposes into 6 congruent pyramids (one per face,
  apex at the cube's center) — verified two independent ways, geometry
  (apex-to-corner distance matches half the space diagonal exactly) and
  volume (`6 * pyramid_volume(edge) == cube_volume(edge)`, exact
  rational arithmetic for every edge length).
- **`ifs_attractor`** — a general Iterated Function System engine (the
  Banach fixed-point theorem applied to contraction maps), instantiated
  as the 6-map cube-face system A = ∪ᵢ f_i(A).
- **`taylor`** — a rational (exact-fraction) truncated Taylor
  approximation of sine.

Run the test suite with `pytest` (121 tests as of this module set, all
mathematical claims in this README are verified, not asserted).

## Module: `raum27.lotto_benchmark` — Null-Hypothesis Forecast Benchmark

The source notes describe using the fingerprint above to *predict*
lottery-style draws. Whether that has any real signal cannot be argued
away in prose — the project's own principle says to benchmark it, so
this module does exactly that, and reports the result honestly either
way.

**Why a lottery, specifically:** verifying a forecasting method against a
slow, causally-connected system (e.g. a climate model) can take decades
before ground truth is known. A certified lottery draw is the opposite —
fast feedback, and by construction an i.i.d. uniform random process with
zero mutual information between draws. That makes it a useful *null
test*: a method that fabricates false-positive structure out of pure
noise (the standard failure mode of an overfit forecasting pipeline)
should reveal that here, immediately, instead of only decades into a real
forecast.

**What it contains:**

- `match_probability(m)` — the exact hypergeometric baseline. Worth
  stating precisely because it's easy to misremember: P(3 of 6 matches
  in 6-aus-49) ≈ **1.76%**, not 5%. The whole benchmark is only as
  correct as this baseline.
- `RandomPredictor` — the zero-information baseline.
- `FingerprintKNNPredictor` — the fingerprint + k-nearest-neighbours
  forecaster from the source notes, implemented exactly as specified
  (rational Taylor-sine fingerprint, L1 nearest neighbours,
  inverse-distance-weighted vote on the neighbours' successors).
- `backtest` — walk-forward evaluation (predicts draw t from draws
  `[:t]` only, never with lookahead).
- `permutation_test` — shuffles the draw order to build a null
  distribution and reports a p-value for "does this predictor's
  performance exceed what shuffled, structure-free data would produce."

**Result, run on synthetic i.i.d. random draws (`tests/test_lotto_benchmark.py`):**
the fingerprint/k-NN predictor shows **no statistically significant
edge** over the random baseline (p > 0.05). This is not a bug in the
implementation — it is the mathematically expected outcome of applying
any function of history to a process with provably zero mutual
information between past and future draws, and the benchmark's job is to
demonstrate that honestly rather than assume it.

**Real data, not just synthetic:** `data/lotto_6aus49_since_2000.csv`
holds 2724 real German Lotto 6-aus-49 draws, 2000-01-01 through
2026-07-22 (source: [daowa89/lottery-archive](https://github.com/daowa89/lottery-archive),
see `data/README.md`). `load_draws_from_csv` loads it;
`scripts/run_real_data_benchmark.py` runs both `RandomPredictor` and
`FingerprintKNNPredictor` over the full real history and reports the
delta between them — the exact "Zufallsdurchlauf vs. Vorhersagedurchlauf"
comparison this benchmark exists to make. It is a standalone script, not
part of `pytest`, because the k-NN backtest over ~2700 real draws is
O(n²) and takes several minutes; `tests/test_real_data_and_ztest.py`
covers the same loading/statistics logic in milliseconds on a slice of
the real data instead.

Because a full permutation test on that much data would mean re-running
the expensive predictor hundreds of times, real-data significance is
assessed with `z_test_vs_theoretical_baseline` instead: under the null
hypothesis, walk-forward match counts are i.i.d. Hypergeometric(49,6,6)
*regardless of any correlation in the predictor's own picks* (proof in
its docstring), so the Central Limit Theorem gives an exact-in-the-large-sample
significance test without needing to re-run the predictor at all.

**Actual result, run once on the full real history (`k=5`, `seed=1`, no
tuning or cherry-picking — this is the exact specification from the
source notes):**

| | mean matches/draw | vs. theoretical baseline (0.7347) | p-value |
|---|---|---|---|
| `RandomPredictor` | 0.7384 | +0.0037 | 0.40 (not significant) |
| `FingerprintKNNPredictor` | 0.7032 | **−0.0315** | 0.98 for "better than chance" |

**Delta (Vorhersage − Zufall) = −0.0353 matches/draw.** The fingerprint/k-NN
system did not show the requested measurable improvement over random —
on this real dataset its point estimate is slightly *below* random
guessing, not above it (z ≈ −2.17; treated as its own one-sided test for
"significantly worse," that corresponds to p ≈ 0.015, though with no
correction for having looked at this after the fact, so read that as
suggestive rather than conclusive). The one claim this result does
support without qualification: there is no evidence here of the
algorithm doing better than chance, which is the bar this whole exercise
was set up to test.

**What this does and does not establish:**

- It shows this specific algorithm does not manufacture a fake edge out
  of pure noise, which is a reasonable prerequisite before trusting it on
  anything else — a sanity check, not proof of general forecasting
  ability.
- It says nothing about causally-connected systems (weather, climate,
  markets with real autocorrelation). Those have physical structure a
  certified lottery deliberately has none of; a result on one does not
  transfer to the other in either direction.
- **This is not a gambling tool.** An apparent "edge" on a small
  historical sample is expected sampling noise unless it survives
  permutation testing *and* replicates on data collected after the
  method was fixed. Do not use this to make wagering decisions.

Claims about physical "resonance," instantaneous coupling, or AI
consciousness from the source notes are still not represented anywhere
in this codebase.

## Module: `raum27.q144` — The 144-State Space and the Φ Operator

The notes describe a "clock-free kernel" built on a 144-state space
(Q₁₄₄) and a cyclic Φ operator. The state-space part of that is ordinary,
checkable combinatorics, and is implemented here:

- 144 states = 12 cube edges × 4 phases (0°/90°/180°/270°) × 3 projection
  planes (XY/XZ/YZ).
- `phi(state)` advances all three coordinates by one step at once.
  Verified in `tests/test_q144.py`: Φ is a permutation of Q₁₄₄, every
  orbit has exactly length 12 (= lcm(12, 4, 3)), and the 144 states
  decompose into exactly 12 disjoint orbits of that length.

## Module: `raum27.clockfree_scheduler` + Milestone 6 — Taktfreier Scheduler, Benchmarked

The notes claim a scheduler that runs processes to completion of their
own workload ("taktfrei") instead of in fixed time slices is simply
better. [`milestones/06_taktfreier_kernel/`](milestones/06_taktfreier_kernel/README.md)
implements that policy for real — `schedule_run_to_completion`, a
non-preemptive FCFS scheduler — and benchmarks it against the standard
time-sliced baseline, `schedule_round_robin`, on the notes' own worked
example (three processes needing 3, 1,000,000,000 and 100 operations).

**Result:** run-to-completion needs far fewer context switches and, when
short jobs happen to be queued first, gives everyone the lowest possible
waiting time. But queue a short job behind a long one — exactly the
notes' own example — and it waits for the long job's *entire* runtime
before running at all: the classical **convoy effect** of non-preemptive
FCFS scheduling, which round-robin bounds by design. Neither policy is
unconditionally better; the notes only show the favorable case. This is
the project's own benchmarking principle applied to the notes' scheduling
claim rather than to a prediction claim.

The notes' interactive console, published apps, arXiv preprint, and
physical hypotheses (fractal densification, "neutral resonance fields,"
crystallization nuclei) are not part of this milestone — they are either
UI around the logic implemented here, or claims that would need their
own benchmarks against physical measurements, not scheduling metrics.

## Module: `raum27.autocorrelation_control` — Positive Control

A null result is only meaningful if the test could have found something.
This module checks that: it runs the *identical* shuffle-based
permutation test from `lotto_benchmark` against an AR(1) process, the
textbook toy model for a system with genuine short-range memory (e.g.
daily temperature anomalies, where today really is informative about
tomorrow).

- With strong real autocorrelation (`phi=0.85`), the test finds a
  significant edge (**p ≈ 0.005**, stable across seeds).
- With no autocorrelation (`phi=0`, i.e. i.i.d. noise — structurally the
  same situation as a lottery draw), the identical test finds **no**
  significant edge (p > 0.05, also stable across seeds).

This is the direct answer to "isn't a lottery drum just physics, the same
as weather?" — yes, both are classical mechanical/fluid systems, but that
alone doesn't make them equally predictable from a sequence of past
outputs. What actually matters is whether that sequence carries
serial correlation, and by how much, relative to how fast the system's
chaos erases it:

- **Weather** has real short-range serial correlation (measured in
  hours to days) *and* is fed by dense, continuous sensor networks
  (satellites, stations) plus physical PDE models — which is why
  forecasts work for roughly two weeks before chaos (the same
  sensitive-dependence-on-initial-conditions effect) erases predictability.
- **A certified lottery drum is engineered to do the opposite**: turbulent
  air jets and ball collisions are specifically designed to erase any
  memory of the ball positions within seconds — regulators certify
  machines on exactly this property. And critically, the forecaster here
  never receives physical sensor data about the machine at all — only the
  final output numbers of past draws, a data stream that decades of
  statistical certification testing on real lotteries has never found
  serial structure in.

"It's all physics" is true of both and settles nothing; what settles it
is whether the specific data stream you hand the model has measurable
memory in it. This module demonstrates, with the same code, that the
methodology correctly says yes to one and no to the other.

## Module: `raum27.debruijn_loop` — Cyclic State Space with Instant Position Lookup

A De Bruijn sequence B(2, k) is a binary cyclic sequence of length 2^k in which
every possible k-bit window appears **exactly once**. The consequence: reading
any k consecutive bits from anywhere in the loop uniquely identifies the
absolute position — without knowing the entry point, without scanning from a
fixed start.

This is the mathematical core of absolute rotary encoders (used in robotics and
CNC machines) and is proven combinatorics (Martin 1934; van Aardenne-Ehrenfest
& de Bruijn 1951).

**What is implemented and verified (`tests/test_debruijn_loop.py`, 10 tests):**

- `generate(k)` — FKM recursive construction of B(2, k), length exactly 2^k.
- `position_map(loop, k)` — lookup table of all 2^k windows → position, built
  in O(N); raises `ValueError` if any window appears more than once.
- `lookup_position(window, table)` — O(1) absolute position recovery from a
  k-bit window read at any entry point.
- `shannon_capacity(n)` — log₂(n) bits for n distinguishable positions. The
  loop topology does not add storage capacity over a linear arrangement of the
  same n positions; the advantage is access pattern, not density.

**What this does NOT claim:**

- The circular arrangement stores more information than a linear one — it does
  not. Shannon capacity is log₂(N) bits in both cases.
- Anything about physical signals, resonance, or photonics.

## Module: `raum27.scale_selection` — Automatic Resolution-Level Selection

Every signal containing a pattern of characteristic width σ_pattern embedded in
noise has an **optimal analysis scale**: too fine (σ → 0) and noise dominates;
too coarse (σ ≫ σ_pattern) and the pattern averages away. The signal-to-noise
ratio of pattern detection is maximised when the smoothing scale matches the
pattern width — the classical Matched Filter / Scale-Space theorem (Lindeberg
1994).

Applied to multi-agent systems: an agent network can measure its own detection
quality across candidate scales and select the maximum without any prior
knowledge of what the pattern width is.

**What is implemented and verified (`tests/test_scale_selection.py`, 10 tests):**

- `smooth(signal, sigma)` — 1D Gaussian convolution, pure stdlib.
- `detection_snr(signal, sigma, center, exclude_radius)` — SNR of the pattern
  peak above background at a given smoothing scale.
- `select_scale(signal, center, exclude_radius, scales)` — scans candidate
  scales and returns the (sigma, SNR) pair at the maximum.

**Verified claims:**

- The automatically selected scale lies within ±10σ of the true pattern width
  across a range of pattern widths (5, 10, 20, 30 samples).
- Both the nano-scale extreme (σ = 0, no smoothing) and the macro-scale extreme
  (σ = 55) yield strictly lower SNR than the selected optimum.
- The selection is parameter-free with respect to the pattern width.

**What this does NOT claim:**

- "Nano-level" has special physical status.
- The result generalises unchanged to non-Gaussian patterns or non-Gaussian
  noise (the theorem still applies, but the optimal kernel shape changes).
- Anything about consciousness or resonance fields.

## Module: `raum27.rubik_state` — Solved-State Check, Factored by Axis

A small, concrete idea that came up while discussing the cube's geometry:
check whether a Rubik's cube is solved by factoring the check along the
cube's 3 axes, reusing the same 6 `face_directions()` from
`cube_symmetry`. A face is "uniform" if every one of its stickers shares
one color; the cube is solved iff all 6 faces are uniform. Grouping that
into the 3 opposite-face axis pairs (each pair one AND-condition) gives 3
independent checks whose combined AND is the overall solved state —
not a new operation, just the single global "all faces uniform" check
factored along the axes already used elsewhere in this package.

Verified with real pass/fail cases, not just the solved state: a single
wrong sticker on one face makes exactly that face's axis-check fail while
the other two still pass, and a cube with only one of three axes solved
correctly reports as unsolved overall while identifying which axis is
still open. See `tests/test_rubik_state.py`.

## Module: `raum27.phase_sync` — Phase Synchronization Between Two Signals

A phase detector: two "pointers" sweep a circle at frequencies f1, f2
(`theta(t) = 2*pi*f*t`), and are "synchronized" when their phase angles
coincide within a tolerance. This is a standard, well-known concept (a
phase-locked loop's phase detector; two near-identical tones producing an
audible "beat"), formalized and verified here rather than left as prose:

- Equal frequency, equal phase → always synchronized.
- Equal frequency, offset phase → never synchronized (frequency alone
  doesn't create periodic coincidences).
- Different frequencies → synchronization recurs periodically at the
  **beat period** `1 / |f1 - f2|`. Verified by simulating two signals at
  5.0 Hz and 5.3 Hz and measuring the actual time between synchronization
  events: the measured interval matches the theoretical beat period
  (1/0.3 s ≈ 3.333 s) to within 1%.

See `tests/test_phase_sync.py`.

## Module: `raum27.octahedron` — The Cube's Dual Polyhedron

Put a vertex at each of the cube's 6 face centers (`cube_symmetry`'s
`face_directions`) and a face at each of its 8 corners
(`corner_directions`) and you get the octahedron: vertex and face counts
trade places exactly, `(8,6) -> (6,8)`, edge count stays 12. Verified via
Euler's formula (`V - E + F = 2`) and by checking each of the 8 candidate
faces really is a face of the convex hull (all other vertices strictly on
one side of its plane).

A question that came up while discussing this: does dualizing *again*
(cube → octahedron → cube, using face centroids as new vertices each
time) produce a bigger copy of the original cube? Checked in exact
rational arithmetic, corner by corner: no — it produces the original
cube shrunk by exactly **1/3**, not enlarged. Repeating the cycle
converges toward the center, it doesn't expand outward. (A different,
classical definition of "dualize" — reciprocation with respect to a
fixed sphere — instead returns exactly the original with *no* scaling
at all, `P°° = P`; neither of the two natural definitions produces
growth on its own.)

## Module: `raum27.cube_projection` — Corner↔Face Projection, Exact Eigenstructure

Two linear maps built from the cube's corner/face incidence (each corner
touches 3 faces, each face has 4 corners): `m_6to8` distributes 6
face-values onto 8 corner-values (average of the 3 adjacent faces),
`m_8to6` projects 8 corner-values back onto 6 face-values (average of the
4 corners). Their composition `K = m_8to6 @ m_6to8` (6×6) has a closed
form, `K = (1/6)(I + A - P)` (`A` = all-ones, `P` = swap-with-opposite-face),
with an exact eigenstructure verified in rational arithmetic — no floats,
no numpy:

- **eigenvalue 1** (multiplicity 1): the uniform state — the only state
  that survives a corner-then-face round trip unchanged.
- **eigenvalue 1/3** (multiplicity 3): one "this face up, its opposite
  face down" mode per axis.
- **eigenvalue 0** (multiplicity 2): modes erased in a single round trip.

Since every non-uniform eigenvalue has magnitude < 1, repeated
application of `K` to *any* starting state converges toward the uniform
state — checked exactly (not approximately) by decomposing a mixed input
into its eigen-components and verifying the non-uniform part shrinks by
precisely `(1/3)ⁿ` after `n` applications, while the uniform part is
untouched.

**Driven system:** `apply_driven` adds a constant source every step
instead of a single one-off input left to decay, `v_{n+1} = K @ v_n +
source`. This behaves differently per eigenspace, verified against the
exact closed-form solution of the linear recurrence (not by iterating
and eyeballing convergence):

- A source component along the eigenvalue-1 (uniform) direction is never
  damped — the mean grows by exactly `mean(source)` every step, without
  bound. This is resonance in the ordinary linear-systems sense: a
  constant drive aligned with an undamped eigendirection.
- A source component in the eigenvalue-1/3 eigenspace converges to a
  finite steady state, `source_component * 3/2` (the geometric series
  `1/(1 - 1/3)`).
- A source component in the eigenvalue-0 eigenspace locks to exactly the
  source's own value after a single step.

A source with components in more than one eigenspace therefore produces
an ever-growing mean with a fixed, bounded pattern superimposed on it —
a standing pattern riding an unbounded carrier, driven by a source that
never stops. See `tests/test_cube_projection.py`.

## Module: `raum27.kern_modul_v1` — Five Checkable Facts, Ported from a Lean Draft

Independently re-verified here in exact rational arithmetic, from an
external Lean 4 draft (`RAUM27_Modul_v1.lean`) that itself explicitly
marked its unproven parts with `sorry` instead of hiding them:

- **Reflection group on the cube's 8 corners**: 1 reflection reaches only
  2 corners, 2 reflections (X, Y) reach only 4, and all 3 (X, Y, Z) are
  needed to reach all 8 — checked by breadth-first closure, not asserted.
- **Octant solid angle**: exactly 1/2 (in units of π sr) of the full
  sphere's 4π sr, for any octant regardless of cube size.
- **Corner parity** (number of set bits mod 2): exactly 4 of the 8
  corners are even, 4 are odd. An edge (1 bit flips) always toggles
  parity; a face diagonal (2 bits) never does; a space diagonal (3 bits)
  always does.
- **TDOA localization**: `x = (L - v·Δt) / 2` puts the source at the
  midpoint when Δt = 0, and is exactly linear in Δt (so a small timing
  error produces a proportional, not runaway, position error).
- **Redundancy condition** `X · (1/X) = 1` for `X ≠ 0`, checked for a
  batch of random rationals.
- **A rational identity behind "1/9"**: `(√3)⁴ = (√3²)² = 3² = 9` (no
  irrational ever appears in the arithmetic), so a corner's `1/r⁴`-model
  contribution is `1/9`.

**Deliberately left out**, because nothing backs them yet: the source
draft's three `sorry`-marked claims (full transitivity of the reflection
group — true, but not formalized here either; an empirical "2.6–3.2×
noise reduction" factor with no reproducible experiment attached; and an
explicitly unfinished compression chain).

**One thing flagged rather than accepted**: the source presents the 1/9
identity above and a second computation, `1 − 8/9 = 1/9`, as two
*independent* confirmations. They aren't — the second one assumes the
other 8 corners contribute exactly 8/9 without deriving that from
anything, so `1 − 8/9 = 1/9` holds by construction for whatever share is
assumed, not as independent evidence. Both functions are still included
(`face_contribution`, `complement_contribution`) so this distinction
stays checkable rather than silently accepted. See
`tests/test_kern_modul_v1.py`.

## Module: `raum27.optical_ring_register` — Cyclic RGB Register, and the Cost of Optical Storage

A conversation about mirror photos proposed a "ring register": RGB LED
states circulating through a mirror-reflection loop, each round trip a
register position, the last position fed back into the first. Same
approach as everywhere else in this package — split the idea into the part
that is ordinary, checkable engineering and the part that is a physical
claim needing a number, not prose.

**The discrete part** (implemented directly): `RingRegister` is a
fixed-capacity circular shift register of 24-bit RGB words, addressed mod
N — the same family of cyclic structure as `debruijn_loop` and `q144`.
`write`/`read` address any position; `rotate` shifts the whole register by
n steps, the loop's feedback path. `total_capacity_bits(n)` is `n * 24`,
identical to a linear array of the same length: the ring topology changes
access pattern, not capacity (the same conclusion `debruijn_loop` already
establishes for a different cyclic structure).

**The optical part** (checked, and it does not hold up as-is): a real
mirror has reflectivity R < 1, so after n round trips the signal amplitude
is `R**n` (`mirror_attenuation`) — ordinary passive-cavity decay, the same
law behind any optical cavity's finesse. `round_trips_until_below_quantization`
computes exactly how many round trips a given reflectivity survives before
the attenuated signal drops below one 8-bit quantization step. For
realistic first-surface mirrors (R in 0.90–0.99) that boundary is **53 to
552 round trips** — not long enough for a passive mirror loop alone to
serve as durable storage.

**What closes the gap**: `OpticalRingRegister` tracks round-trip age per
cell and exposes `amplitude`/`is_still_resolvable` against that boundary,
and `regenerate` resets a cell's age to zero without touching its stored
value — the concrete implementation of "the loop needs periodic
regeneration to stay stable," verified in
`tests/test_optical_ring_register.py`: the digital value survives past the
resolvability boundary as an integer even after the optical signal alone
would no longer be resolvable, and only `regenerate` (not the optics) can
reset the amplitude.

**What this does NOT claim:**

- That a mirror arrangement can be built to hit any chosen reflectivity or
  capacity — those are free parameters here, not measurements of a built
  device.
- That regeneration happens optically. It is modeled as re-emitting the
  already-known digital value at full amplitude — an electronic operation
  on a measured/decoded value, not something the mirror loop does for
  free.
- Anything about "resonance," consciousness, or physical information
  transfer beyond ordinary geometric attenuation of reflected light.

**One idealization worth stating precisely rather than dismissing:** R = 1
(a perfectly lossless mirror) is a genuine mathematical limit —
`round_trips_survived_near_ideal` shows survived round trips growing
without bound as R approaches 1, verified in
`test_round_trips_survived_grows_without_bound_as_reflectivity_approaches_one`.
This is the same logical status as a Carnot engine's efficiency
`1 - Tc/Th`: a real, calculable theoretical upper bound that is never
reached by an actual device — a real mirror's R < 1 is blocked by
absorption, scattering, and imperfect coatings, the same way a real heat
engine's efficiency is blocked by the second law of thermodynamics.
Citing the ideal limit is legitimate; treating it as a design target for
a real optical loop is not.

## Corrections to the 2026-08-27 synthesis document

A later pass synthesized everything confirmed that day into one document.
Four claims in it didn't hold up as stated, corrected here and pinned
down with tests in `tests/test_synthesis_corrections_2026_08_27.py` (plus
a dedicated module for the fourth):

1. **16/9 was claimed "four independent confirmations."** Two of the four
   are the same fact stated twice — `C = 3/4` squared and `C = 4/3`
   squared are reciprocals of each other, not independent derivations.
   A third ("Lean proof at n=1") has no corresponding code in this repo
   to check. Only one is actually verified here: `coupling_constant() ==
   4/3` (from `cube_symmetry`, corners/faces) and its square `16/9`.
2. **"6 face midpoints determine the 8 corners with no information
   loss"** contradicts the already-verified eigenstructure of
   `cube_projection`'s corner↔face round trip: `composed_kernel()` has a
   proven 2-dimensional eigenvalue-0 eigenspace. Demonstrated directly:
   `(1, 1, -1, -1, 0, 0)` (faces ordered +x,-x,+y,-y,+z,-z) is a nonzero
   vector that `composed_kernel()` maps to exactly zero — information
   about that mode is provably not recoverable from face values alone.
3. **The "equilibrium formula"** `((((X+/X-)/(Y+/Y-)²)/(Z+/Z-)³)/(T+/T-)⁴)`
   was claimed to detect whether all four axes are balanced. It's
   necessary (balance ⟹ ratio = 1) but not sufficient (ratio = 1 ⇏
   balance): `raum27.equilibrium_check` implements the formula exactly,
   and `test_equilibrium_ratio_has_false_positives` gives a concrete
   counterexample — `X+/X- = 2`, `Y+/Y- ≈ √2` (both clearly unbalanced)
   still gives ratio ≈ 1, because the mismatch cancels across the
   different exponents. Checking `all_axes_balanced` directly (comparing
   each pair) is what the notes actually needed; the single-scalar
   formula can't substitute for it.
4. **"9⁹ ≈ 387 million crosses the speed of light (≈300 million)"** is a
   unit artifact, not a structural fact: `c` is 299,792,458 **m/s**
   specifically. In km/h it's ≈1.08 billion; in miles/s it's ≈186,282 —
   nowhere near 9⁹ in either. A real relationship to `c` would survive a
   change of units; this doesn't (`test_speed_of_light_threshold_is_not_unit_invariant`).

## Module: `raum27.bias_detection` — A Different Question From `lotto_benchmark`

A later proposal (from a separate brainstorming session, forwarded here
for review) bundled a `GeometrieKern` restating already-verified
constants — with two regressions worth naming rather than silently
merging past: its `C_QUADRIERT` comment reverted to the already-corrected
"vierfach unabhängig bestätigt" overclaim (see the corrections above —
still just one verified derivation here), and its
`sechs_flaechen_zu_acht_ecken` function claimed to show the face↔corner
reconstruction is lossless "see today's clarification," which sounds like
it addresses the proven 2D null space in `cube_projection` but doesn't:
it only recombines the 6 fixed axis *direction vectors* into the 8
corner directions (i.e. it reproduces `corner_directions()` from its own
building blocks) — not a reconstruction of arbitrary *values* placed on
the 6 faces, which is what the null space is actually about. Neither
regression is carried into this repo.

What *was* new and held up: a bias detector, now `ConstantBiasDetector`.
It answers a different question than `lotto_benchmark` — not "does
history predict the next draw" (no, confirmed), but "does the draw
mechanism itself have a persistent, non-uniform bias" (e.g. a defective
ball or unbalanced equipment — exactly what lottery regulators audit
for). Detected by ordinary frequency analysis: sum how often each value
appears across many events and flag the largest deviations from the
uniform expectation. Verified here, not just asserted:

- Reliably recovers a deliberately injected constant bias
  (`test_detector_finds_a_deliberately_injected_constant_bias`), with
  detection strength increasing as the injected bias grows
  (`test_detection_strength_increases_with_bias_strength`).
- **Its false-positive rate was checked, which the original proposal
  didn't do:** with no injected bias, mean overlap with an arbitrary
  fixed 5-number set across 20 seeds stays near the chance expectation
  (5·5/49 ≈ 0.51), not near 5
  (`test_false_positive_rate_matches_chance_when_there_is_no_bias`).

**What this does not do:** detect cyclic or time-varying patterns, or
say anything about whether history predicts a specific future draw — a
biased-but-fair mechanism (same wrong distribution every time) is a
different failure mode than the notes' original claim, and this module
does not blur the two. On a real certified lottery there is no constant
bias to find, so this tool would correctly find nothing there — it is
not a way to route around the null result in `lotto_benchmark`.

## Module: `raum27.mirror_steering` — Beam Deflection, Not Resonance

Plain geometric optics, prompted by a description of a two-sided mirror
("laser from both sides, one up, one down") that turns out to match a
textbook law exactly: the angle of incidence equals the angle of
reflection, so a mirror tilted by angle α from the "straight-through"
orientation deflects a beam by **2α** from its original direction.

- A 45° mirror turns a beam 90° — the classic periscope mirror.
- A 90° mirror (facing the beam head-on) sends it straight back, 180° —
  retroreflection.
- The same 45° mirror, hit by beams from two opposite directions, sends
  one up (+90°) and one down (−90°) — verified in
  `test_same_45_degree_mirror_sends_opposite_beams_up_and_down`, and
  cross-checked against the exact vector reflection-across-a-line
  formula, not just the `2α − θ` shorthand
  (`test_reflect_angle_matches_exact_vector_reflection`).

**Two steering axes — where it stays exact, and where it doesn't:**
`two_stage_deflection` models a *two-stage gimbal* (two separate
reflecting stages, one per plane, as in a real laser scanner) — each
stage's deflection is independently `2 × its own tilt`, verified by
changing one stage's tilt and confirming the other stage's output is
unaffected. That is a different claim from "one flat mirror tilted about
two axes at once decouples the same way," and this module does not blur
the two: `rotations_about_different_axes_do_not_commute` composes the
same two tilts on a single mirror in both possible orders and shows them
agreeing for small tilts but disagreeing once both tilts are non-trivial
— 3D rotations about different axes don't commute, demonstrated directly
rather than asserted. The two-stage gimbal is exact because it never
composes the tilts into one rotation in the first place.

No resonance, no consciousness, no claim about anything beyond the
ordinary law of reflection.

**Continuous oscillation instead of fixed tilts:** `lissajous_curve`
lets each gimbal stage swing sinusoidally — 45° and 90° stop being the
only operating points and become reference angles within a continuous
sweep. With a 1:2 frequency ratio between the two axes, the beam traces
the classic figure-eight Lissajous pattern (the same mathematics behind
oscilloscope Lissajous figures and laser-show curves — nothing specific
to mirrors), discretized here into 1024 samples per period. Verified by
contrast, not just asserted: the figure-eight repeatedly crosses back
through the center (`crosses_near_center >= 3`), while the same check
on a 1:1 ratio — a simple circle — never does
(`test_equal_ratio_gives_a_closed_loop_not_a_figure_eight`).

## Module: `raum27.cubemap_distortion` — Why Face Centers See Better Than Corners

Prompted by a description of a "disco ball" scattering mechanism built
into each of a cube's 6 faces: it reaches every direction, except that
coverage degrades toward the corners and edges. That's a real, exact,
well-known fact from computer graphics (cube-map environment textures),
not specific to any particular mirror construction.

Projecting the flat square face `z=1` onto the unit sphere by
normalizing `(x, y, 1)` is the standard cube-map construction. The solid
angle a small patch subtends, divided by its own flat area, is
`dΩ/dA = 1/(x²+y²+1)^1.5` — maximal at the face center and falling off
toward the edges and corners. The falloff ties directly into constants
already in `cube_symmetry` (`√2`, `√3`), verified exactly via the
*squared* density ratio, so no irrational square root ever needs to be
computed to check it:

- Center → edge midpoint: density ratio = **2√2** (ratio² = 8, exact)
- Center → corner: density ratio = **3√3** (ratio² = 27, exact)

So a scattering mechanism on each face reaches every direction, but up
to ~5.2× more sparsely near its corners than through its center — the
same reason real-time cube-map textures show visible seams and uneven
detail near face edges, independent of any specific mirror design.
**What this does not claim:** that the underlying map is discontinuous
at the seams — adjacent faces agree exactly on the physical direction
along their shared edge. What varies is resolution, not whether the
mapping is continuous. Checked directly: the edge shared by the `z=1`
and `x=1` faces, parametrized from either side, gives the identical
normalized direction — there is no ray that separates two faces, only
rays that connect them (every edge and corner is a meeting point, never
a gap) — see `test_shared_edge_gives_the_same_direction_from_either_face`.
