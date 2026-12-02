# Move the observer; hold the motion fixed

## Author source search: no admitted match

The unchanged laboratory result is **unresolved in 3D**. None of the five
pairs cleared the prior whole-pair timing gate. For the 345/345 frame run,
zero lag won overall and in every third, but its last-third advantage
over the next tested lag was 0.01213, below the frozen 0.015. The other
four pairs had different frame counts and no documented per-frame map.
The observer replay checked that the original spec, timing code, and
results still match the baseline SHA-256 values.

- [Pinned author video deposit](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments/tree/95e8b244330ed81db4b37be5c242706c6f2ea080/ELL_r06/experiments/Rep_0p02):
  inspected current public file list and pre-reorganization revisions
  b59b615c and 9aa3e6ae. The run has AVIs and condition information, not
  a capture correspondence, pixel calibration, model checkpoint, or matched
  axis file. The synthetic training image labels are not this experiment.
- [2025 article, JFM A41](https://doi.org/10.1017/jfm.2025.10421):
  Section 2 documents optical start synchronization and the two
  perpendicular views, not a mapping between the deposited crop indices.
  Figure 4 is a circular ring; later experimental trace figures are rings
  and disks. The ELL06 performance figure is synthetic validation. The
  article's computational notebook route was not accessible during this
  check; this is not a claim that no supplement exists.
- [Author reconstruction code](https://github.com/ddg93/LeRing_JFM/tree/4b7a3d4afa99db9ace30ecc37b82a9c191045ef3):
  public source and configuration, not the capture pairing or ELL_r06
  experimental axis output. The author's public lab and pipeline examples
  use a circular ring and a triangular ring respectively.
- [2024 article, JFM A42](https://doi.org/10.1017/jfm.2023.1007) and
  [corrigendum](https://doi.org/10.1017/jfm.2025.10815): an ELL06
  example at Reynolds number 0.02 is a credible lead, but the figure/movie
  identifiers do not establish a match to the later AVI exports. I did
  not substitute those examples or assume that the published and archive
  run numbers refer to the same capture.

The smallest missing item is a **paired frame map and camera calibration**
or the authors' **3D symmetry-axis sequence with a map to the exact exported
frames**. We need to know whether a component sign was fixed by convention
or whether the trace is already continuously lifted. The paired files and
the required metadata are identified above; no new calibration or
correspondence is included here.

## Exact observer control

To test the geometry without filling in missing experimental data, use the
planted open-in-3D motion from the stereo checks. A unit normal travels
half a circle at fixed height h = 0.32, with in-plane radius R = sqrt(1-h^2).
With camera tilt b around the second horizontal axis, its two projected
coordinates at heading p are:

    (R cos(b) cos(p) - h sin(b), R sin(p)),   0 <= p <= pi.

The projected endpoints are horizontal except when the starting vector
vanishes. The end's first coordinate is negative throughout this sweep.
The start becomes zero when b = arccos(h), and then its sign becomes
negative as well. The interior never vanishes because sin(p) is positive.
Thus the observed arrow reverses below 71.3371 degrees and returns without
reversing above it. At exactly that view the test refuses. The two spatial
endpoint lines are always 2 arcsin(h) = 37.33 degrees apart. Only the
observation has changed. The result is an exact geometric control, not a
simulation or reconstruction of the lab trajectory.

The truly closed odd spatial test is different: it stays odd in both
tested nonvanishing projections, and the edge-on projection refuses. This
is the endpoint-sign theorem, not a fitted result. Independently checked
direct projection from the orthogonal projector. On the previously
accepted **recorded** 2D loop, a 37-degree redefinition of the axes
retains winding -1; a reflection changes it to +1. Both are odd.
This last test relabels one image plane; it does not move a camera.

- [Frozen follow-up spec](SPEC.md)
- [Observer sweep figure](view-only.png)
- [Receipt with the unchanged baseline hashes](observer-results.json)

Reproduce from this directory with:

    python -m unittest test_observer -v
    python observer.py
