use gigi::bundle::TransactionOp as Op;
use gigi::engine::Engine;
use gigi::types::{BundleSchema, FieldDef, Record, Value};

fn key(id: i64) -> Record {
    [("id".into(), Value::Integer(id))].into()
}
fn row(id: i64, n: i64) -> Record {
    [("id".into(), Value::Integer(id)), ("n".into(), Value::Integer(n))].into()
}
fn setup(path: &std::path::Path) -> Engine {
    let mut e = Engine::open(path).unwrap();
    e.create_bundle(BundleSchema::new("tx").base(FieldDef::numeric("id"))
        .fiber(FieldDef::numeric("n")).index("n")).unwrap();
    e
}

#[test]
fn committed_transaction_survives_restart() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = setup(dir.path());
    e.execute_transaction("tx", &[Op::Insert(row(1, 10)), Op::Insert(row(2, 20))]).unwrap();
    assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, 10)));
    drop(e);
    let e = Engine::open(dir.path()).unwrap();
    assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, 10)));
    assert_eq!(e.point_query("tx", &key(2)).unwrap(), Some(row(2, 20)));
}

#[test]
fn failed_transaction_changes_neither_memory_nor_wal() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = setup(dir.path());
    e.batch_insert("tx", &[row(1, 10), row(2, 20)]).unwrap();
    let before = std::fs::read(dir.path().join("gigi.wal")).unwrap();
    let failure = e.execute_transaction("tx", &[
        Op::Increment { key: key(1), field: "n".into(), amount: 8.0 },
        Op::Delete(key(2)), Op::Insert(row(3, 30)), Op::Delete(key(999)),
    ]).unwrap_err();
    assert!(failure.contains("record not found"), "{failure}");
    assert_eq!(std::fs::read(dir.path().join("gigi.wal")).unwrap(), before);
    assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, 10)));
    assert_eq!(e.point_query("tx", &key(2)).unwrap(), Some(row(2, 20)));
    assert_eq!(e.point_query("tx", &key(3)).unwrap(), None);
    drop(e);
    let e = Engine::open(dir.path()).unwrap();
    assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, 10)));
    assert_eq!(e.point_query("tx", &key(2)).unwrap(), Some(row(2, 20)));
    assert_eq!(e.point_query("tx", &key(3)).unwrap(), None);
}

#[test]
fn mixed_transaction_replays_once_and_preserves_indexes() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = setup(dir.path());
    e.batch_insert("tx", &[row(1, 10), row(2, 20)]).unwrap();
    e.execute_transaction("tx", &[
        Op::Increment { key: key(1), field: "n".into(), amount: 7.0 },
        Op::Update { key: key(1), patches: [("n".into(), Value::Integer(18))].into() },
        Op::Delete(key(2)), Op::Insert(row(3, 30)),
    ]).unwrap();
    for _ in 0..2 {
        drop(e);
        e = Engine::open(dir.path()).unwrap();
        assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, 18)));
        assert_eq!(e.point_query("tx", &key(2)).unwrap(), None);
        assert_eq!(e.point_query("tx", &key(3)).unwrap(), Some(row(3, 30)));
        assert!(e.range_query("tx", "n", &[Value::Integer(10)]).unwrap().is_empty());
        assert_eq!(e.range_query("tx", "n", &[Value::Integer(18)]).unwrap().len(), 1);
    }
}

#[test]
fn every_torn_transaction_prefix_is_atomic_and_followed_by_durable_commits() {
    let template = tempfile::tempdir().unwrap();
    let mut e = setup(template.path());
    e.batch_insert("tx", &[row(1, 10)]).unwrap();
    let prefix = std::fs::read(template.path().join("gigi.wal")).unwrap();
    e.execute_transaction("tx", &[Op::Insert(row(2, 20)), Op::Insert(row(3, 30))]).unwrap();
    drop(e);
    let full = std::fs::read(template.path().join("gigi.wal")).unwrap();
    assert!(full.len() > prefix.len(), "commit must write a WAL frame");
    for cut in prefix.len()..full.len() {
        let dir = tempfile::tempdir().unwrap();
        std::fs::write(dir.path().join("gigi.wal"), &full[..cut]).unwrap();
        let mut e = Engine::open(dir.path()).unwrap();
        assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, 10)), "cut {cut}");
        assert_eq!(e.point_query("tx", &key(2)).unwrap(), None, "cut {cut}");
        assert_eq!(e.point_query("tx", &key(3)).unwrap(), None, "cut {cut}");
        e.execute_transaction("tx", &[Op::Insert(row(4, 40))]).unwrap();
        drop(e);
        let e = Engine::open(dir.path()).unwrap();
        assert_eq!(e.point_query("tx", &key(2)).unwrap(), None, "cut {cut}");
        assert_eq!(e.point_query("tx", &key(3)).unwrap(), None, "cut {cut}");
        assert_eq!(e.point_query("tx", &key(4)).unwrap(), Some(row(4, 40)), "later commit at cut {cut}");
    }
}

