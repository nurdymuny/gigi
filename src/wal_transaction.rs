//! One CRC frame is the commit unit; incomplete frames have no visible effects.
use super::*;

pub(super) const OP_TRANSACTION: u8 = 0x10;
const MAX_TRANSACTION_BYTES: usize = 64 * 1024 * 1024;

#[derive(Debug, Clone)]
pub struct TransactionChange {
    pub key: Record,
    pub record: Option<Record>,
    pub sealed: bool,
}

impl WalWriter {
    #[cfg(test)]
    pub(crate) fn fail_next_transaction_after(&mut self, bytes: usize) {
        self.transaction_fail_after = Some(bytes);
    }

    pub fn commit_transaction(&mut self, bundle: &str, changes: &[TransactionChange]) -> io::Result<()> {
        if self.poisoned { return Err(io::Error::other("WAL is poisoned; restart and recover before writing")); }
        if changes.len() > 10_000 {
            return Err(io::Error::new(io::ErrorKind::InvalidInput, "transaction exceeds 10000 changes"));
        }
        let mut payload = Vec::new();
        write_string(&mut payload, bundle);
        payload.extend_from_slice(&(changes.len() as u32).to_le_bytes());
        for change in changes {
            encode_record_into(&mut payload, &change.key);
            payload.push(match (&change.record, change.sealed) {
                (None, _) => 0, (Some(_), false) => 1, (Some(_), true) => 2,
            });
            if let Some(record) = &change.record { encode_record_into(&mut payload, record); }
            if payload.len() > MAX_TRANSACTION_BYTES {
                return Err(io::Error::new(io::ErrorKind::InvalidInput, "transaction WAL payload exceeds 64 MiB"));
            }
        }
        let mut frame = Vec::with_capacity(payload.len() + 9);
        frame.extend_from_slice(&((payload.len() + 1) as u32).to_le_bytes());
        frame.push(OP_TRANSACTION);
        frame.extend_from_slice(&payload);
        let checksum = crc32(&frame[4..]);
        frame.extend_from_slice(&checksum.to_le_bytes());
        // Flush earlier (nontransactional) records before taking the rollback
        // offset. Transaction bytes bypass BufWriter, so Drop cannot reflush a
        // failed transaction after the file has been truncated.
        self.writer.flush()?;
        let file = self.writer.get_mut();
        let start = file.metadata()?.len();
        let result = (|| -> io::Result<()> {
            #[cfg(test)]
            if let Some(cut) = self.transaction_fail_after.take() {
                file.write_all(&frame[..cut.min(frame.len())])?;
                return Err(io::Error::other("injected transaction write failure"));
            }
            file.write_all(&frame)?;
            file.sync_all()
        })();
        if let Err(error) = result {
            let rollback = (|| -> io::Result<()> {
                let repair = OpenOptions::new().write(true).open(&self.path)?;
                repair.set_len(start)?;
                repair.sync_all()
            })();
            if let Err(cleanup) = rollback {
                self.poisoned = true;
                return Err(io::Error::other(format!(
                    "transaction commit outcome indeterminate: {error}; rollback failed: {cleanup}; WAL poisoned, restart required"
                )));
            }
            return Err(error);
        }
        self.entry_count += 1;
        Ok(())
    }
}

