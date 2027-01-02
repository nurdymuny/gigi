//! `delta_1` — discrete codifferential `Form1 → Form0`.
//!
//! Adjoint of [`crate::lattice::dec::d_0`] under the L2 inner product
//! weighted by `dual_face_areas` (vertices) and the Hodge ratio
//! `l_e* / l_e` (edges). On a closed 2-manifold:
//!
//! ```text
//!     (delta_1 u)(v) = (1 / A_v*) *
//!         sum over edges e incident to v of [ sigma(e, v) * (l_e* / l_e) * u(e) ]
//! ```
//!
//! where:
//! - `sigma(e, v) = +1` if `v == edges[e].1` (head, matching the
//!   `d_0[e, v] = +1 ⇔ v is head` sign convention).
//! - `sigma(e, v) = -1` if `v == edges[e].0` (tail).
//! - With measured dual lengths, `l_e*` is the path across edge `e`.
//!   The diagonal weights define the discrete inner products above.
//!
//! On the unit C=1 cubed sphere, adjacent corners have dot product 1/3.
//! Thus `l_e = acos(1/3)`. The face centers lie on perpendicular axes,
//! so `l_e* = pi/2` and the **ratio** is approximately 1.276.
//!
//! For meshes supplying only dual areas the legacy estimate is
//! `(A_tail* + A_head*) / (2 l_e)`. At C=1 this gives about 1.276
//! for the length and 1.037 for the ratio. Endpoint areas alone do
//! not determine a geometric dual path.

use crate::lattice::dec::DecError;
use crate::lattice::LatticeWithMetric;

/// Discrete codifferential on a 1-form.
///
/// Preconditions:
/// - `u.len() == lwm.lattice().n_edges()`
/// - `lwm.edge_lengths()` non-empty with length `n_edges`.
/// - `lwm.dual_face_areas()` is `Some(_)` with length `n_vertices`.
///
/// Returns a `Vec<f64>` of length `n_vertices`, semantically a
/// `Form0`. The discrete Laplacian on 0-forms is `delta_1 ∘ d_0`; on
/// the constant input it is bit-identical zero (algebraic identity).
///
/// Errors:
/// - [`DecError::LengthMismatch`] with surface `"delta_1::u"`.
/// - [`DecError::EdgeLengthsMissing`] if `edge_lengths` is empty.
/// - [`DecError::DualFaceAreasMissing`] if `dual_face_areas` is None.
///
/// Stability: EVOLVING until gigi 0.1.0 tag.
/// Breaking changes only on minor version bumps (0.x → 0.(x+1)).
/// Patch versions (0.x.y → 0.x.(y+1)) are non-breaking on this surface.
pub fn delta_1(lwm: &LatticeWithMetric, u: &[f64]) -> Result<Vec<f64>, DecError> {
    let lat = lwm.lattice();
    let n_e = lat.n_edges();
    let n_v = lat.n_vertices;
    if u.len() != n_e {
        return Err(DecError::LengthMismatch {
            expected: n_e,
            actual: u.len(),
            surface: "delta_1::u",
        });
    }
    let dual = lwm.dual_face_areas().ok_or(DecError::DualFaceAreasMissing)?;
    let edge_lengths = lwm.edge_lengths();
    if edge_lengths.is_empty() {
        return Err(DecError::EdgeLengthsMissing);
    }

    // Accumulate signed flux contributions at each vertex.
    let mut acc = vec![0.0_f64; n_v];
    for (e, &(tail, head)) in lat.edges.iter().enumerate() {
        let weighted = super::edge_ratio(lwm, dual, e) * u[e];
        // sigma(e, head) = +1; sigma(e, tail) = -1.
        acc[head] += weighted;
        acc[tail] -= weighted;
    }
    // Divide by A_v* at each vertex.
    for v in 0..n_v {
        acc[v] /= dual[v];
    }
    Ok(acc)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::lattice::Lattice;

    fn full_metric_quad() -> LatticeWithMetric {
        let lat = Lattice::new(
            "q",
            4,
            vec![(0, 1), (1, 2), (2, 3), (3, 0)],
            vec![vec![0, 1, 2, 3]],
            None,
        );
        LatticeWithMetric::from_lattice_and_metric(
            lat,
            vec![1.0],
            vec![1.0; 4],
            Some(vec![1.0; 4]),
        )
    }

    #[test]
    #[serial_test::serial(gauge_registry)]
    fn delta_1_length_mismatch() {
        let lwm = full_metric_quad();
        let err = delta_1(&lwm, &[0.0]).unwrap_err();
        assert!(matches!(err, DecError::LengthMismatch { surface: "delta_1::u", .. }));
    }

    #[test]
    #[serial_test::serial(gauge_registry)]
    fn delta_1_missing_dual() {
        let lat = Lattice::new(
            "q",
            4,
            vec![(0, 1), (1, 2), (2, 3), (3, 0)],
            vec![vec![0, 1, 2, 3]],
            None,
        );
        let lwm = LatticeWithMetric::from_lattice_and_metric(lat, vec![1.0], vec![1.0; 4], None);
        let err = delta_1(&lwm, &[0.0; 4]).unwrap_err();
        assert_eq!(err, DecError::DualFaceAreasMissing);
    }

    #[test]
    #[serial_test::serial(gauge_registry)]
    fn delta_1_missing_edge_lengths() {
        let lat = Lattice::new(
            "q",
            4,
            vec![(0, 1), (1, 2), (2, 3), (3, 0)],
            vec![vec![0, 1, 2, 3]],
            None,
        );
        let lwm = LatticeWithMetric::from_lattice_and_metric(
            lat,
            vec![1.0],
            Vec::new(),
            Some(vec![1.0; 4]),
        );
        let err = delta_1(&lwm, &[0.0; 4]).unwrap_err();
        assert_eq!(err, DecError::EdgeLengthsMissing);
    }
}
