# Observer-only follow-up

## Admission of experimental evidence

- Preserve the original stereo contract byte for byte. Do not truncate or shift exports, substitute a same-condition run, assign a 3D trajectory from a failed fit, or infer synchronization from an orientation plot.
- An author-supplied candidate must identify the original particle/condition and exact video pair (archive revision plus channel, filename and frame correspondence, or source hashes). A camera map also needs capture-frame IDs/timestamps and a calibrated map from camera pixels to the laboratory axes. A matched axis trace must state which native frames it represents, whether the axis sign was folded, and how the authors estimated it.
- Run the unchanged timing gates (matching correspondence, 7.5 Hz container check, independent shared flow-axis correlation with the full and thirds margins). A trace is not a waiver for a refused pair. Refuse gaps; do not fit a shift to get the desired geometry.
- Without an admissible source, report that the original 3D result is unresolved. Do not reuse its diagnostic reconstruction for an experimental observer claim.

## Exact observer control (not a substitute for the experiment)

Hold the same three-dimensional unit-vector path fixed, half of a small circle
at height h=0.32 (the previous planted open-in-3D control). Evaluate orthographic
views with tilt 0, 60, arccos(h), 80 and 90 degrees. The opening and closing
projected vectors share a line except at the singular view. Prediction:
the 3D line gap is constant, about 37.33 degrees; the projected arrow flips
below arccos(h), loses its starting direction at that angle, and returns
without a flip above it. Independently audit the projection by directly
forming the orthogonal projector instead of using the reduced formula.
The planted closed odd control must still flip in every nonvanishing view;
the edge-on view must refuse. Test the two projection degeneracies, and a
measured-data in-plane relabeling control separately (same view, not a moved
observer). Produce a static diagram and a machine-readable receipt.
