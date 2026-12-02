#[derive(Clone, Debug)]
pub struct Sample {
    pub clock: f64,
    pub point: Vec<f64>,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Interval {
    pub lower: f64,
    pub upper: f64,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Verdict {
    WithinTolerance,
    Different,
    Unresolved,
}

#[derive(Debug)]
pub struct Comparison {
    pub left: Vec<Sample>,
    pub right: Vec<Sample>,
    pub left_max_gap: f64,
    pub right_max_gap: f64,
    pub discrete: Interval,
    pub polyline: Interval,
    pub edge_upper: f64,
    pub verdict: Verdict,
    pub witness: Vec<(usize, usize, Interval)>,
    pub bottleneck_step: usize,
}

pub fn compare(
    mut left: Vec<Sample>,
    mut right: Vec<Sample>,
    tolerance: f64,
    max_gap: f64,
) -> Result<Comparison, String> {
    if !tolerance.is_finite() || tolerance < 0. {
        return Err("TOLERANCE must be finite and nonnegative".into());
    }
    if !max_gap.is_finite() || max_gap <= 0. {
        return Err("MAX_GAP must be finite and positive".into());
    }
    let d = left.first().map_or(0, |sample| sample.point.len());
    let left_max_gap = order(&mut left, d, max_gap, "left")?;
    let right_max_gap = order(&mut right, d, max_gap, "right")?;
    let width = right.len();
    let mut grid: Vec<Cell> = Vec::with_capacity(left.len() * width);
    for (i, a) in left.iter().enumerate() {
        for (j, b) in right.iter().enumerate() {
            let distance = distance(&a.point, &b.point);
            if (i, j) == (0, 0) {
                grid.push(Cell {
                    cost: distance,
                    previous: 0,
                });
                continue;
            }
            let predecessors = [
                (i > 0 && j > 0).then(|| (i - 1) * width + j - 1),
                (i > 0).then(|| (i - 1) * width + j),
                (j > 0).then(|| i * width + j - 1),
            ];
            let mut best_lower = f64::INFINITY;
            let mut best_upper = f64::INFINITY;
            let mut previous = 0;
            for p in predecessors.into_iter().flatten() {
                let cost = grid[p].cost;
                best_lower = best_lower.min(cost.lower);
                if cost.upper < best_upper {
                    best_upper = cost.upper;
                    previous = p;
                }
            }
            grid.push(Cell {
                cost: Interval {
                    lower: distance.lower.max(best_lower),
                    upper: distance.upper.max(best_upper),
                },
                previous,
            });
        }
    }
    let mut p = grid.len() - 1;
    let discrete = grid[p].cost;
    let mut witness = Vec::with_capacity(left.len() + right.len() - 1);
    loop {
        let (i, j) = (p / width, p % width);
        witness.push((i, j, distance(&left[i].point, &right[j].point)));
        if p == 0 {
            break;
        }
        p = grid[p].previous;
    }
    witness.reverse();
    let bottleneck_step = witness
        .iter()
        .position(|v| v.2.upper == discrete.upper)
        .expect("witness attains its dynamic-programming upper bound");
    let edge_upper = left
        .windows(2)
        .chain(right.windows(2))
        .map(|w| distance(&w[0].point, &w[1].point).upper)
        .fold(0., f64::max);
    let endpoints_lower = witness[0].2.lower.max(witness.last().unwrap().2.lower);
    let polyline = Interval {
        lower: (discrete.lower - edge_upper)
            .next_down()
            .max(0.)
            .max(endpoints_lower),
        upper: discrete.upper,
    };
    let verdict = if polyline.upper <= tolerance {
        Verdict::WithinTolerance
    } else if polyline.lower > tolerance {
        Verdict::Different
    } else {
        Verdict::Unresolved
    };
    Ok(Comparison {
        left,
        right,
        left_max_gap,
        right_max_gap,
        discrete,
        polyline,
        edge_upper,
        verdict,
        witness,
        bottleneck_step,
    })
}

struct Cell {
    cost: Interval,
    previous: usize,
}

fn order(samples: &mut [Sample], d: usize, cap: f64, side: &str) -> Result<f64, String> {
    if !(2..=MAX_SAMPLES).contains(&samples.len()) {
        return Err(format!(
            "{side} trace needs 2..={MAX_SAMPLES} records; got {}",
            samples.len()
        ));
    }
    if !(2..=MAX_DIMENSIONS).contains(&d) {
        return Err(format!("ON requires 2..={MAX_DIMENSIONS} coordinates"));
    }
    for s in samples.iter() {
        if !valid_number(s.clock) || s.point.len() != d || s.point.iter().any(|&x| !valid_number(x))
        {
            return Err(format!("{side} trace requires finite {d}-coordinate samples and clocks with absolute values <= 1e100"));
        }
    }
    samples.sort_unstable_by(|a, b| a.clock.total_cmp(&b.clock));
    let mut maximum: f64 = 0.;
    for w in samples.windows(2) {
        let (a, b) = (w[0].clock, w[1].clock);
        if a == b {
            return Err(format!(
                "{side} trace has duplicate clock {a}; provide unique acquisition times"
            ));
        }
        let gap = b - a;
        // Error-free TwoDiff: compare the exact difference when rounding landed on the cap.
        let a_virtual = b - gap;
        let b_virtual = gap + a_virtual;
        let error = (b - b_virtual) + (a_virtual - a);
        if gap > cap || (gap == cap && error > 0.) {
            return Err(format!("{side} trace clock gap between {a} and {b} (approximately {gap}) exceeds MAX_GAP {cap}; compare contiguous windows instead"));
        }
        maximum = maximum.max(gap);
    }
    Ok(maximum)
}

pub fn valid_number(x: f64) -> bool {
    x.is_finite() && x.abs() <= MAX_ABS
}

fn distance(a: &[f64], b: &[f64]) -> Interval {
    let (mut lo, mut hi) = (0., 0.);
    for (&x, &y) in a.iter().zip(b) {
        if x == y {
            continue;
        }
        let gap = (x - y).abs();
        let d_lo = gap.next_down().max(0.);
        let d_hi = gap.next_up();
        let sq_lo = (d_lo * d_lo).next_down().max(0.);
        let sq_hi = (d_hi * d_hi).next_up();
        lo = (lo + sq_lo).next_down().max(0.);
        hi = (hi + sq_hi).next_up();
    }
    if hi == 0. {
        Interval {
            lower: 0.,
            upper: 0.,
        }
    } else {
        Interval {
            lower: lo.sqrt().next_down().max(0.),
            upper: hi.sqrt().next_up(),
        }
    }
}

#[cfg(test)]
#[path = "math/tests.rs"]
mod tests;
pub const MAX_SAMPLES: usize = 512;
pub const MAX_DIMENSIONS: usize = 16;
pub const MAX_ABS: f64 = 1e100;
