//! Fixture: a symmetry the observer breaks.
//!
//! Proof: docs/research/a-symmetry-the-observer-breaks-2026-12-02.md. A Jeffery orbit (oblate body,
//! aspect 0.56, simple shear) satisfies n(t + T/2) = Rz(pi) n(t). A camera tilted by tau about a
//! horizontal axis sees q = first two components of R(tau) n. Because Rz(pi) R(tau) Rz(pi)^-1 = R(-tau),
//! the line of q at time t + T/2 for the tau observer is the line of q at time t for the -tau observer.
//! Consequences pinned here, with events at a fixed projected phase:
//!   (a) an upright camera sees every half-period exactly equal;
//!   (b) the event set of -tau is the event set of tau shifted by exactly T/2;
//!   (c) the signed alternation is odd in tau, hence linear plus a cubic correction;
//!   (d) through the engine, COMPARE_PATHS finds the two recorded half-periods of the moment trace to be
//!       the same route for the upright camera and different routes for a tilted one, and the second half
//!       for tau is the same route as the first half for -tau.
use gigi::engine::Engine;
use gigi::parser::{execute, parse, ExecResult};
use gigi::types::{BundleSchema, FieldDef, Record, Value};

const P: f64 = 0.56;
const G: f64 = 0.23;
const PSI: f64 = 2.0;
const PHI_STAR: f64 = 0.4;

fn period() -> f64 {
    2.0 * std::f64::consts::PI * (1.0 + P * P) / (G * P)
}

fn n0() -> [f64; 3] {
    let (th, ph) = (45f64.to_radians(), 0.3f64);
    [th.sin() * ph.cos(), th.sin() * ph.sin(), th.cos()]
}

