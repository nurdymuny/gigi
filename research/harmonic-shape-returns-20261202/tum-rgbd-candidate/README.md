# TUM RGB-D Freiburg1 360: candidate admitted for an observer control

The [author dataset page](https://webshare.cvg.cit.tum.de/g/rgbd/dataset/#freiburg1_360)
identifies a recorded 360-degree turn by a physical Kinect rig. The
[source paper, §§IV–VI](https://cvg.cit.tum.de/_media/spezial/bib/sturm12iros.pdf)
explains the independent motion capture, extrinsic calibration from mocap
to color camera, and the dataset's correction for the estimated color-to-pose
time offset.
This is optical motion-capture reference data, not a reconstructed rotation
from the Kinect images and not a new filmed spheroid experiment.

I downloaded the original archive and the standalone author pose file.
The two pose tables agree row for row. Both image index files are present.

| Check | Result |
| --- | --- |
| Pose records and time span | 2,870 records / 28.6899 s |
| Pose spacing | Median 10.0 ms; max 13.0 ms |
| Camera orientation | Timestamped color-camera quaternions in the independent motion-capture world frame |
| Optical axis coverage | Maximum absolute unwrapped XY heading change from the first frame about 513.2 degrees; projected axis length never below 0.4336 on sampled poses |
| RGB frame timestamps | 755 of 756 bracketed by poses; one outside pose span, excluded |
| Depth frame timestamps | 755 of 755 bracketed by poses |
| Largest pose bracket used by either image stream | 11.0 ms |

Image-to-pose brackets verify timestamp coverage without guessing frame
numbers. They do not measure hardware skew or verify individual exposures.
The authors explicitly left the color and depth timestamps unmodified and
report that depth images arrive about 20 ms later on average. These bracket
checks do not remove that delay or establish RGB/depth pair synchronization.
Neither image stream was needed to infer the reference axis. The large
unwrapped heading excursion is an **intake result**, not a spatial
closure or a parity verdict.

The next observer test can keep these exact measured 3D vectors fixed,
project their optical axis onto declared observer planes, and ask which
projected returns coincide with a spatial return. This controls geometry
without making any claim about hydrodynamic motion. The older spheroid
7.5 Hz stereo protocol and its unresolved 3D verdict remain unchanged.

Closest experimental-fluid leads checked separately: [Mrokowska's disk
settling](https://doi.org/10.1038/s41598-020-77682-y) records 2D tracks with
cameras covering different depth regions; [Flapper et al.](https://doi.org/10.1063/5.0268815)
describe calibrated 3D orientation tracking and publish sample supplements,
but the full datasets are by request and a qualifying timed axis trace was
not verified here; the [freely rising spheroid CFD case](https://doi.org/10.5281/zenodo.21965844)
is a computational benchmark rather than an independent motion recording.

[Intake specification](SCREEN.md) · [Timestamp and hash receipt](screen-results.json) ·
[Measured axis over the whole run](motion-coverage.png)

Replay in this directory with:

    python -m unittest test_screen -v
    python screen.py

Fetch the archive and standalone ground-truth file from the dataset
index and use the names in `screen.py`; original files are not included.
The source is by Sturm, Engelhard, Endres, Burgard and Cremers (IROS
2012), [TUM RGB-D Benchmark](https://cvg.cit.tum.de/data/datasets/rgbd-dataset),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
