use gigi::engine::Engine;
use gigi::parser::{execute, parse, ExecResult};
use gigi::types::{BundleSchema, FieldDef, Record, Value};

const QUERY: &str = "TRACK_MODE l TO r ON h METRIC mass CHART lab OPERATOR stiffness FROM_RANK 0 COUNT 2 GAP 0.000001 MAX_SIN 0.001;";

fn rows(diagonal: &[f64; 4]) -> Vec<Record> {
    (0..4)
        .flat_map(|i| {
            (i..4).map(move |j| {
                Record::from([
                    ("vertex_a".into(), Value::Integer(i as i64)),
                    ("vertex_b".into(), Value::Integer(j as i64)),
                    ("h".into(), Value::Float(if i == j { diagonal[i] } else { 0. })),
                    ("mass".into(), Value::Float(if i == j { 1. } else { 0. })),
                ])
            })
        })
        .rev()
        .collect()
}

fn add(e: &mut Engine, name: &str, field: FieldDef, data: &[Record]) {
    e.create_bundle(
        BundleSchema::new(name)
            .base(FieldDef::numeric("vertex_a"))
            .base(FieldDef::numeric("vertex_b"))
            .fiber(field)
            .fiber(FieldDef::numeric("mass")),
    )
    .unwrap();
    e.batch_insert(name, data).unwrap();
}

fn run(e: &mut Engine, query: &str) -> Result<Vec<Record>, String> {
    match execute(e, &parse(query)?)? {
        ExecResult::Rows(rows) => Ok(rows),
        other => panic!("expected TRACK_MODE evidence rows, got {other:?}"),
    }
}

#[test]
fn native_reads_complete_forms_and_mmap_agrees_without_writing() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = Engine::open(dir.path()).unwrap();
    add(&mut e, "l", FieldDef::numeric("h"), &rows(&[-4., -4., -2., -2.]));
    add(&mut e, "r", FieldDef::numeric("h"), &rows(&[-2., -2., -4., -4.]));
    let right_rev = e.bundle("r").unwrap().mutation_counter();
    let got = run(&mut e, QUERY).unwrap();
    assert_eq!(got[0]["status"], Value::Text("matched".into()));
    assert_eq!(got[0]["target_start_rank"], Value::Integer(2));
    assert_eq!(got[0]["rank_change"], Value::Integer(2));
    assert_eq!(got[1]["selected"], Value::Bool(false));
    assert_eq!(got[2]["selected"], Value::Bool(true));
    assert_eq!(got.len(), 7);
    assert_eq!(e.bundle("r").unwrap().mutation_counter(), right_rev);
    e.snapshot().unwrap();
    drop(e);
    let mut e = Engine::open_mmap(dir.path()).unwrap();
    assert!(matches!(e.bundle("r"), Some(gigi::mmap_bundle::BundleRef::Overlay(_))));
    assert_eq!(run(&mut e, QUERY).unwrap(), got);
}

#[test]
fn refuses_incomplete_ambiguous_address_and_bad_metric() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = Engine::open(dir.path()).unwrap();
    let a = rows(&[1., 1., 2., 2.]);
    add(&mut e, "l", FieldDef::numeric("h"), &a);
    add(&mut e, "r", FieldDef::numeric("h"), &a);

    for (q, error) in [
        (QUERY.replace("COUNT 2", "COUNT 1"), "whole reference"),
        (QUERY.replace("COUNT 2", "COUNT 0"), "select ranks"),
        (QUERY.replace("FROM_RANK 0", "FROM_RANK 8"), "select ranks"),
        (QUERY.replace("GAP 0.000001", "GAP 0"), "GAP must be"),
        (QUERY.replace("MAX_SIN 0.001", "MAX_SIN 1"), "MAX_SIN in"),
        (QUERY.replace("TO r", "TO missing"), "No bundle: missing"),
        (QUERY.replace("ON h", "ON mass"), "fields must be distinct"),
        (QUERY.replace("MAX_SIN 0.001", "MAX_SIN 0.001 SOMETHING"), "Unexpected TRACK_MODE"),
    ] {
        let got = run(&mut e, &q).unwrap_err();
        assert!(
            got.contains(error),
            "{got}"
        );
    }
    let mut mismatch = a.clone();
    mismatch[0].insert("mass".into(), Value::Float(2.));
    let mut non_positive = a.clone();
    non_positive[0].insert("mass".into(), Value::Float(-1.));
    let mut lower = a.clone();
    lower[1].insert("vertex_a".into(), Value::Integer(3));
    lower[1].insert("vertex_b".into(), Value::Integer(2));
    let mut nonintegral = a.clone();
    nonintegral[1].insert("vertex_a".into(), Value::Float(2.5));
    let mut absent = a.clone();
    absent[0].remove("h");
    let mut overflow = a.clone();
    overflow[0].insert("h".into(), Value::Float(1e13));
    for (name, data, error) in [
        ("mismatch", mismatch, "same coordinate dimension and Gram metric"),
        ("lower", lower, "single upper-triangle record"),
        ("fractional", nonintegral, "must be an integer index"),
        ("missing_fiber", absent, "finite original number"),
        ("overflow", overflow, "bounded by"),
        ("missing_entry", a[..a.len()-1].to_vec(), "complete upper triangle"),
    ] {
        add(&mut e, name, FieldDef::numeric("h"), &data);
        let got = run(&mut e, &QUERY.replace("TO r", &format!("TO {name}"))).unwrap_err();
        assert!(got.contains(error), "{name}: {got}");
    }
    add(&mut e, "nspd", FieldDef::numeric("h"), &non_positive);
    let q = QUERY.replace("l TO r", "nspd TO nspd");
    assert!(run(&mut e, &q).unwrap_err().contains("positive definite"));
    add(&mut e, "default_h", FieldDef::numeric("h").with_default(Value::Float(0.)), &a);
    let q = QUERY.replace("TO r", "TO default_h");
    assert!(run(&mut e, &q).unwrap_err().contains("no default"));
}
