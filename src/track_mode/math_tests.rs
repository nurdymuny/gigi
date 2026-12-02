use super::*;
use nalgebra::DVector;

fn diag(xs: &[f64]) -> DMatrix<f64> {
    DMatrix::from_diagonal(&DVector::from_column_slice(xs))
}

fn options() -> Options {
    Options { from_rank: 0, count: 2, gap: 1e-6, max_sin: 1e-3 }
}

fn close(a: f64, b: f64, at: f64) {
    assert!((a - b).abs() <= at, "{a} != {b}, tolerance {at}");
}

#[test]
fn basis_rotation_sign_and_permutation_leave_a_plane_unchanged() {
    let u = DMatrix::<f64>::identity(4, 4).columns(0, 2).into_owned();
    let rot = DMatrix::from_row_slice(2, 2, &[0.6, -0.8, 0.8, 0.6]);
    let v = &u * rot;
    let permute_and_flip = DMatrix::from_row_slice(2, 2, &[0., -1., 1., 0.]);
    let (sines, worst) = subspace(&v, &(&u * permute_and_flip)).unwrap();
    assert_eq!(sines.len(), 2);
    assert!(sines.iter().all(|s| *s < 1e-14), "{sines:?}");
    assert!(worst < 1e-14);
}

#[test]
fn principal_sines_match_two_analytic_tilts_including_a_tiny_one() {
    let u = DMatrix::identity(4, 4).columns(0, 2).into_owned();
    let (a, b) = (1e-10_f64, 0.42_f64);
    let v = DMatrix::from_row_slice(4, 2, &[a.cos(), 0., 0., b.cos(), a.sin(), 0., 0., b.sin()]);
    let (s, worst) = subspace(&u, &v).unwrap();
    close(s[0], a.sin(), 1e-15);
    close(s[1], b.sin(), 1e-15);
    close(worst, b.sin(), 1e-15);
    close(subspace(&v, &u).unwrap().1, worst, 1e-15);
}

#[test]
fn unchanged_doublet_can_be_overtaken_without_losing_identity() {
    let out = track(diag(&[-4., -4., -2., -2.]), diag(&[-2., -2., -4., -4.]),
                    DMatrix::identity(4, 4), options()).unwrap();
    assert_eq!(out.status, Status::Matched);
    let winner = &out.candidates[out.winner.unwrap()];
    assert_eq!((winner.start, winner.end), (2, 4));
    assert_eq!(out.right.values, [-4., -4., -2., -2.]);
    assert!(winner.max_sine.unwrap() < 1e-14);
    assert_eq!(out.candidates[0].max_sine.unwrap(), 1.);
    assert_eq!(out.reference_basis.unwrap().ncols(), 2);
    assert_eq!(out.target_basis.unwrap().ncols(), 2);
}

#[test]
fn congruence_with_a_dense_metric_preserves_rank_distance_and_physical_normalization() {
    let a = diag(&[-4., -4., -2., -2.]);
    let b = diag(&[-2., -2., -4., -4.]);
    let s = DMatrix::from_row_slice(4, 4, &[
        2., 0.3, 0.5, 0.,
        0., 1.5, 0., -0.1,
        0., 0., 0.8, 0.7,
        0., 0., 0., 1.2,
    ]);
    let mass = s.transpose() * &s;
    let out = track(s.transpose() * a * &s, s.transpose() * &b * &s, mass.clone(), options()).unwrap();
    assert_eq!(out.status, Status::Matched);
    let winner = &out.candidates[out.winner.unwrap()];
    assert_eq!((winner.start, winner.end), (2, 4));
    assert!(winner.max_sine.unwrap() < 1e-12);
    let w = out.target_basis.unwrap();
    assert!((w.transpose() * &mass * &w - DMatrix::identity(2, 2)).norm() < 1e-12);
    let q = s * w;
    assert!((&b * &q - q * -2.).norm() < 1e-12);
}

#[test]
fn isospectral_but_tilted_planes_are_not_called_the_same() {
    let a = diag(&[-4., -4., -2., -2.]);
    let r = DMatrix::from_row_slice(4, 4, &[
        0.6, 0., -0.8, 0., 0., 0.6, 0., -0.8,
        0.8, 0., 0.6, 0., 0., 0.8, 0., 0.6,
    ]);
    let out = track(a.clone(), &r * a * r.transpose(), DMatrix::identity(4, 4), options()).unwrap();
    assert_eq!(out.status, Status::Unresolved);
    assert!(out.winner.is_none());
    close(out.candidates[0].max_sine.unwrap(), 0.8, 5e-15);
    close(out.candidates[1].max_sine.unwrap(), 0.6, 5e-15);
}

#[test]
fn exact_merge_does_not_assign_a_rank_and_partial_reference_is_refused() {
    let a = diag(&[-4., -4., -2., -2.]);
    let b = diag(&[-3., -3., -3., -3.]);
    let out = track(a.clone(), b.clone(), DMatrix::identity(4, 4), options()).unwrap();
    assert_eq!(out.status, Status::Unresolved);
    assert_eq!(out.candidates.len(), 1);
    assert_eq!((out.candidates[0].start, out.candidates[0].end), (0, 4));
    assert!(out.candidates[0].max_sine.is_none() && out.target_basis.is_none() && out.winner.is_none());
    let err = track(a, b, DMatrix::identity(4, 4), Options { count: 1, ..options() }).unwrap_err();
    assert!(err.contains("whole"), "{err}");
}

#[test]
fn equally_acceptable_candidates_are_ambiguous_and_score_boundary_is_unresolved() {
    let a = diag(&[1., 2.]);
    let b = DMatrix::from_row_slice(2, 2, &[1.5, -0.5, -0.5, 1.5]);
    let from = Options { count: 1, max_sin: 0.8, ..options() };
    let out = track(a.clone(), b.clone(), DMatrix::identity(2, 2), from).unwrap();
    assert_eq!(out.status, Status::Ambiguous);
    assert!(out.winner.is_none());
    let cut = 1. / 2_f64.sqrt();
    for row in out.candidates {
        close(row.max_sine.unwrap(), cut, 1e-14);
    }
    let band = track(a, b, DMatrix::identity(2, 2), Options { max_sin: cut, ..from }).unwrap();
    assert_eq!(band.status, Status::Unresolved);
    assert!(band.winner.is_none());
}

#[test]
fn gap_boundary_and_invalid_metrics_refuse_confident_results() {
    let a = diag(&[0., 10.]);
    let b = diag(&[10. - 10. * options().gap, 10.]);
    let valid = Options { count: 1, ..options() };
    let out = track(a.clone(), b, DMatrix::identity(2, 2), valid).unwrap();
    assert_eq!(out.status, Status::Unresolved);
    assert_eq!(out.reason, "spectral_gap_boundary");
    for m in [diag(&[1., -1.]), diag(&[1., 1e-12])] {
        let err = track(a.clone(), a.clone(), m, valid).unwrap_err();
        assert!(err.contains("metric"), "{err}");
    }
}
