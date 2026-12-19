use gigi::engine::Engine;
use gigi::parser::{execute, parse, ExecResult};
use gigi::types::{BundleSchema, FieldDef, Record, Value};
use serde_json::json;
use std::f64::consts::PI;

fn encode(s: [usize; 3], l: usize) -> usize {
    (s[0] * l + s[1]) * l + s[2]
}

fn decode(s: usize, l: usize) -> [usize; 3] {
    [s / (l * l), (s / l) % l, s % l]
}

fn step(s: usize, axis: usize, l: usize, offset: isize) -> usize {
    let mut q = decode(s, l);
    q[axis] = (q[axis] as isize + offset).rem_euclid(l as isize) as usize;
    encode(q, l)
}

fn native_original(l: usize, a: &[[f64; 3]]) -> f64 {
    let mut engine = Engine::open_memory().expect("in-memory GIGI");
    engine
        .create_bundle(
            BundleSchema::new("probe")
                .base(FieldDef::numeric("vertex_a"))
                .base(FieldDef::numeric("vertex_b"))
                .fiber(FieldDef::numeric("a_e")),
        )
        .expect("bundle");
    let mut records = Vec::with_capacity(3 * a.len());
    for (s, row) in a.iter().enumerate() {
        for (i, value) in row.iter().enumerate() {
            let mut record = Record::new();
            record.insert("vertex_a".into(), Value::Integer(s as i64));
            record.insert("vertex_b".into(), Value::Integer(step(s, i, l, 1) as i64));
            record.insert("a_e".into(), Value::Float(*value));
            records.push(record);
        }
    }
    engine
        .batch_insert("probe", &records)
        .expect("complete edge records");
    let stmt = parse("HELICITY probe ON FIBER (a_e);").expect("HELICITY parse");
    let ExecResult::Rows(rows) = execute(&mut engine, &stmt).expect("HELICITY executes") else {
        panic!("expected measured row")
    };
    assert_eq!(rows.len(), 1);
    let row = &rows[0];
    assert_eq!(
        row.get("n_edges_used"),
        Some(&Value::Integer((3 * a.len()) as i64))
    );
    assert_eq!(row.get("n_cells"), Some(&Value::Integer(a.len() as i64)));
    match row.get("helicity") {
        Some(Value::Float(h)) => *h,
        other => panic!("missing measured helicity: {other:?}"),
    }
}

fn faces(l: usize, a: &[[f64; 3]]) -> Vec<[f64; 3]> {
    (0..a.len())
        .map(|s| {
            std::array::from_fn(|i| {
                let j = (i + 1) % 3;
                let k = (i + 2) % 3;
                a[s][j] + a[step(s, j, l, 1)][k] - a[step(s, k, l, 1)][j] - a[s][k]
            })
        })
        .collect()
}

// Only the address of the complementary existing face changes.
fn prototype(l: usize, a: &[[f64; 3]], omega: &[[f64; 3]], offset: isize) -> f64 {
    (0..a.len())
        .map(|s| {
            (0..3)
                .map(|i| a[s][i] * omega[step(s, i, l, offset)][i])
                .sum::<f64>()
        })
        .sum()
}

fn checked_values(l: usize, a: &[[f64; 3]]) -> [f64; 4] {
    let omega = faces(l, a);
    let reference = native_original(l, a);
    let original = prototype(l, a, &omega, 0);
    let corrected = prototype(l, a, &omega, 1);
    let wrong = prototype(l, a, &omega, -1);
    assert!((reference - original).abs() <= 1e-9 * reference.abs().max(1.0));
    [reference, original, corrected, wrong]
}

fn historical(name: &str, l: usize) -> (Vec<[f64; 3]>, f64) {
    let h = 2.0 * PI / l as f64;
    let field = (0..l * l * l)
        .map(|s| {
            let [x, y, z] = decode(s, l).map(|q| q as f64 * h);
            match name {
                "abc" => [
                    (z.sin() + y.cos()) * h,
                    (x.sin() + z.cos()) * h,
                    (y.sin() + x.cos()) * h,
                ],
                "right" => [0., x.sin() * h, x.cos() * h],
                "left" => [0., x.cos() * h, x.sin() * h],
                "unlinked" => [0., x.cos() * h, 0.],
                "zero" => [0.; 3],
                _ => panic!("unknown historical case"),
            }
        })
        .collect();
    let target = match name {
        "abc" => 12.0 * PI * PI * l as f64 * h.sin(),
        "right" => 16.0 * PI * PI,
        "left" => -16.0 * PI * PI,
        _ => 0.,
    };
    (field, target)
}

