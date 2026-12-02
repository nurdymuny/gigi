# Two kinds of zero in a replay of measured poses

The TUM motion-capture pose is measured. The three orthographic oblate
silhouettes are renderings of that same orientation, not three observed
camera recordings. At the first interpolated world-XY component crossing,
the other axis component is -0.87259 and the continuous silhouette
anisotropy magnitude is 0.35376. The axis has not disappeared. The
roundest sampled model view has a nonzero anisotropy of about 0.0001085.
The separate planted head-on view gives the exact zero.

For each original timestamp the code compares pixel-moment anisotropy
on the 96- and 128-pixel grids with the continuous silhouette formula.
The largest complex error over all views and both grids is 0.00782,
below the frozen 0.012 check. The recorded pose cannot turn the original
experimental stereo refusal into a 3D verdict.

[Specification](SPEC.md) | [Receipt](zero-results.json) |
[Derived time series](rendered-observer-data.csv) | [Figure](zero-views.png)

To replay, obtain the original TUM archive and standalone
`groundtruth.txt` from the [dataset index](https://webshare.cvg.cit.tum.de/g/rgbd/dataset/#freiburg1_360);
place the standalone file beside [screen.py](../tum-rgbd-candidate/screen.py)
and run `python render_replay.py` in this directory. The script checks the
pose SHA-256 and original paired-camera receipt. It requires NumPy,
SciPy, and Matplotlib. Source poses and images are not vendored.

Source: Sturm, Engelhard, Endres, Burgard and Cremers, *A Benchmark for
the Evaluation of RGB-D SLAM Systems* (IROS 2012). The
[TUM RGB-D Benchmark](https://cvg.cit.tum.de/data/datasets/rgbd-dataset)
source data are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The CSV and plots here are derived by transforming the published
quaternions and rendering new silhouettes.
