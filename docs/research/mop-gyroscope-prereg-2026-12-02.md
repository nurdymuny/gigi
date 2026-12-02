# Does my wrist pay for the mop's twist? Registration and protocol

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before any recording. Follows
[The mop does not come back the same way](the-mop-does-not-come-back-the-same-way-2026-12-02.md).

## What is being tested, and what is not

Over one closed stroke, the handle's total roll about its own axis satisfies an exact kinematic identity:
$$
\text{roll}=\Omega_{\text{enclosed}}+\int\omega_\parallel\,dt\pmod{2\pi}.
$$
Here $\Omega$ is the signed solid angle that the handle's direction sweeps, and $\omega_\parallel$ is the angular
velocity about the handle, the part my wrist and fingers supply. This identity is mathematics, not a finding, and
the phone is used to check it only as a data-quality control.

The empirical question is the one I felt. **When I mop naturally, does my wrist supply
$\int\omega_\parallel\approx-\Omega$, paying back the twist every stroke?** Or do I let the handle roll? A
relaxed-wrist condition, where I try not to turn the handle in my hands, shows the geometric twist directly.

## Equipment and setup

- **A phone that logs at least 100 Hz:**
  - **required:** the raw gyroscope (rad/s, phone frame);
  - **if available:** the fused orientation quaternion;
  - **suitable apps:** Sensor Logger (iOS and Android) or phyphox ("Gyroscope", plus "Attitude" where offered);
  - **export:** CSV.
- **Mounting:** tape the phone flat to the handle about 30 cm above the head, with its long axis (+y) along the
  handle, pointing from the head toward the hands. Mark the screen side. It must not slip; check by twisting the
  handle by hand before recording.
- **Floor:** the same floor for every condition. The mop head is on the floor during strokes, with ordinary
  pressure.
- **Before the strokes:** a 30-second static recording with the mop leaning still, to measure gyro bias.
- **Before each condition:** a 3-second pause, to mark the start.

## Conditions (fixed now; record in this order, each as its own file)

| Code | What I do | Strokes |
| --- | --- | --- |
| S0 | Mop leaning still | 30 s |
| R30 | **Relaxed wrist**, circles with the handle about 30° from vertical, steady pace (~2 s each) | 10 |
| R60 | **Relaxed wrist**, circles with the handle about 60° from vertical | 10 |
| R8 | **Relaxed wrist**, figure eights, equal lobes, ~45° tilt | 10 |
| RB | **Relaxed wrist**, straight back and forth, ~45° tilt | 10 |
| N | **Natural mopping**, circles, however I would really mop, keeping the head facing forward if that is what I do | 10 |
| N8 | **Natural mopping**, figure eights | 10 |

"Relaxed wrist" means I try not to turn the handle in my hands, letting the shoulder and elbow move it. The tilt
angles are targets; the analysis measures the actual ones.

## Analysis (fixed now)

`research/mop-gyro-20261202/analyze_gyro.py` takes one CSV per condition (columns `t, wx, wy, wz`, plus
`qw, qx, qy, qz` when the phone provides a fused attitude).
1. It integrates attitude from the gyroscope.
2. It segments strokes as returns of the handle direction to within 5° of the stroke's start, after leaving by
   more than 20°.
3. For each stroke it reports $\Omega$, $\int\omega_\parallel$, the total roll, and the identity residual.

Its self-test on exact synthetic cones recovers the solid angle to 0.02°. I will convert the app's CSV to these
columns before analysis, subtract the S0 mean gyro bias, and change nothing else. A stroke whose closure exceeds
5° is dropped and counted. A condition with fewer than 6 kept strokes is reported as unusable, not scored.

## Gates and predictions

- **M0 (data quality).**
  - **Bias:** the S0 bias-corrected drift is below 1° over 30 s.
  - **Identity:** in each kept stroke, roll $-(\Omega+\int\omega_\parallel)$ is below 3°.
  - **Fused attitude (if present):** gyro-integrated and fused attitude agree within 5° over each condition.

  A failure voids that condition's scoring.
- **M1 (the twist exists, relaxed wrist).** R30 and R60 first need $|\int\omega_\parallel|<0.25\,|\Omega|$; if
  that compliance check fails, the condition is reported but not scored. Then:
  - **R30:** the median roll per stroke is within 10° of the median $\Omega$, and $\Omega$ is within 15° of
    $2\pi(1-\cos\theta)$ at the measured median tilt $\theta$.
  - **R60:** the median roll is within 25° of a half turn, $\pm180°$.
- **M2 (figure eights and back and forth cancel, relaxed wrist).** In R8 and RB, the median $|\Omega|$ per stroke
  is below a third of R30's median $|\Omega|$, and the median $|\text{roll}|$ is below 15°.
- **M3 (my wrist pays, natural mopping): the question.**
  - **My prediction (FELT):** in N, the wrist compensates, $\int\omega_\parallel=-\Omega$. The median of
    $|\text{roll}|/|\Omega|$ is below 0.3, and the per-stroke spin and enclosed angle are negatively correlated
    across strokes (Spearman $\rho<-0.5$).
  - **The other reading:** a median ratio above 0.7 means I let the mop roll, and the effort I felt is something
    else.
  - **In between:** reported as partial compensation.
- **M4 (natural figure eights are cheaper).** The median $|\int\omega_\parallel|$ per stroke is smaller in N8
  than in N. That is, natural figure eights need less wrist correction than natural circles.

**What this does not test.** The phone measures rotation, not force. Whether the push stays even is not measured
here; only whether the wrist undoes the geometric roll. One person, one mop and one floor are a demonstration,
not a population result.

## Running it

```text
python research/mop-gyro-20261202/analyze_gyro.py --self-test
python research/mop-gyro-20261202/analyze_gyro.py R30.csv
```

Results will go in a separate note, and this registration will not change.
