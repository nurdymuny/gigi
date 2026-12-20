#![allow(dead_code)]
// Narrow interface for the pinned ICARUS module; unused data structures are
// copied from its types.rs only to compile the unmodified envelope module.
mod types {
    pub struct StateCoords {
        pub x: f64, pub y: f64, pub z: f64,
        pub vx: f64, pub vy: f64, pub vz: f64,
    }
    pub struct CapabilityRecord {
        pub state_hash: f64,
        pub x: f64, pub y: f64, pub z: f64,
        pub vx: f64, pub vy: f64, pub vz: f64,
        pub q0: f64, pub q1: f64, pub q2: f64, pub q3: f64,
        pub vx_max: f64, pub vy_max: f64, pub vz_max: f64,
        pub ang_rate_max: f64, pub thrust_margin: f64,
        pub regime: String, pub linearization_valid: bool, pub validated: bool,
    }
}
mod envelope;
mod wasserstein;

use envelope::{build_budget, classify_advisory, cone_radius, manifold_nyquist, AdvisoryLevel, Envelope};
use serde::{Deserialize, Serialize};
use std::io::{self, BufRead};
use wasserstein::Wasserstein1D;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Input { d: Option<f64>, age: Option<f64>, frequency: f64, recent: Vec<f64>, reference: Vec<f64> }

#[derive(Serialize)]
struct Output {
    aware: AdvisoryLevel, ablated: AdvisoryLevel, limited: bool,
    inflation: f64, w2: Option<f64>, rms_shift: Option<f64>, non_actuation: bool,
}

fn evaluate(x: Input) -> Output {
    let env = Envelope { v_max: 4.0, a_max: 2.0, jerk_max: 0.0, ang_rate_max: 0.0 };
    let radius = cone_radius(4.0, &env, 0.0);
    let (sampling, inflation) = manifold_nyquist(x.frequency, 1.0);
    let (unlimited, _) = manifold_nyquist(2.0, 1.0);
    let (aware, ablated) = match (x.d, x.age) {
        (Some(d), Some(age)) if d.is_finite() && age.is_finite() && d >= 0.0 && age >= 0.0 => (
            classify_advisory(&build_budget(radius*inflation, inflation, d, 4.0*age), &sampling, radius*inflation),
            classify_advisory(&build_budget(radius, 1.0, d, 4.0*age), &unlimited, radius),
        ),
        _ => (AdvisoryLevel::Observe, AdvisoryLevel::Observe),
    };
    let (w2, rms_shift) = if x.d.is_some() && x.recent.len() >= 5 && x.reference.len() >= 5 {
        let rms = |v: &[f64]| (v.iter().map(|t| t*t).sum::<f64>()/v.len() as f64).sqrt();
        (Some(Wasserstein1D::compute(&x.recent,&x.reference).expect("finite residuals")),
         Some((rms(&x.recent)-rms(&x.reference)).abs()))
    } else { (None,None) };
    Output { aware, ablated, limited: sampling.limited, inflation, w2, rms_shift, non_actuation: true }
}

fn main() {
    for line in io::stdin().lock().lines() {
        let input: Input = serde_json::from_str(&line.expect("read input")).expect("invalid study observation");
        println!("{}", serde_json::to_string(&evaluate(input)).expect("serialize output"));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn planted_rate_guard_and_ablation() {
        let x = |frequency| Input { d:Some(0.2), age:Some(0.05), frequency, recent:vec![0.2;5], reference:vec![0.2;5] };
        let good = evaluate(x(5.0));
        assert_eq!(good.aware, AdvisoryLevel::Confident);
        assert!(!good.limited);
        let low = evaluate(x(1.0));
        assert_eq!(low.aware, AdvisoryLevel::Observe);
        assert_eq!(low.ablated, AdvisoryLevel::Confident);
        assert!(low.limited && low.non_actuation);
    }
    #[test]
    fn planted_shift_and_missingness() {
        let x = Input { d:Some(2.0), age:Some(0.01), frequency:10.0, recent:vec![2.0;5], reference:vec![0.0;5] };
        assert_eq!(evaluate(x).w2,Some(2.0));
        let x = Input { d:None, age:Some(0.01), frequency:10.0, recent:vec![2.0;5], reference:vec![0.0;5] };
        let y = evaluate(x);
        assert_eq!(y.aware,AdvisoryLevel::Observe);
        assert!(y.w2.is_none());
    }
}
