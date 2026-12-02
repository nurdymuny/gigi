# Dataset intake: TUM RGB-D Freiburg1 360

This is a real rigid camera rig, independently tracked by a motion-capture
system. It tests the geometry of an observer projecting a physical 3D
axis, not particle dynamics in shear flow. Do not change the earlier
7.5 Hz stereo timing gate or give the old data a new verdict.

Before inspecting the trajectory:

1. Use the original authors' Freiburg1 360 release, not the synthetic
   ETH3D derivative, not the similarly named validation run, and not
   pose estimated from the images. Require the source paper's pose
   convention and camera-to-mocap calibration/synchronization method,
   plus the original timestamped quaternion table. Pin the input hashes.
2. Require finite eight-column records, strictly increasing reported
   timestamps, maximum pose interval 25 ms for this screen, and quaternion
   norm error no more than 0.005 before normalization. The 25 ms limit is a
   candidate rule for the authors' 100 Hz pose stream, not a replacement
   for the prior camera-pair gate.
3. If the original RGB and depth timestamp indexes are retrieved, check
   that they are internally monotone and count how many frames are
   bracketed by adjacent poses at most 25 ms apart. Do not extrapolate or
   infer correspondence from video indices. Surviving intervals let us
   join the trajectory to images; the geometry control itself uses only
   the measured pose clock.
4. Take the same fixed body axis throughout, the color camera's optical
   forward axis (+z) mapped into the mocap frame by the source quaternion.
   Verify by an independent quaternion-vector computation; no axis search.
   Measure the maximum absolute change of the projected azimuth relative
   to the first frame in the published world XY plane, and the minimum
   projection length. Pilot requires at least 180 degrees and a minimum
   projection length greater than 0.2. Show or report the whole time
   series, not a picked closed loop. No physical parity or closure
   inference is part of this intake.