fn emit(name: &str, l: usize, phase: &str, v: [f64; 4]) {
    println!(
        "HELICITY_PAIRING_ROW {}",
        json!({"name":name,"L":l,"phase":phase,
        "native_original":v[0],"direct_original":v[1],"shifted":v[2],"backward":v[3]})
    );
}

fn add_gradient(l: usize, a: &[[f64; 3]], phi: &[f64]) -> Vec<[f64; 3]> {
    a.iter()
        .enumerate()
        .map(|(s, v)| std::array::from_fn(|i| v[i] + (phi[step(s, i, l, 1)] - phi[s])))
        .collect()
}

fn integer_fixture(l: usize, planted: bool) -> (Vec<[f64; 3]>, Vec<f64>) {
    let mut a = Vec::new();
    let mut phi = Vec::new();
    for s in 0..l * l * l {
        let [i, j, k] = decode(s, l).map(|q| q as i64);
        let (row, p) = if planted {
            (
                [0, 0, i64::from([i, j, k] == [0, 0, 0])],
                i64::from([i, j, k] == [1, 0, 0]),
            )
        } else {
            (
                [
                    (3 * i + 5 * j * k + 2 * k * k + 1) % 11 - 5,
                    (2 * j + 3 * i * k + i * i + 4) % 13 - 6,
                    (5 * k + 2 * i * j + 3 * j * j + 2) % 17 - 8,
                ],
                (i * j + 2 * j * k + 3 * k * i + i * i + 2) % 13 - 6,
            )
        };
        a.push(row.map(|x| x as f64));
        phi.push(p as f64);
    }
    (a, phi)
}

fn oblique(l: usize) -> (Vec<[f64; 3]>, Vec<f64>) {
    let (ks, aa, bb) = ([1., 2., 3.], [2., -1., 0.], [3., 6., -5.]);
    let h = 2. * PI / l as f64;
    let mut a = Vec::new();
    let mut phi = Vec::new();
    for s in 0..l * l * l {
        let coords = decode(s, l);
        let theta = h * (0..3).map(|i| ks[i] * coords[i] as f64).sum::<f64>();
        phi.push(theta.sin());
        a.push(std::array::from_fn(|i| {
            let end = theta + ks[i] * h;
            (aa[i] * (end.sin() - theta.sin()) + bb[i] * (theta.cos() - end.cos())) / ks[i]
        }));
    }
    (a, phi)
}

#[test]
fn registered_helicity_pairing() {
    for (name, l) in [
        ("abc", 16),
        ("abc", 24),
        ("abc", 32),
        ("abc", 48),
        ("right", 4),
        ("left", 4),
        ("unlinked", 4),
        ("zero", 4),
    ] {
        let (a, t) = historical(name, l);
        let v = checked_values(l, &a);
        emit(name, l, "base", v);
        assert!(
            v.iter().all(|x| (*x - t).abs() <= 1e-9 * t.abs().max(1.0)),
            "historical target"
        );
    }
    for (l, planted) in [(3, true), (4, false), (5, false)] {
        let name = if planted { "planted" } else { "dense-integer" };
        let (a, phi) = integer_fixture(l, planted);
        let g = add_gradient(l, &a, &phi);
        assert_eq!(faces(l, &a), faces(l, &g));
        let a_values = checked_values(l, &a);
        let g_values = checked_values(l, &g);
        emit(name, l, "base", a_values);
        emit(name, l, "gauge", g_values);
        assert_eq!(a_values[2], g_values[2]);
        if planted {
            assert_eq!(a_values, [0.; 4]);
            assert_eq!(g_values, [-1., -1., 0., 1.]);
        }
    }
    for l in [12, 24, 48] {
        let (a, phi) = oblique(l);
        let g = add_gradient(l, &a, &phi);
        let av = checked_values(l, &a);
        let gv = checked_values(l, &g);
        emit("oblique", l, "base", av);
        emit("oblique", l, "gauge", gv);
        assert!((av[2] - gv[2]).abs() <= 1e-10 * av[2].abs().max(1.0));
    }
}
