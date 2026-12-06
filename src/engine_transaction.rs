//! Single-bundle transactions: validate privately, fsync one frame, then publish.
use super::*;
use crate::bundle::{TransactionOp, TransactionResult};
use crate::wal::TransactionChange;

impl Engine {
    /// Atomic, durable single-bundle transaction. The caller's exclusive Engine
    /// access serializes validation, WAL commit and publication with other writes.
    pub fn execute_transaction(
        &mut self,
        bundle_name: &str,
        ops: &[TransactionOp],
    ) -> Result<Vec<TransactionResult>, String> {
        if ops.len() > 10_000 {
            return Err("transaction exceeds 10000 operations; split the request".into());
        }
        let schema = self.schemas.get(bundle_name)
            .ok_or_else(|| format!("Bundle '{bundle_name}' not found"))?.clone();
        let source = self.bundle(bundle_name)
            .ok_or_else(|| format!("Bundle '{bundle_name}' not found"))?;
        // Same O(bundle size) staging bound as the old rollback snapshot, but
        // without exposing tentative writes or rebuilding the live store on failure.
        let mut staged = BundleStore::new(schema.clone());
        for record in source.records() { staged.insert(&record); }
        let mut changes = Vec::with_capacity(ops.len());
        let coerce = |record: &Record| -> Result<Record, String> {
            Ok(crate::types::coerce_record_to_schema(&schema, record)?
                .unwrap_or_else(|| record.clone()))
        };
        let make_key = |record: &Record| -> Record {
            schema.base_fields.iter().map(|f| (
                f.name.clone(), record.get(&f.name).cloned().unwrap_or(f.default.clone())
            )).collect()
        };
        for (i, op) in ops.iter().enumerate() {
            let step = (|| -> Result<TransactionChange, String> {
                let (key, record) = match op {
                    TransactionOp::Insert(record) => {
                        let record = coerce(record)?;
                        Self::require_base_fields(&schema, &record).map_err(|e| e.to_string())?;
                        let key = make_key(&record);
                        staged.delete(&key);
                        staged.insert(&record);
                        let after = staged.point_query(&key)
                            .ok_or("inserted record cannot be addressed by its base key")?;
                        (key, Some(after))
                    }
                    TransactionOp::Delete(key) => {
                        let key = coerce(key)?;
                        Self::require_base_fields(&schema, &key).map_err(|e| e.to_string())?;
                        if !staged.delete(&key) { return Err("record not found".into()); }
                        (key, None)
                    }
                    TransactionOp::Update { key, patches } => {
                        let key = coerce(key)?;
                        Self::require_base_fields(&schema, &key).map_err(|e| e.to_string())?;
                        let patches = coerce(patches)?;
                        let before = staged.point_query(&key).ok_or("record not found")?;
                        for f in &schema.base_fields {
                            if let Some(value) = patches.get(&f.name) {
                                if before.get(&f.name) != Some(value) {
                                    return Err(format!("cannot change base field '{}'; use delete and insert", f.name));
                                }
                            }
                        }
                        staged.update(&key, &patches);
                        (key.clone(), Some(staged.point_query(&key).ok_or("updated record not found")?))
                    }
                    TransactionOp::Increment { key, field, amount } => {
                        let key = coerce(key)?;
                        Self::require_base_fields(&schema, &key).map_err(|e| e.to_string())?;
                        if schema.base_fields.iter().any(|f| f.name == *field) {
                            return Err("cannot increment a base field; use delete and insert".into());
                        }
                        if !amount.is_finite() { return Err("increment amount must be finite".into()); }
                        let before = staged.point_query(&key).ok_or("record not found")?;
                        let value = match before.get(field) {
                            Some(Value::Integer(n)) if amount.fract() == 0.0 => {
                                if *amount < i64::MIN as f64 || *amount >= -(i64::MIN as f64) {
                                    return Err("integer increment out of range".into());
                                }
                                Value::Integer(n.checked_add(*amount as i64).ok_or("integer increment overflow")?)
                            }
                            Some(Value::Integer(n)) => Value::Float(*n as f64 + amount),
                            Some(Value::Float(n)) => Value::Float(n + amount),
                            // Preserve the existing increment initialization contract.
                            _ => Value::Float(*amount),
                        };
                        if matches!(value, Value::Float(n) if !n.is_finite()) {
                            return Err("increment result must be finite".into());
                        }
                        staged.update(&key, &[(field.clone(), value)].into());
                        (key.clone(), Some(staged.point_query(&key).ok_or("incremented record not found")?))
                    }
                };
                Ok(TransactionChange { key, record, sealed: false })
            })().map_err(|e| format!("op[{i}]: {e}"))?;
            changes.push(step);
        }
        if ops.is_empty() { return Ok(Vec::new()); }
        let logged: Vec<_> = changes.iter().map(|change| {
            let mut logged = change.clone();
            if let Some(record) = &change.record {
                if let Some(sealed) = Self::seal_for_log(&schema, record) {
                    logged.record = Some(sealed);
                    logged.sealed = true;
                }
            }
            logged
        }).collect();
        // The only fallible commit operation. No live state has changed yet.
        self.wal.commit_transaction(bundle_name, &logged)
            .map_err(|e| format!("transaction persistence failed: {e}"))?;
        let mut target = self.bundle_mut(bundle_name).expect("validated transaction bundle");
        apply_transaction(&mut target, &schema, &changes);
        self.query_cache.on_write(bundle_name);
        self.ops_since_checkpoint += ops.len() as u64;
        self.wal_entry_count += 1;
        self.wal_byte_count = fs::metadata(self.data_dir.join("gigi.wal"))
            .map(|m| m.len()).unwrap_or(self.wal_byte_count);
        // Maintenance must not turn a durable commit into an apparent failure.
        // The next ordinary write / explicit checkpoint performs maintenance.
        Ok(vec![TransactionResult::Ok; ops.len()])
    }
}

pub(super) fn apply_transaction(
    target: &mut BundleMut<'_>, schema: &BundleSchema, changes: &[TransactionChange],
) {
    for change in changes {
        target.delete(&change.key);
        if let Some(record) = &change.record {
            let plain;
            let record = if change.sealed {
                plain = Engine::unseal_from_log(schema, record);
                &plain
            } else { record };
            target.insert(record);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn failed_commit_is_not_published_and_does_not_reappear_on_restart() {
        let dir = tempfile::tempdir().unwrap();
        let mut engine = Engine::open(dir.path()).unwrap();
        engine.create_bundle(BundleSchema::new("tx").base(FieldDef::numeric("id"))).unwrap();
        let row: Record = [("id".into(), Value::Integer(1))].into();
        engine.wal.sync().unwrap();
        let before = fs::read(dir.path().join("gigi.wal")).unwrap();
        // Failure after a complete frame was written but before the fsync
        // acknowledgement: this is stronger than failing before any bytes.
        engine.wal.fail_next_transaction_after(usize::MAX);
        assert!(engine.execute_transaction("tx", &[TransactionOp::Insert(row.clone())])
            .unwrap_err().contains("injected"));
        assert_eq!(engine.point_query("tx", &row).unwrap(), None);
        assert_eq!(fs::read(dir.path().join("gigi.wal")).unwrap(), before);
        drop(engine);
        let mut engine = Engine::open(dir.path()).unwrap();
        assert_eq!(engine.point_query("tx", &row).unwrap(), None);
        engine.execute_transaction("tx", &[TransactionOp::Insert(row.clone())]).unwrap();
        drop(engine);
        let engine = Engine::open(dir.path()).unwrap();
        assert_eq!(engine.point_query("tx", &row).unwrap(), Some(row));
    }
}
