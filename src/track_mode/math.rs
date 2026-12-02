use nalgebra::{linalg::{SymmetricEigen, SVD}, DMatrix};

pub const MAX_N: usize = 64;
pub const MAX_ENTRY: f64 = 1e12;
const DIAGNOSTIC_LIMIT: f64 = 1e-10;
const DECISION_MARGIN: f64 = 1e-8;
const SOLVER_EPS: f64 = 1e-15;
const SOLVER_STEPS: usize = 20_000;

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Options {
    pub from_rank: usize,
    pub count: usize,
    pub gap: f64,
    pub max_sin: f64,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Status {
    Matched,
    Ambiguous,
    Unresolved,
}

#[derive(Debug)]
pub struct Spectrum {
    pub values: Vec<f64>,
    pub residual: f64,
    pub orthogonality: f64,
    pub gap_cut: f64,
}

#[derive(Debug)]
pub struct Candidate {
    pub start: usize,
    pub end: usize,
    pub sines: Option<Vec<f64>>,
    pub max_sine: Option<f64>,
}

#[derive(Debug)]
pub struct Report {
    pub status: Status,
    pub reason: &'static str,
    pub left: Spectrum,
    pub right: Spectrum,
    pub candidates: Vec<Candidate>,
    pub winner: Option<usize>,
    pub reference_basis: Option<DMatrix<f64>>,
    pub target_basis: Option<DMatrix<f64>>,
}

pub fn track(
    left: DMatrix<f64>,
    right: DMatrix<f64>,
    metric: DMatrix<f64>,
    opts: Options,
) -> Result<Report, String> {
    let n = left.nrows();
    let end = opts.from_rank.checked_add(opts.count)
        .filter(|e| *e <= n && opts.count != 0)
        .ok_or("FROM_RANK and COUNT must select ranks in the reference spectrum")?;
    if !(1e-6..=0.25).contains(&opts.gap) || !(1e-5..=0.9999).contains(&opts.max_sin) {
        return Err("GAP must be in [1e-6,0.25] and MAX_SIN in [1e-5,0.9999]".into());
    }
    if !(2..=MAX_N).contains(&n) {
        return Err(format!("matrix dimension must be in 2..={MAX_N}"));
    }
    check_form(&left, n, "reference form")?;
    check_form(&right, n, "target form")?;
    check_form(&metric, n, "metric")?;
    let mscale = max_abs(&metric);
    if mscale < 1e-12 {
        return Err("metric scale below 1e-12; supply a suitably scaled positive definite metric".into());
    }
    let normalized = metric / mscale;
    let m_eig = eigen(normalized.clone())?.eigenvalues;
    let (min_m, max_m) = (m_eig.min(), m_eig.max());
    if !min_m.is_finite() || !max_m.is_finite() || min_m <= 0. || min_m < 1e-8 * max_m {
        return Err("metric must be positive definite with eigenvalue ratio at least 1e-8".into());
    }
    let l = normalized.cholesky().ok_or("metric Cholesky failed")?.l();
    let a = solve_operator(left, &l, mscale, opts.gap)?;
    let b = solve_operator(right, &l, mscale, opts.gap)?;
    let from = opts.from_rank..end;
    let (mut candidates, mut clear, mut borderline) = (Vec::new(), Vec::new(), false);
    let stable_left = !a.gap_boundary;
    if stable_left && !a.clusters.contains(&from) {
        return Err("FROM_RANK and COUNT must name one whole reference cluster; inspect the spectrum or adjust GAP".into());
    }
    let stable_partition = stable_left && !b.gap_boundary;
    let u = stable_left.then(|| a.basis.columns(from.start, opts.count).into_owned());
    for target in &b.clusters {
        let score = if stable_partition && target.len() == opts.count {
            let v = b.basis.columns(target.start, target.len()).into_owned();
            let score = subspace(u.as_ref().unwrap(), &v)?;
            if score.1 < opts.max_sin - DECISION_MARGIN {
                clear.push(candidates.len());
            } else if score.1 <= opts.max_sin + DECISION_MARGIN {
                borderline = true;
            }
            Some(score)
        } else {
            None
        };
        let (sines, max_sine) = score.map_or((None, None), |(s, m)| (Some(s), Some(m)));
        candidates.push(Candidate { start: target.start, end: target.end, sines, max_sine });
    }
    let (status, reason, winner) = if !stable_partition {
        (Status::Unresolved, "spectral_gap_boundary", None)
    } else if clear.len() > 1 {
        (Status::Ambiguous, "multiple_candidates_within_tolerance", None)
    } else if borderline {
        (Status::Unresolved, "shape_tolerance_boundary", None)
    } else if let Some(&i) = clear.first() {
        (Status::Matched, "one_candidate_within_tolerance", Some(i))
    } else {
        (Status::Unresolved, "no_equal_dimension_cluster_within_tolerance", None)
    };
    let lt = l.transpose();
    let to_chart = |basis: &DMatrix<f64>| -> Result<DMatrix<f64>, String> {
        lt.solve_upper_triangular(basis).map(|v| v / mscale.sqrt())
            .ok_or_else(|| "could not reconstruct the original-coordinate basis".into())
    };
    let reference_basis = u.as_ref().map(to_chart).transpose()?;
    let target_basis = winner.map(|i| {
        to_chart(&b.basis.columns(candidates[i].start, opts.count).into_owned())
    }).transpose()?;
    Ok(Report { status, reason, left: a.spectrum, right: b.spectrum, candidates, winner, reference_basis, target_basis })
}

fn max_abs(a: &DMatrix<f64>) -> f64 {
    a.iter().fold(0_f64, |m, v| m.max(v.abs()))
}

fn check_form(a: &DMatrix<f64>, n: usize, name: &str) -> Result<(), String> {
    if a.shape() != (n, n) || a.iter().any(|x| !x.is_finite() || x.abs() > MAX_ENTRY) {
        return Err(format!("{name} must be {n}x{n}, finite and bounded by {MAX_ENTRY}"));
    }
    if (0..n).any(|i| (i+1..n).any(|j| a[(i,j)] != a[(j,i)])) {
        return Err(format!("{name} must be symmetric"));
    }
    Ok(())
}

fn eigen(a: DMatrix<f64>) -> Result<SymmetricEigen<f64, nalgebra::Dyn>, String> {
    SymmetricEigen::try_new(a, SOLVER_EPS, SOLVER_STEPS)
        .ok_or_else(|| "symmetric eigensolver did not converge".into())
}

struct Solved {
    spectrum: Spectrum,
    basis: DMatrix<f64>,
    clusters: Vec<std::ops::Range<usize>>,
    gap_boundary: bool,
}

fn solve_operator(a: DMatrix<f64>, l: &DMatrix<f64>, mscale: f64, gap: f64) -> Result<Solved, String> {
    let n = a.nrows();
    // Right solve against L^T is a left solve after transposing.
    let l_inv_a = l.solve_lower_triangular(&a).ok_or("first metric solve failed")?;
    let c = l.solve_lower_triangular(&l_inv_a.transpose()).ok_or("second metric solve failed")?;
    let cm = max_abs(&c);
    let scale = if cm == 0. { 1. } else { cm };
    let c = c / scale;
    let symmetry = (&c - c.transpose()).norm() / c.norm().max(1.);
    if !symmetry.is_finite() || symmetry > DIAGNOSTIC_LIMIT {
        return Err("whitened symmetry diagnostic failed".into());
    }
    let c = (&c + c.transpose()) * 0.5;
    let eig = eigen(c.clone())?;
    let mut order: Vec<_> = (0..n).collect();
    order.sort_unstable_by(|&i, &j| eig.eigenvalues[i].total_cmp(&eig.eigenvalues[j]));
    let values: Vec<_> = order.iter().map(|&i| eig.eigenvalues[i]).collect();
    let basis = DMatrix::from_fn(n, n, |i, j| eig.eigenvectors[(i, order[j])]);
    let rhs = DMatrix::from_fn(n, n, |i, j| basis[(i,j)] * values[j]);
    let residual = (&c * &basis - rhs).norm() / c.norm().max(1.);
    let orthogonality = (basis.transpose() * &basis - DMatrix::identity(n, n)).norm();
    if !residual.is_finite() || residual > DIAGNOSTIC_LIMIT ||
        !orthogonality.is_finite() || orthogonality > DIAGNOSTIC_LIMIT {
        return Err("whitened eigenpair residual or orthogonality diagnostic failed".into());
    }
    let spectral_scale = values[0].abs().max(values[n-1].abs());
    let cut = gap * spectral_scale;
    let mut clusters = Vec::new();
    let mut gap_boundary = false;
    let mut start = 0;
    for i in 1..n {
        let distance = values[i] - values[i-1];
        if spectral_scale != 0. && (distance - cut).abs() <= DECISION_MARGIN * spectral_scale {
            gap_boundary = true;
        }
        if distance > cut {
            clusters.push(start..i);
            start = i;
        }
    }
    clusters.push(start..n);
    let physical = scale / mscale;
    let values: Vec<_> = values.into_iter().map(|x| x * physical).collect();
    if values.iter().any(|x| !x.is_finite()) || !(cut * physical).is_finite() {
        return Err("rescaled eigenvalues exceed numerical range".into());
    }
    Ok(Solved {
        spectrum: Spectrum { values, residual, orthogonality, gap_cut: cut * physical },
        basis, clusters, gap_boundary,
    })
}

fn subspace(
    left: &DMatrix<f64>,
    right: &DMatrix<f64>,
) -> Result<(Vec<f64>, f64), String> {
    let residual_sines = |u: &DMatrix<f64>, v: &DMatrix<f64>| -> Result<Vec<f64>, String> {
        let residual = u - v * (v.transpose() * u);
        let svd = SVD::try_new(residual, false, false, SOLVER_EPS, SOLVER_STEPS)
            .ok_or("subspace SVD did not converge")?;
        let mut values: Vec<_> = svd.singular_values.iter().copied().collect();
        if values.iter().any(|x| !x.is_finite() || *x > 1. + DIAGNOSTIC_LIMIT) {
            return Err("computed principal sines exceed numerical range".into());
        }
        values.iter_mut().for_each(|v| *v = v.min(1.));
        values.sort_unstable_by(f64::total_cmp);
        Ok(values)
    };
    let forward = residual_sines(left, right)?;
    let reverse = residual_sines(right, left)?;
    let worst = forward.last().unwrap().max(*reverse.last().unwrap());
    Ok((forward, worst))
}

#[cfg(test)]
#[path = "math_tests.rs"]
mod tests;
