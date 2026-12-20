# ICARUS navigation-confidence research companion

Open [visualization.html](../visualization.html) directly in a browser. No web
server, API, installation, or external assets are required. The companion uses
the three registered evidence sets at `f2c15ca0ef352fc02fe11e90d18345ecd96bd5d6`.
All three study timeline controls display the 115 saved scoring epochs for the chosen
flight and condition, not a newly simulated trajectory.

The opening engineering skill tree links to the recorded studies. Its quadrotor
is a schematic, not a photograph or a physical hardware build. The flight replay
plots the saved horizontal position and report samples with equal scales per axis.
ROS 2 and MuJoCo are shown only as possible future simulation tools, not validated
integrations.

- Study I: hide/reveal simulator truth, compare the passive advisory outputs,
  and scrub through native and 1 Hz report paths.
- Study II: inspect four virtual anchors, the recorded squared-distance bounds,
  the geometric verdict, and the shared-reference counterexample.
- Study III: compare the acquisition, speed-only and fused enclosures; select
  clock, anchor, displacement and frame controls; compare the archived coverage
  counts, including the point-estimator comparator.

The boxes and verdicts are archived results, not computed by the interface.
Simulator truth is included for retrospective scoring, never as a decision
input. The 2 m radius is the study threshold, not a flight-safety guarantee.
The range circle depicts the central measured radius, not the entire feasible
annulus; the enclosure uses the recorded uncertainty and rounding allowances.

## Rebuild and check

From this directory:

```sh
python build.py
python check_page.py
```

The builder uses the Python standard library, verifies the three archived
SHA-256 manifests, and embeds 3,795 saved rows in a single offline HTML file.
It checks the primary coverage totals before generating the page. The optional
UI checker requires Playwright with Chromium installed (or `--chrome PATH` to
a local Chrome executable). It checks the displayed numeric landmarks and
counterexamples, samples every condition, exercises the controls and checks
desktop and mobile sizes. Neither script runs a simulator, fits a model, or
invokes the research witness.

The [paper and supporting records](../SOURCE-AND-REPLAY.md) describe the
mathematics, evidence, validation and limitations in full.