/// Closed-form Jeffery director: (a_x / p, a_y) rotates at w = g p / (1 + p^2), a_z is constant.
fn orbit(t: f64) -> [f64; 3] {
    let w = G * P / (1.0 + P * P);
    let n = n0();
    let (b0, y0) = (n[0] / P, n[1]);
    let (c, s) = ((w * t).cos(), (w * t).sin());
    let a = [P * (b0 * c + y0 * s), -b0 * s + y0 * c, n[2]];
    let r = (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt();
    [a[0] / r, a[1] / r, a[2] / r]
}

/// Rotation by tau about the horizontal axis at azimuth PSI (Rodrigues).
fn tilt(tau: f64, v: [f64; 3]) -> [f64; 3] {
    let k = [PSI.cos(), PSI.sin(), 0.0];
    let kv = k[0] * v[0] + k[1] * v[1];
    let cr = [k[1] * v[2], -k[0] * v[2], k[0] * v[1] - k[1] * v[0]];
    let (c, s) = (tau.cos(), tau.sin());
    [0, 1, 2].map(|i| v[i] * c + cr[i] * s + k[i] * kv * (1.0 - c))
}

fn seen(tau: f64, t: f64) -> [f64; 2] {
    let v = tilt(tau, orbit(t));
    [v[0], v[1]]
}

/// Zero when the projected line has phase PHI_STAR (mod pi); positive branch selects the line itself.
fn phase_fn(tau: f64, t: f64) -> f64 {
    let q = seen(tau, t);
    (2.0 * (q[1].atan2(q[0]) - PHI_STAR)).sin()
}

fn on_branch(tau: f64, t: f64) -> bool {
    let q = seen(tau, t);
    (2.0 * (q[1].atan2(q[0]) - PHI_STAR)).cos() > 0.0
}

fn events(tau: f64, t1: f64) -> Vec<f64> {
    let steps = 20_000;
    let dt = t1 / steps as f64;
    let mut out = Vec::new();
    for i in 0..steps {
        let (mut a, mut b) = (i as f64 * dt, (i + 1) as f64 * dt);
        let (fa, fb) = (phase_fn(tau, a), phase_fn(tau, b));
        if fa == 0.0 || fa.signum() == fb.signum() {
            continue;
        }
        for _ in 0..200 {
            let m = 0.5 * (a + b);
            if phase_fn(tau, a).signum() == phase_fn(tau, m).signum() { a = m } else { b = m }
        }
        let z = 0.5 * (a + b);
        if on_branch(tau, z) {
            out.push(z);
        }
    }
    out
}

/// Smoothly continued signed alternation: 2 (e1 - e0 - T/2) for the event pair continuing the upright e[1].
fn alternation(tau: f64) -> f64 {
    let t = period();
    let reference = events(0.0, 2.2 * t)[1];
    let e = events(tau, 2.2 * t);
    let k = (0..e.len() - 1)
        .min_by(|&i, &j| (e[i] - reference).abs().total_cmp(&(e[j] - reference).abs()))
        .unwrap();
    2.0 * (e[k + 1] - e[k] - t / 2.0)
}

#[test]
fn upright_camera_sees_equal_half_periods() {
    let t = period();
    let e = events(0.0, 2.2 * t);
    assert!(e.len() >= 4, "expected at least four events, got {}", e.len());
    for w in e.windows(2) {
        assert!((w[1] - w[0] - t / 2.0).abs() < 1e-9, "interval {} vs T/2 {}", w[1] - w[0], t / 2.0);
    }
}

#[test]
fn opposite_tilt_is_the_same_observer_half_a_period_later() {
    let t = period();
    for deg in [0.5f64, 2.0, 5.0] {
        let tau = deg.to_radians();
        let plus = events(tau, 2.2 * t);
        let minus = events(-tau, 2.2 * t);
        for m in &minus {
            let shifted = plus.iter().map(|p| (p + t / 2.0 - m).abs()).fold(f64::INFINITY, f64::min)
                .min(plus.iter().map(|p| (p - t / 2.0 - m).abs()).fold(f64::INFINITY, f64::min));
            assert!(shifted < 1e-9, "event {m} of -tau is not an event of tau shifted by T/2 (miss {shifted})");
        }
    }
}

#[test]
fn alternation_is_odd_and_linear_in_the_tilt() {
    let mut slopes = Vec::new();
    for deg in [0.25f64, 0.5, 1.0, 2.0] {
        let tau = deg.to_radians();
        let (a, b) = (alternation(tau), alternation(-tau));
        assert!(a != 0.0, "a tilted camera must alternate");
        assert!((a + b).abs() < 1e-9, "alternation must be odd: {a} + {b}");
        slopes.push(a / tau);
    }
    // linear plus cubic: the slope changes by O(tau^2), here under 0.1% between 0.25 and 2 degrees
    let rel = (slopes[3] - slopes[0]).abs() / slopes[0].abs();
    assert!(rel < 1e-3, "slope drifts by {rel}");
    assert!((slopes[1] - slopes[0]).abs() < (slopes[3] - slopes[0]).abs(), "drift must grow with tau");
}

// ---- through the engine ------------------------------------------------------------------------

fn half_bundle(engine: &mut Engine, name: &str, tau: f64, start: f64) {
    engine
        .create_bundle(
            BundleSchema::new(name)
                .base(FieldDef::categorical("key"))
                .fiber(FieldDef::numeric("t").with_unit("tick"))
                .fiber(FieldDef::numeric("p11").with_unit("unit"))
                .fiber(FieldDef::numeric("p22").with_unit("unit"))
                .fiber(FieldDef::numeric("p12").with_unit("unit")),
        )
        .unwrap();
    let half = period() / 2.0;
    let records: Vec<Record> = (0..=256)
        .map(|i| {
            let s = start + half * i as f64 / 256.0;
            let q = seen(tau, s);
            Record::from([
                ("key".into(), Value::Text(i.to_string())),
                ("t".into(), Value::Integer(i as i64)),
                ("p11".into(), Value::Float(q[0] * q[0])),
                ("p22".into(), Value::Float(q[1] * q[1])),
                ("p12".into(), Value::Float(q[0] * q[1])),
            ])
        })
        .collect();
    engine.batch_insert(name, &records).unwrap();
}

fn compare(engine: &mut Engine, left: &str, right: &str, tol: &str) -> Record {
    let q = format!(
        "COMPARE_PATHS {left} TO {right} ON (p11, p22, p12) ALONG t CHART above UNIT unit CLOCK_UNIT tick \
         TOLERANCE {tol} MAX_GAP 1;"
    );
    match execute(engine, &parse(&q).unwrap()).unwrap() {
        ExecResult::Rows(rows) => rows[0].clone(),
        other => panic!("expected rows, got {other:?}"),
    }
}

fn num(r: &Record, k: &str) -> f64 {
    match &r[k] {
        Value::Float(x) => *x,
        Value::Integer(x) => *x as f64,
        v => panic!("{k} is {v:?}"),
    }
}

#[test]
fn compare_paths_sees_the_halves_agree_upright_and_differ_tilted() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = Engine::open(dir.path()).unwrap();
    let half = period() / 2.0;
    let tau = 5f64.to_radians();
    half_bundle(&mut e, "upright_first", 0.0, 0.0);
    half_bundle(&mut e, "upright_second", 0.0, half);
    half_bundle(&mut e, "tilted_first", tau, 0.0);
    half_bundle(&mut e, "tilted_second", tau, half);
    half_bundle(&mut e, "mirror_first", -tau, 0.0);

    let upright = compare(&mut e, "upright_first", "upright_second", "0.000001");
    assert_eq!(upright["verdict"], Value::Text("within_tolerance".into()));
    assert!(num(&upright, "polyline_upper") < 1e-9, "upright halves differ by {}", num(&upright, "polyline_upper"));

    let tilted = compare(&mut e, "tilted_first", "tilted_second", "0.001");
    assert_eq!(tilted["verdict"], Value::Text("different".into()), "{tilted:?}");

    let swapped = compare(&mut e, "tilted_second", "mirror_first", "0.000001");
    assert_eq!(swapped["verdict"], Value::Text("within_tolerance".into()));
    assert!(num(&swapped, "polyline_upper") < 1e-9);
}