fn take<'a>(data: &'a [u8], pos: &mut usize, n: usize) -> io::Result<&'a [u8]> {
    let end = pos.checked_add(n).ok_or_else(|| io::Error::new(io::ErrorKind::InvalidData, "transaction length overflow"))?;
    let bytes = data.get(*pos..end).ok_or_else(|| io::Error::new(io::ErrorKind::InvalidData, "malformed transaction payload"))?;
    *pos = end;
    Ok(bytes)
}
fn u32_at(data: &[u8], pos: &mut usize) -> io::Result<usize> {
    Ok(u32::from_le_bytes(take(data, pos, 4)?.try_into().unwrap()) as usize)
}
fn string_at(data: &[u8], pos: &mut usize) -> io::Result<String> {
    let n = u32_at(data, pos)?;
    String::from_utf8(take(data, pos, n)?.to_vec()).map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))
}
fn record_at(data: &[u8], pos: &mut usize) -> io::Result<Record> {
    let n = u32_at(data, pos)?;
    let mut record = Record::new();
    for _ in 0..n {
        let key = string_at(data, pos)?;
        let value = match take(data, pos, 1)?[0] {
            0 => Value::Null,
            1 => Value::Integer(i64::from_le_bytes(take(data, pos, 8)?.try_into().unwrap())),
            2 => Value::Float(f64::from_le_bytes(take(data, pos, 8)?.try_into().unwrap())),
            3 => Value::Text(string_at(data, pos)?),
            4 => Value::Bool(take(data, pos, 1)?[0] != 0),
            5 => Value::Timestamp(i64::from_le_bytes(take(data, pos, 8)?.try_into().unwrap())),
            6 => {
                let n = u32_at(data, pos)?;
                let bytes = take(data, pos, n.checked_mul(8).ok_or_else(|| io::Error::new(io::ErrorKind::InvalidData, "vector length overflow"))?)?;
                Value::Vector(bytes.chunks_exact(8).map(|b| f64::from_le_bytes(b.try_into().unwrap())).collect())
            }
            7 => { let n = u32_at(data, pos)?; Value::Binary(take(data, pos, n)?.to_vec()) }
            _ => return Err(io::Error::new(io::ErrorKind::InvalidData, "unknown transaction value tag")),
        };
        record.insert(key, value);
    }
    Ok(record)
}

pub(super) fn decode(payload: &[u8]) -> io::Result<WalEntry> {
    let mut pos = 0;
    let bundle_name = string_at(payload, &mut pos)?;
    let count = u32_at(payload, &mut pos)?;
    if count > 10_000 || payload.len() > MAX_TRANSACTION_BYTES {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "transaction exceeds WAL limits"));
    }
    let mut changes = Vec::new();
    for _ in 0..count {
        let key = record_at(payload, &mut pos)?;
        let tag = take(payload, &mut pos, 1)?[0];
        let record = match tag {
            0 => None,
            1 | 2 => Some(record_at(payload, &mut pos)?),
            _ => return Err(io::Error::new(io::ErrorKind::InvalidData, "unknown transaction change tag")),
        };
        changes.push(TransactionChange { key, record, sealed: tag == 2 });
    }
    if pos != payload.len() { return Err(io::Error::new(io::ErrorKind::InvalidData, "trailing transaction payload bytes")); }
    Ok(WalEntry::Transaction { bundle_name, changes })
}

