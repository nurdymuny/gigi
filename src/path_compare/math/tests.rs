use super::*;

fn trace(points: &[[f64; 2]], clock_step: f64) -> Vec<Sample> {
    points
        .iter()
        .enumerate()
        .map(|(i, p)| Sample {
            clock: i as f64 * clock_step,
            point: p.to_vec(),
        })
        .collect()
}

fn exact_square(p: &[f64], q: &[f64]) -> u32 {
    p.iter()
        .zip(q)
        .map(|(a, b)| ((a - b) * (a - b)) as u32)
        .sum()
}

fn brute(left: &[Sample], right: &[Sample], i: usize, j: usize, cost: u32) -> u32 {
    let cost = cost.max(exact_square(&left[i].point, &right[j].point));
    if i + 1 == left.len() && j + 1 == right.len() {
        return cost;
    }
    [(1, 0), (0, 1), (1, 1)]
        .into_iter()
        .filter(|(di, dj)| i + di < left.len() && j + dj < right.len())
        .map(|(di, dj)| brute(left, right, i + di, j + dj, cost))
        .min()
        .unwrap()
}

#[test]
fn all_small_paths_match_independent_exhaustive_traversals() {
    let alphabet = [[0., 0.], [1., 0.], [0., 2.]];
    let mut paths = vec![];
    for a in alphabet {
        for b in alphabet {
            paths.push(trace(&[a, b], 1.));
            for c in alphabet {
                paths.push(trace(&[a, b, c], 1.));
            }
        }
    }
    for l in &paths {
        for r in &paths {
            let exact = f64::from(brute(l, r, 0, 0, 0)).sqrt();
            let output = compare(l.clone(), r.clone(), 1., 1.).unwrap();
            assert!(output.discrete.lower <= exact && exact <= output.discrete.upper);
            assert!(output.discrete.upper - output.discrete.lower < 1e-12);
            let witness = output.witness;
            assert_eq!((witness[0].0, witness[0].1), (0, 0));
            assert_eq!(
                (witness.last().unwrap().0, witness.last().unwrap().1),
                (l.len() - 1, r.len() - 1)
            );
            assert!(witness.len() <= l.len() + r.len() - 1);
            for w in witness.windows(2) {
                assert!(matches!(
                    (w[1].0 - w[0].0, w[1].1 - w[0].1),
                    (1, 0) | (0, 1) | (1, 1)
                ));
            }
            for (i, j, bound) in &witness {
                let d = f64::from(exact_square(&l[*i].point, &r[*j].point)).sqrt();
                assert!(bound.lower <= d && d <= bound.upper);
            }
            assert_eq!(
                witness[output.bottleneck_step].2.upper,
                output.discrete.upper
            );
        }
    }
}

#[test]
fn time_and_storage_order_are_not_shape() {
    let shape = [[0., 0.], [1., 2.], [2., 0.]];
    let left = trace(&shape, 1.);
    let mut right = trace(&shape, 4.);
    right.reverse();
    let output = compare(left, right, 0., 4.).unwrap();
    assert_eq!(
        output.discrete,
        Interval {
            lower: 0.,
            upper: 0.
        }
    );
    assert_eq!(output.verdict, Verdict::WithinTolerance);
    assert_eq!(output.right[2].clock - output.right[0].clock, 8.);
}

#[test]
fn coarse_sampling_does_not_claim_a_difference_on_the_same_line() {
    let left = trace(&[[0., 0.], [4., 0.]], 1.);
    let right = trace(&[[0., 0.], [2., 0.], [4., 0.]], 1.);
    let output = compare(left, right, 0.1, 1.).unwrap();
    assert!(output.discrete.lower > 1.9 && output.polyline.lower == 0.);
    assert_eq!(output.verdict, Verdict::Unresolved);
}

#[test]
fn interior_detour_and_reversal_are_detectable() {
    let line = trace(&[[0., 0.], [1., 0.], [2., 0.], [3., 0.], [4., 0.]], 1.);
    let detour = trace(&[[0., 0.], [1., 1.], [2., 2.5], [3., 1.], [4., 0.]], 1.);
    let reverse = trace(&[[4., 0.], [3., 0.], [2., 0.], [1., 0.], [0., 0.]], 1.);
    let answer = compare(line.clone(), detour, 0.6, 1.).unwrap();
    assert_eq!(answer.verdict, Verdict::Different);
    let answer = compare(line, reverse, 2., 1.).unwrap();
    assert_eq!(answer.verdict, Verdict::Different);
    assert!(answer.polyline.lower > 3.99);
}

#[test]
fn exact_clock_cap_passes_but_rounded_down_gap_at_cap_does_not() {
    let line = trace(&[[0., 0.], [1., 0.]], 1.);
    assert!(compare(line.clone(), line.clone(), 0., 1.).is_ok());
    let mut right = line.clone();
    right[0].clock = -f64::EPSILON / 4.;
    assert!(compare(line.clone(), right, 0., 1.)
        .unwrap_err()
        .contains("MAX_GAP"));
    let mut right = line.clone();
    right[1].clock = 100.;
    assert!(compare(line.clone(), right, 0., 1.)
        .unwrap_err()
        .contains("MAX_GAP"));
    let mut right = line.clone();
    right[1].clock = 0.;
    assert!(compare(line, right, 0., 1.)
        .unwrap_err()
        .contains("duplicate"));
}

#[test]
fn floating_point_near_a_budget_never_guesses() {
    let left = trace(&[[0., 0.], [1., 0.]], 1.);
    let right = trace(&[[0., 1.], [1., 1.]], 1.);
    for tolerance in [1_f64.next_down(), 1., 1_f64.next_up()] {
        let answer = compare(left.clone(), right.clone(), tolerance, 1.).unwrap();
        assert_eq!(answer.verdict, Verdict::Unresolved);
    }
    let tiny = trace(&[[0., 1e-200], [1., 1e-200]], 1.);
    let answer = compare(left, tiny, 0., 1.).unwrap();
    assert_ne!(answer.verdict, Verdict::WithinTolerance);
}
