use gigi::engine::Engine;
use gigi::parser::{execute, parse, ExecResult};
use gigi::types::{BundleSchema, FieldDef, Record, Value};

const QUERY: &str = "COMPARE_PATHS l TO r ON (x,y) ALONG t CHART rig UNIT mm CLOCK_UNIT tick TOLERANCE 0 MAX_GAP 8;";

fn add(engine: &mut Engine, name: &str, x: FieldDef, records: Vec<Record>) {
    engine
        .create_bundle(
            BundleSchema::new(name)
                .base(FieldDef::categorical("key"))
                .fiber(FieldDef::numeric("t").with_unit("tick"))
                .fiber(x)
                .fiber(FieldDef::numeric("y")),
        )
        .unwrap();
    engine.batch_insert(name, &records).unwrap();
}

fn row(id: usize, t: i64, x: i64, y: Option<i64>) -> Record {
    let mut row = Record::from([
        ("key".into(), Value::Text(id.to_string())),
        ("t".into(), Value::Integer(t)),
        ("x".into(), Value::Integer(x)),
    ]);
    if let Some(y) = y {
        row.insert("y".into(), Value::Integer(y));
    }
    row
}

fn seeded(engine: &mut Engine) {
    let field = || FieldDef::numeric("x").with_unit("mm");
    add(
        engine,
        "l",
        field(),
        vec![
            row(0, 2, 2, Some(0)),
            row(1, 0, 0, Some(0)),
            row(2, 1, 1, Some(1)),
        ],
    );
    add(
        engine,
        "r",
        field(),
        vec![
            row(0, 8, 1, Some(1)),
            row(1, 0, 0, Some(0)),
            row(2, 16, 2, Some(0)),
        ],
    );
}

fn run(engine: &mut Engine, query: &str) -> Result<Vec<Record>, String> {
    match execute(engine, &parse(query)?)? {
        ExecResult::Rows(rows) => Ok(rows),
        other => panic!("COMPARE_PATHS must return evidence rows, got {other:?}"),
    }
}

#[test]
fn native_query_reads_both_shapes_in_clock_order_and_replays_from_mmap() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = Engine::open(dir.path()).unwrap();
    seeded(&mut e);
    let revision = e.bundle("r").unwrap().mutation_counter();
    let heap = run(&mut e, QUERY).unwrap();
    assert_eq!(e.bundle("r").unwrap().mutation_counter(), revision);
    assert_eq!(heap[0]["verdict"], Value::Text("within_tolerance".into()));
    assert_eq!(heap[0]["left_duration"], Value::Float(2.));
    assert_eq!(heap[0]["right_duration"], Value::Float(16.));
    assert_eq!(heap[0]["polyline_upper"], Value::Float(0.));
    assert_eq!(heap[2]["right_point"], Value::Vector(vec![1., 1.]));
    assert_eq!(heap[2]["left_clock"], Value::Float(1.));
    assert_eq!(heap[2]["right_clock"], Value::Float(8.));
    e.snapshot().unwrap();
    drop(e);
    let mut mmap = Engine::open_mmap(dir.path()).unwrap();
    assert!(matches!(
        mmap.bundle("r"),
        Some(gigi::mmap_bundle::BundleRef::Overlay(_))
    ));
    assert_eq!(run(&mut mmap, QUERY).unwrap(), heap);
}

#[test]
fn refuses_contradictory_or_incomplete_inputs_without_partial_results() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = Engine::open(dir.path()).unwrap();
    seeded(&mut e);
    for (query, fragment) in [
        (QUERY.replace("UNIT mm", "UNIT cm"), "declares unit"),
        (QUERY.replace("(x,y)", "(x,x)"), "distinct"),
        (QUERY.replace("(x,y)", "(x,t)"), "distinct"),
        (QUERY.replace("TO r", "TO nowhere"), "No bundle: nowhere"),
        (QUERY.replace("MAX_GAP 8", "MAX_GAP 7"), "exceeds MAX_GAP"),
        (
            QUERY.replace("MAX_GAP 8", "MAX_GAP 8 SOMETHING"),
            "Unexpected",
        ),
    ] {
        let err = run(&mut e, &query).unwrap_err();
        assert!(
            err.to_lowercase().contains(&fragment.to_lowercase()),
            "{err}"
        );
    }
    for (name, x, records, expected) in [
        (
            "empty_y",
            FieldDef::numeric("x"),
            vec![row(0, 0, 0, None), row(1, 1, 1, Some(1))],
            "invalid measurement",
        ),
        (
            "default_x",
            FieldDef::numeric("x").with_default(Value::Float(0.)),
            vec![row(0, 0, 0, Some(0)), row(1, 1, 1, Some(1))],
            "no default",
        ),
        (
            "big_integer",
            FieldDef::numeric("x"),
            vec![
                row(0, 0, 9_007_199_254_740_993, Some(0)),
                row(1, 1, 1, Some(1)),
            ],
            "exactly representable integers",
        ),
        (
            "large",
            FieldDef::numeric("x"),
            (0..513).map(|i| row(i, i as i64, 0, Some(0))).collect(),
            "got 513",
        ),
    ] {
        add(&mut e, name, x, records);
        let err = run(&mut e, &QUERY.replace("TO r", &format!("TO {name}"))).unwrap_err();
        assert!(err.contains(expected), "{err}");
    }
}