#[test]
fn transaction_on_mmap_bundle_survives_both_replay_paths_and_snapshot() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = setup(dir.path());
    e.batch_insert("tx", &[row(1, 10), row(2, 20)]).unwrap();
    e.snapshot().unwrap();
    drop(e);
    let mut e = Engine::open_mmap(dir.path()).unwrap();
    e.execute_transaction("tx", &[
        Op::Delete(key(1)),
        Op::Increment { key: key(2), field: "n".into(), amount: 5.0 },
        Op::Insert(row(3, 30)),
    ]).unwrap();
    drop(e);
    for mmap in [true, false] {
        let e = if mmap { Engine::open_mmap(dir.path()) } else { Engine::open(dir.path()) }.unwrap();
        assert_eq!(e.point_query("tx", &key(1)).unwrap(), None);
        assert_eq!(e.point_query("tx", &key(2)).unwrap(), Some(row(2, 25)));
        assert_eq!(e.point_query("tx", &key(3)).unwrap(), Some(row(3, 30)));
    }
    let mut e = Engine::open_mmap(dir.path()).unwrap();
    e.snapshot().unwrap();
    drop(e);
    let e = Engine::open_mmap(dir.path()).unwrap();
    assert_eq!(e.point_query("tx", &key(1)).unwrap(), None);
    assert_eq!(e.point_query("tx", &key(2)).unwrap(), Some(row(2, 25)));
    assert_eq!(e.point_query("tx", &key(3)).unwrap(), Some(row(3, 30)));
}

#[test]
fn invalid_keys_and_overflow_refuse_before_commit() {
    let dir = tempfile::tempdir().unwrap();
    let mut e = setup(dir.path());
    e.batch_insert("tx", &[row(1, i64::MAX)]).unwrap();
    for bad in [
        Op::Insert([("n".into(), Value::Integer(10))].into()),
        Op::Update { key: key(1), patches: key(2) },
        Op::Increment { key: key(1), field: "n".into(), amount: 1.0 },
        Op::Increment { key: key(1), field: "id".into(), amount: 1.0 },
        Op::Increment { key: key(1), field: "n".into(), amount: f64::INFINITY },
    ] {
        let before = std::fs::read(dir.path().join("gigi.wal")).unwrap();
        assert!(e.execute_transaction("tx", &[Op::Insert(row(3, 30)), bad]).is_err());
        assert_eq!(std::fs::read(dir.path().join("gigi.wal")).unwrap(), before);
        assert_eq!(e.point_query("tx", &key(3)).unwrap(), None);
        assert_eq!(e.point_query("tx", &key(1)).unwrap(), Some(row(1, i64::MAX)));
    }
}

#[test]
fn encrypted_transaction_keeps_plaintext_out_of_wal_and_replays() {
    use gigi::crypto::GaugeKey;
    use gigi::types::{EncryptionMode, EncryptionSeedSource};
    let var = "GIGI_TRANSACTION_TEST_SEED";
    let seed_hex = "0101010101010101010101010101010101010101010101010101010101010101";
    std::env::set_var(var, seed_hex);
    let dir = tempfile::tempdir().unwrap();
    let mut schema = BundleSchema::new("vault").base(FieldDef::numeric("id"))
        .fiber(FieldDef::categorical("secret").with_encryption(EncryptionMode::Opaque))
        .with_seed_source(EncryptionSeedSource::Env(var.into()));
    schema.gauge_key = Some(GaugeKey::derive(&gigi::crypto::seed_from_hex(seed_hex).unwrap(), &schema.fiber_fields));
    let secret = "transaction-plaintext-must-never-appear-in-wal";
    let record: Record = [("id".into(), Value::Integer(1)), ("secret".into(), Value::Text(secret.into()))].into();
    let mut e = Engine::open(dir.path()).unwrap();
    e.create_bundle(schema).unwrap();
    e.execute_transaction("vault", &[Op::Insert(record.clone())]).unwrap();
    e.execute_transaction("vault", &[Op::Update { key: key(1), patches: [("secret".into(), Value::Text(secret.into()))].into() }]).unwrap();
    let bytes = std::fs::read(dir.path().join("gigi.wal")).unwrap();
    assert!(!bytes.windows(secret.len()).any(|window| window == secret.as_bytes()));
    drop(e);
    let e = Engine::open(dir.path()).unwrap();
    assert_eq!(e.point_query("vault", &key(1)).unwrap(), Some(record));
}