/// Reuse the reader's CRC/resynchronisation policy. Never append behind a torn
/// suffix: otherwise later acknowledged commits would be hidden at next replay.
/// Keep the original suffix for diagnosis; fail closed on unrecognised formats.
pub(super) fn recover_tail(path: &Path) -> io::Result<()> {
    if !path.exists() { return Ok(()); }
    let mut reader = WalReader::open(path)?;
    let len = reader.file.metadata()?.len();
    loop {
        let start = reader.file.stream_position()?;
        let torn = match reader.read_one() {
            Ok(Some(_)) => continue,
            Ok(None) => start < len,
            Err(e) if e.kind() == io::ErrorKind::UnexpectedEof => true,
            Err(e) if e.kind() == io::ErrorKind::InvalidData && e.to_string().contains("WAL CRC mismatch") => true,
            Err(e) => return Err(e),
        };
        if torn {
            reader.file.seek(SeekFrom::Start(start))?;
            let backup = path.with_extension(format!("wal.torn-{}", uuid::Uuid::new_v4()));
            let mut out = OpenOptions::new().create_new(true).write(true).open(&backup)?;
            io::copy(&mut reader.file, &mut out)?;
            out.sync_all()?;
            OpenOptions::new().write(true).open(path)?.set_len(start)?;
            OpenOptions::new().write(true).open(path)?.sync_all()?;
            eprintln!("WARNING: removed torn WAL suffix at {start}; original suffix saved to {}", backup.display());
        }
        return Ok(());
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn transaction_write_failure_rolls_back_bytes_and_allows_later_commit() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("gigi.wal");
        let mut writer = WalWriter::open(&path).unwrap();
        let row: Record = [("id".into(), Value::Integer(1))].into();
        let changes = [TransactionChange { key: row.clone(), record: Some(row), sealed: false }];
        writer.commit_transaction("tx", &changes).unwrap();
        let original = std::fs::read(&path).unwrap();
        for cut in [0, 20, usize::MAX] {
            writer.transaction_fail_after = Some(cut);
            let error = writer.commit_transaction("tx", &changes).unwrap_err().to_string();
            assert!(error.contains("injected"), "{error}");
            assert_eq!(std::fs::read(&path).unwrap(), original);
        }
        writer.commit_transaction("tx", &changes).unwrap();
        drop(writer);
        let entries = WalReader::open(&path).unwrap().read_all().unwrap();
        assert_eq!(entries.len(), 2);
    }
    #[test]
    fn transaction_decoder_refuses_malformed_payload_without_panicking() {
        for n in 0..80 { assert!(decode(&vec![0xff; n]).is_err()); }
    }

    #[test]
    fn transaction_codec_preserves_value_variants_and_refuses_oversized_count() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("gigi.wal");
        let mut writer = WalWriter::open(&path).unwrap();
        let key: Record = [("id".into(), Value::Integer(1))].into();
        let record: Record = [
            ("id".into(), Value::Integer(1)), ("float".into(), Value::Float(1.25)),
            ("text".into(), Value::Text("α".into())), ("bool".into(), Value::Bool(true)),
            ("clock".into(), Value::Timestamp(123)), ("vector".into(), Value::Vector(vec![1.0, 2.5])),
            ("binary".into(), Value::Binary(vec![0, 255, 9])), ("null".into(), Value::Null),
        ].into();
        let change = TransactionChange { key: key.clone(), record: Some(record.clone()), sealed: false };
        assert!(writer.commit_transaction("tx", &vec![change.clone(); 10_001]).is_err());
        assert_eq!(std::fs::metadata(&path).unwrap().len(), 0);
        writer.commit_transaction("tx", &[change]).unwrap();
        let entries = WalReader::open(&path).unwrap().read_all().unwrap();
        assert_eq!(entries.len(), 1);
        match &entries[0] {
            WalEntry::Transaction { bundle_name, changes } => {
                assert_eq!(bundle_name, "tx");
                assert_eq!(changes.len(), 1);
                assert_eq!(changes[0].key, key);
                assert_eq!(changes[0].record, Some(record));
            }
            other => panic!("wrong WAL entry: {other:?}"),
        }
    }

    #[test]
    fn transaction_append_does_not_overwrite_records_from_an_older_handle() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("gigi.wal");
        let mut old = WalWriter::open(&path).unwrap();
        let mut current = WalWriter::open(&path).unwrap();
        // Mirrors a boot-time Engine replacement: the new writer opens before
        // the old writer flushes its observability record. Operations themselves
        // are serialized; this does not promise concurrent multi-writer rollback.
        let schema = BundleSchema::new("tx").base(FieldDef::numeric("id"));
        old.log_create_bundle(&schema).unwrap();
        old.sync().unwrap();
        let prefix = std::fs::read(&path).unwrap();
        let row: Record = [("id".into(), Value::Integer(1))].into();
        current.commit_transaction("tx", &[TransactionChange { key: row.clone(), record: Some(row), sealed: false }]).unwrap();
        assert!(std::fs::read(&path).unwrap().starts_with(&prefix));
        drop(old);
        drop(current);
        let entries = WalReader::open(&path).unwrap().read_all().unwrap();
        assert_eq!(entries.len(), 2);
        assert!(matches!(entries[0], WalEntry::CreateBundle(_)));
        assert!(matches!(entries[1], WalEntry::Transaction { .. }));
    }
}
