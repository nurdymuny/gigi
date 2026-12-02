# Two kinds of zero: recorded motion, rendered observations

Use every native pose from Freiburg1 360, with the pinned TUM pose SHA-256
and its 2,870 source timestamps. Keep the optical-forward axis fixed
in the tracked rig and retain the motion as measured. Do not modify or
replace the previously refused spheroid stereo trial or its timing gate.

Replay this orientation on a rigid oblate spheroid of polar/equatorial
radius ratio 0.56. Center it in three preselected orthographic cameras:
world XY, XZ, YZ. Do not infer new dynamics; translation, lighting,
noise and optics beyond orthographic pixel sampling are not modeled.
This is measured orientation with rendered observations, not three
independent laboratory recordings.

Render each silhouette by deciding ray/ellipsoid intersection at pixel
centers on 96px and 128px grids. Derive normalized complex anisotropy
from the filled pixels' centered covariance. Independently compare with
the closed-form continuous covariance for the oblate projected ellipse.
Report the maximum complex error across all views and frames, allowing
0.012 at each resolution. Refer to a relative eigengap at or below 0.02
as a near-round reading, not proof of exact zero; mark disagreements in
the numerical uncertainty band. For the recorded part report the first
world-XY real component sign change, linearly interpolated only between
adjacent source samples, and whether the companion component vanishes
there. A planted head-on case gives the exact whole-projection zero;
it is a calibration control, not selected evidence of a physical event.
