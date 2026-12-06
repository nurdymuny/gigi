//! Write-Ahead Log (WAL) for crash-safe persistence.
//!
//! Implements the durability guarantee: every mutation is logged
//! before being applied to the in-memory store.
//!
//! WAL format (per entry):
//!   [4 bytes: length] [1 byte: op_type] [payload] [4 bytes: CRC32]
//!
//! Op types:
//!   0x01 = INSERT
//!   0x02 = CREATE_BUNDLE (schema)
//!   0xFF = CHECKPOINT — two distinct jobs share this marker. The
//!   compaction path writes one after a successful snapshot (there
//!   it really does mean "all prior entries are in the data file");
//!   the auto-checkpoint cadence (`Engine::maybe_checkpoint`, every
//!   `checkpoint_interval` ops) writes one with an fsync and NO
//!   snapshot. Recovery therefore anchors on the FIRST checkpoint —
//!   the one whose snapshot was actually loaded — not the last.

use std::fs::{File, OpenOptions};
use std::io::{self, BufWriter, Read, Seek, SeekFrom, Write};
use std::path::Path;

use crate::types::{BundleSchema, FieldDef, FieldType, Record, Value};

const OP_INSERT: u8 = 0x01;
const OP_CREATE_BUNDLE: u8 = 0x02;
const OP_UPDATE: u8 = 0x03;
const OP_DELETE: u8 = 0x04;
const OP_DROP_BUNDLE: u8 = 0x05;
const OP_MEASUREMENT_OVERRIDE: u8 = 0x06;
const OP_CREATE_TRIGGER: u8 = 0x07;
const OP_DROP_TRIGGER: u8 = 0x08;
// TDD-HAL-II.4b: lattice + gauge-field durability ops. Gated on the
// `gauge` feature; the no-default-features build never emits or reads
// these bytes (the writer methods don't exist; the reader's match arm
// returns `Unknown WAL op` if a stray gauge-built WAL is opened by a
// no-default-features binary, which is the right loud-failure behavior).
#[cfg(feature = "gauge")]
const OP_LATTICE_DECLARE: u8 = 0x09;
#[cfg(feature = "gauge")]
const OP_GAUGE_FIELD_DECLARE: u8 = 0x0A;
// TDD-HAL-V.1: durable post-thermalization buffer snapshot for an
// already-declared GAUGE_FIELD. Spec — HALCYON_PART_V_SNAPSHOT_GATES.md
// §3 (P0) + Bee's locked decision D-V-A (explicit little-endian).
//
// Payload (all multi-byte fields little-endian, per D-V-A):
//   [u32 name_len][name_bytes]
//   [u8  group_tag]   SU2=0x01, SU3=0x02, U1=0x03, ZN=0x04(+u32 n)
//   [32 sha256_bytes] SHA-256 over the LE-encoded buffer bytes only;
//                     the same hash is the citation handle returned to
//                     the caller and the WAL-write receipt (D-V-C).
//   [u32 buf_len]     # of f64 entries (NOT byte count)
//   [buf_len * 8 buffer_bytes]   each f64 written via f64::to_le_bytes
//
// For SU(2) on the buckyball (90 edges × 4 floats/edge) the buffer
// portion alone is exactly 90*4*8 = 2880 bytes (matches spec §0). The
// total entry adds the 4-byte name-length prefix, name UTF-8, 1 group
// tag, 32 SHA bytes, and the 4-byte buffer length — about 41 bytes of
// framing for a single-character field name like "U".
//
// Replay (P1, follow-up gate) re-derives SHA-256 from the LE buffer
// bytes and compares against the payload's `sha256` field — that's the
// canonical citation handle and the integrity check both. The same
// hash lands in the WAL entry AND the Rows envelope returned to the
// caller (per locked decision D-V-C).
#[cfg(feature = "gauge")]
const OP_GAUGE_FIELD_SNAPSHOT: u8 = 0x0B;
// AURORA Phase 2: durable HAMILTONIAN_DECLARE record. Metadata-only
// (name, kind_tag, group_tag, registered_at). Emitted by
// `gauge::hamiltonian_registry::register()` when a `WalWriter` is
// supplied. Replay handling is OUT OF SCOPE for the Phase 2 workflow —
// the entry is persisted as audit / introspection, and host binaries
// must explicitly re-register at startup per the AURORA Q5 contract.
#[cfg(feature = "gauge")]
const OP_HAMILTONIAN_DECLARE: u8 = 0x0C;
// AURORA Phase 3: audit trail for SYMPLECTIC_FLOW integrator dispatch.
// Emitted ONCE per flow invocation (not per step) — the dispatch is
// invariant across steps within one invocation. Payload is a flat
// (path, factory_name, handle_name) triple; replay tools attribute
// energy/Casimir drift to the integrator family that produced it.
// Forward-stable: `path` is a `String` discriminant (e.g.
// `"bracket_step"`, `"stormer_verlet_kdk"`) so new integrator
// families append without breaking existing replay.
#[cfg(feature = "gauge")]
const OP_INTEGRATOR_CHOICE: u8 = 0x0D;
// IMAGINE coherence Phase 2: durable audit when the tame-metric
// fallback engages on a high-K bundle. Emitted by the
// `bundle_imagine_coherence` HTTP handler when
// `bundle.curvature_stats().mean()` exceeds the Phase 2 threshold and
// the caller did NOT pass an explicit `metric_curvature` override.
//
// Payload (all multi-byte fields little-endian):
//   [u32 bundle_name_len][bundle_name UTF-8 bytes]
//   [f64 original_k]
//   [f64 substituted_k]
//   [u64 timestamp_ms]
//
// Forward-compat: replay reads back into
// `WalEntry::ImagineFallback { bundle, original_k, substituted_k,
// timestamp_ms }`. Older binaries that don't recognize 0x0E hit the
// trailing `Unknown WAL op` match arm — but the loud failure is the
// right behavior for an unknown opcode (matches the gauge ops policy).
#[cfg(feature = "imagine")]
const OP_IMAGINE_FALLBACK: u8 = 0x0E;
/// An insert whose fiber values were sealed with the bundle's gauge key before
/// being written here. `OP_INSERT` means the opposite and still does: entries
/// written before 2026-09-20 carry plaintext and replay has to seal nothing.
const OP_INSERT_SEALED: u8 = 0x0F;
const OP_CHECKPOINT: u8 = 0xFF;

/// TDD-HAL-V.1: payload of a `OP_GAUGE_FIELD_SNAPSHOT` (0x0B) WAL
/// entry. Captures the post-thermalization link buffer of an already-
/// declared `GAUGE_FIELD` so the field survives a `gigi-stream`
/// restart (HALCYON_PART_V_SNAPSHOT_GATES.md §3, P0).
///
/// Encoding is explicit little-endian (Bee's locked decision D-V-A)
/// so the WAL is portable across architectures (x86_64 / aarch64).
/// `sha256` is computed over the LE-encoded `buffer` bytes — that is
/// the citation handle the Solves Vol. 4 chapter cites (D-V-C).
#[cfg(feature = "gauge")]
#[derive(Debug, Clone, PartialEq)]
pub struct GaugeFieldSnapshotPayload {
    /// The declared field's name. Must match a previously-declared
    /// `GAUGE_FIELD` at replay time (orphan-snapshot rejection lands
    /// in V.2; this struct is the wire format only).
    pub name: String,
    /// The group tag carried for validation. Replay (P1) errors loudly
    /// if it disagrees with the declared field's group — catches the
    /// snapshot-against-wrong-field bug.
    pub group: crate::gauge::Group,
    /// Row-major `(n_edges, repr_dim)` f64 buffer. For SU(2) on the
    /// buckyball this is 90 × 4 = 360 entries → 2880 bytes after
    /// LE encoding (spec §0).
    pub buffer: Vec<f64>,
    /// SHA-256 of the LE-encoded buffer bytes. Computed at encode
    /// time, re-verified at decode time. Same hash returned to the
    /// caller as the citation handle (D-V-C).
    pub sha256: [u8; 32],
}

#[cfg(feature = "gauge")]
impl GaugeFieldSnapshotPayload {
    /// Construct from a buffer; computes the SHA-256 over LE bytes.
    pub fn from_buffer(name: String, group: crate::gauge::Group, buffer: Vec<f64>) -> Self {
        let sha256 = Self::compute_buffer_sha256(&buffer);
        Self {
            name,
            group,
            buffer,
            sha256,
        }
    }

    /// SHA-256 over the canonical LE encoding of the buffer (each f64
    /// written via `f64::to_le_bytes`). This is the citation handle.
    pub fn compute_buffer_sha256(buffer: &[f64]) -> [u8; 32] {
        use sha2::{Digest, Sha256};
        let mut hasher = Sha256::new();
        for v in buffer {
            hasher.update(v.to_le_bytes());
        }
        hasher.finalize().into()
    }

    /// Serialize to little-endian bytes per locked decision D-V-A.
    pub fn to_le_bytes(&self) -> Vec<u8> {
        let mut out = Vec::with_capacity(
            4 + self.name.len() + 1 + 4 /* possible zn n */ + 32 + 4 + self.buffer.len() * 8,
        );
        // name (length-prefixed)
        out.extend_from_slice(&(self.name.len() as u32).to_le_bytes());
        out.extend_from_slice(self.name.as_bytes());
        // group tag (matches OP_GAUGE_FIELD_DECLARE encoding for symmetry)
        match self.group {
            crate::gauge::Group::SU2 => out.push(0x01),
            crate::gauge::Group::SU3 => out.push(0x02),
            crate::gauge::Group::U1 => out.push(0x03),
            crate::gauge::Group::ZN { n } => {
                out.push(0x04);
                out.extend_from_slice(&n.to_le_bytes());
            }
        }
        // sha256 (raw 32 bytes; not length-prefixed — fixed width)
        out.extend_from_slice(&self.sha256);
        // buffer (length-prefixed entry count, then LE f64 bytes)
        out.extend_from_slice(&(self.buffer.len() as u32).to_le_bytes());
        for v in &self.buffer {
            out.extend_from_slice(&v.to_le_bytes());
        }
        out
    }

    /// Parse from little-endian bytes (mirror of `to_le_bytes`).
    /// Does not verify the SHA-256 against the buffer — that's the
    /// replay path's job (V.2). This decoder accepts the bytes as
    /// written and surfaces any structural error as `InvalidData`.
    pub fn from_le_bytes(data: &[u8]) -> io::Result<Self> {
        let mut offset = 0usize;
        let name = read_string(data, &mut offset)?;
        if offset >= data.len() {
            return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "group tag"));
        }
        let group_tag = data[offset];
        offset += 1;
        let group = match group_tag {
            0x01 => crate::gauge::Group::SU2,
            0x02 => crate::gauge::Group::SU3,
            0x03 => crate::gauge::Group::U1,
            0x04 => {
                if offset + 4 > data.len() {
                    return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "ZN modulus"));
                }
                let n = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap());
                offset += 4;
                crate::gauge::Group::ZN { n }
            }
            bad => {
                return Err(io::Error::new(
                    io::ErrorKind::InvalidData,
                    format!("unknown gauge group tag: {bad:#x}"),
                ));
            }
        };
        if offset + 32 > data.len() {
            return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "sha256"));
        }
        let mut sha256 = [0u8; 32];
        sha256.copy_from_slice(&data[offset..offset + 32]);
        offset += 32;
        if offset + 4 > data.len() {
            return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "buffer len"));
        }
        let buf_len =
            u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
        offset += 4;
        if offset + buf_len * 8 > data.len() {
            return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "buffer bytes"));
        }
        let mut buffer = Vec::with_capacity(buf_len);
        for _ in 0..buf_len {
            let v = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
            offset += 8;
            buffer.push(v);
        }
        let _ = offset; // silence trailing-offset lint
        Ok(Self {
            name,
            group,
            buffer,
            sha256,
        })
    }
}

/// TDD-HAL-V.3: typed errors for the WAL replay path. Lifted out of the
/// `io::Error::new(InvalidData, …)` string soup so the snapshot-restore
/// gate has a structurally-checkable surface: integration tests match on
/// the variant, not on a substring of the Display impl.
///
/// Three variants land here for V.3:
///
/// - `OrphanedSnapshot(name)` — a `OP_GAUGE_FIELD_SNAPSHOT` entry for
///   `name` was seen during replay but no preceding
///   `OP_GAUGE_FIELD_DECLARE` for the same name reached the registry.
///   The replay aborts loudly rather than installing a buffer on top of
///   an undeclared field (where would the lattice come from?).
/// - `SnapshotGroupMismatch { name, expected, found }` — the snapshot
///   payload's group tag disagrees with the declared field's group. This
///   catches "snapshot against wrong field" corruption — e.g. a buffer
///   captured against a U(1) field somehow landing on an SU(2) field.
/// - `SnapshotChecksumMismatch { name }` — the SHA-256 the replay re-
///   derives from the LE-encoded buffer bytes disagrees with the
///   payload's stored `sha256`. The same hash is the citation handle
///   (Bee's locked decision D-V-C), so a mismatch means either the
///   buffer bytes or the sha256 field corrupted in flight; replay
///   refuses to install a buffer the citation no longer addresses.
///
/// The `From<WalError> for io::Error` impl below preserves the existing
/// `replay_gauge_substrate -> io::Result<()>` surface so the engine's
/// open path doesn't need a typed-error refactor for V.3.
#[cfg(feature = "gauge")]
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum WalError {
    /// `OP_GAUGE_FIELD_SNAPSHOT` for an unknown field — no preceding
    /// `OP_GAUGE_FIELD_DECLARE` for the same name reached the registry.
    OrphanedSnapshot(String),
    /// Snapshot payload's group tag disagrees with the declared field's
    /// group. Catches snapshot-against-wrong-field corruption.
    SnapshotGroupMismatch {
        /// Name of the field at replay time.
        name: String,
        /// Group of the declared field (from the registry handle).
        expected: crate::gauge::Group,
        /// Group tag carried in the snapshot payload (from the WAL).
        found: crate::gauge::Group,
    },
    /// Re-derived SHA-256 disagrees with the payload's stored hash.
    SnapshotChecksumMismatch {
        /// Name of the field whose snapshot failed checksum verification.
        name: String,
    },
}

#[cfg(feature = "gauge")]
impl std::fmt::Display for WalError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            WalError::OrphanedSnapshot(name) => write!(
                f,
                "WAL OP_GAUGE_FIELD_SNAPSHOT for field '{name}' has no preceding \
                 OP_GAUGE_FIELD_DECLARE — orphan snapshot, replay refuses to install"
            ),
            WalError::SnapshotGroupMismatch {
                name,
                expected,
                found,
            } => write!(
                f,
                "WAL OP_GAUGE_FIELD_SNAPSHOT for field '{name}' carries group {} \
                 but the declared field is {} — snapshot-against-wrong-field",
                found.label(),
                expected.label(),
            ),
            WalError::SnapshotChecksumMismatch { name } => write!(
                f,
                "WAL OP_GAUGE_FIELD_SNAPSHOT for field '{name}' fails SHA-256 \
                 re-derivation against payload.sha256 — buffer or hash \
                 corrupted in flight"
            ),
        }
    }
}

#[cfg(feature = "gauge")]
impl std::error::Error for WalError {}

#[cfg(feature = "gauge")]
impl From<WalError> for io::Error {
    fn from(e: WalError) -> Self {
        io::Error::new(io::ErrorKind::InvalidData, e.to_string())
    }
}

/// Reflected CRC-32C (Castagnoli) polynomial — the same constant the
/// original bit-serial loop used. The table rewrite below changes speed
/// only: output is byte-identical (pinned by `crc32c_known_answer_vectors`
/// and `crc32_matches_bitwise_oracle_on_random_payloads`).
const CRC32C_POLY: u32 = 0x82F6_3B78;

/// Slice-by-8 lookup tables, generated at compile time. `tables[0]` is the
/// classic single-byte table; `tables[t][b]` is the CRC contribution of a
/// byte `b` that sits `t` positions ahead in the 8-byte block.
const fn crc32c_tables() -> [[u32; 256]; 8] {
    let mut tables = [[0u32; 256]; 8];
    let mut i = 0usize;
    while i < 256 {
        let mut crc = i as u32;
        let mut j = 0;
        while j < 8 {
            crc = if crc & 1 != 0 {
                (crc >> 1) ^ CRC32C_POLY
            } else {
                crc >> 1
            };
            j += 1;
        }
        tables[0][i] = crc;
        i += 1;
    }
    let mut t = 1usize;
    while t < 8 {
        let mut i = 0usize;
        while i < 256 {
            let prev = tables[t - 1][i];
            tables[t][i] = (prev >> 8) ^ tables[0][(prev & 0xFF) as usize];
            i += 1;
        }
        t += 1;
    }
    tables
}

static CRC32C_TABLES: [[u32; 256]; 8] = crc32c_tables();

/// Streaming CRC-32C update on the RAW (pre-inversion) state. Callers seed
/// with `0xFFFF_FFFF`, feed slices in order, and finish with `!state` —
/// exactly equivalent to `crc32` over the concatenation, which is what lets
/// `write_entry` checksum `op || payload` without building a concat buffer.
fn crc32_update(mut crc: u32, data: &[u8]) -> u32 {
    let t = &CRC32C_TABLES;
    let mut chunks = data.chunks_exact(8);
    for chunk in &mut chunks {
        let lo = u32::from_le_bytes([chunk[0], chunk[1], chunk[2], chunk[3]]) ^ crc;
        let hi = u32::from_le_bytes([chunk[4], chunk[5], chunk[6], chunk[7]]);
        crc = t[7][(lo & 0xFF) as usize]
            ^ t[6][((lo >> 8) & 0xFF) as usize]
            ^ t[5][((lo >> 16) & 0xFF) as usize]
            ^ t[4][(lo >> 24) as usize]
            ^ t[3][(hi & 0xFF) as usize]
            ^ t[2][((hi >> 8) & 0xFF) as usize]
            ^ t[1][((hi >> 16) & 0xFF) as usize]
            ^ t[0][(hi >> 24) as usize];
    }
    for &byte in chunks.remainder() {
        crc = (crc >> 8) ^ t[0][((crc ^ byte as u32) & 0xFF) as usize];
    }
    crc
}

/// CRC32 (Castagnoli) — integrity checksum over a whole buffer. Same
/// polynomial, init, and final inversion as the original bit-serial
/// implementation; table-driven for speed.
fn crc32(data: &[u8]) -> u32 {
    !crc32_update(0xFFFF_FFFF, data)
}

/// WAL writer — appends entries to the log file.
pub struct WalWriter {
    writer: BufWriter<File>,
    path: std::path::PathBuf,
    entry_count: u64,
    /// Reusable payload encode buffer for the hot ops (insert/update/
    /// delete). Cleared (capacity retained) per record — kills the
    /// per-record Vec allocation churn on the batch-ingest path without
    /// changing a single on-disk byte.
    scratch: Vec<u8>,
    poisoned: bool,
    #[cfg(test)]
    transaction_fail_after: Option<usize>,
}

#[path = "wal_transaction.rs"]
mod transaction_persistence;
pub use transaction_persistence::TransactionChange;

impl WalWriter {
    /// Open (or create) a WAL file at the given path.
    pub fn open(path: &Path) -> io::Result<Self> {
        transaction_persistence::recover_tail(path)?;
        // Keep append semantics: startup can replace the Engine while the old
        // writer still has buffered observability records. A saved EOF cursor
        // would overwrite those records. Rollback uses a separate write handle
        // because Windows append-only handles cannot truncate.
        let file = OpenOptions::new().create(true).append(true).open(path)?;
        let entry_count = 0;
        Ok(Self {
            writer: BufWriter::new(file),
            path: path.to_path_buf(),
            entry_count,
            scratch: Vec::new(),
            poisoned: false,
            #[cfg(test)]
            transaction_fail_after: None,
        })
    }

    /// Log a CREATE_BUNDLE operation.
    pub fn log_create_bundle(&mut self, schema: &BundleSchema) -> io::Result<()> {
        let payload = encode_schema(schema);
        self.write_entry(OP_CREATE_BUNDLE, &payload)
    }

    /// Log an INSERT operation.
    pub fn log_insert(&mut self, bundle_name: &str, record: &Record) -> io::Result<()> {
        let mut buf = std::mem::take(&mut self.scratch);
        buf.clear();
        encode_insert_into(&mut buf, bundle_name, record);
        let res = self.write_entry(OP_INSERT, &buf);
        self.scratch = buf;
        res
    }

    /// Log an INSERT whose fiber values are already sealed.
    ///
    /// The caller is responsible for having sealed them; `Engine::seal_for_log`
    /// is the only thing that should be producing the record passed here.
    pub fn log_insert_sealed(&mut self, bundle_name: &str, record: &Record) -> io::Result<()> {
        let mut buf = std::mem::take(&mut self.scratch);
        buf.clear();
        encode_insert_into(&mut buf, bundle_name, record);
        let res = self.write_entry(OP_INSERT_SEALED, &buf);
        self.scratch = buf;
        res
    }

    /// Log an UPDATE operation (partial field update).
    pub fn log_update(
        &mut self,
        bundle_name: &str,
        key: &Record,
        patches: &Record,
    ) -> io::Result<()> {
        let mut buf = std::mem::take(&mut self.scratch);
        buf.clear();
        write_string(&mut buf, bundle_name);
        encode_record_into(&mut buf, key);
        encode_record_into(&mut buf, patches);
        let res = self.write_entry(OP_UPDATE, &buf);
        self.scratch = buf;
        res
    }

    /// Log a DELETE operation.
    pub fn log_delete(&mut self, bundle_name: &str, key: &Record) -> io::Result<()> {
        let mut buf = std::mem::take(&mut self.scratch);
        buf.clear();
        encode_insert_into(&mut buf, bundle_name, key); // reuse insert encoding for key
        let res = self.write_entry(OP_DELETE, &buf);
        self.scratch = buf;
        res
    }

    /// Log a DROP_BUNDLE operation.
    pub fn log_drop_bundle(&mut self, bundle_name: &str) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, bundle_name);
        self.write_entry(OP_DROP_BUNDLE, &payload)
    }

    /// Log a MeasurementOverride — measured data supersedes a completion.
    pub fn log_measurement_override(
        &mut self,
        bundle_name: &str,
        field: &str,
        key: &Record,
        old_completed_value: f64,
        old_confidence: f64,
        new_measured_value: f64,
        timestamp: u64,
    ) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, bundle_name);
        write_string(&mut payload, field);
        encode_record_into(&mut payload, key);
        payload.extend_from_slice(&old_completed_value.to_le_bytes());
        payload.extend_from_slice(&old_confidence.to_le_bytes());
        payload.extend_from_slice(&new_measured_value.to_le_bytes());
        payload.extend_from_slice(&timestamp.to_le_bytes());
        self.write_entry(OP_MEASUREMENT_OVERRIDE, &payload)
    }

    /// Log a checkpoint marker.
    pub fn log_checkpoint(&mut self) -> io::Result<()> {
        self.write_entry(OP_CHECKPOINT, &[])
    }

    /// Log a CREATE TRIGGER operation (Feature #9).
    pub fn log_create_trigger(
        &mut self,
        name: &str,
        bundle: &str,
        channel: &str,
        operation: &str,
        filter_str: Option<&str>,
    ) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, name);
        write_string(&mut payload, bundle);
        write_string(&mut payload, channel);
        write_string(&mut payload, operation);
        // Optional filter
        if let Some(f) = filter_str {
            payload.push(1);
            write_string(&mut payload, f);
        } else {
            payload.push(0);
        }
        self.write_entry(OP_CREATE_TRIGGER, &payload)
    }

    /// Log a DROP TRIGGER operation (Feature #9).
    pub fn log_drop_trigger(&mut self, name: &str) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, name);
        self.write_entry(OP_DROP_TRIGGER, &payload)
    }

    /// TDD-HAL-II.4b: log a LATTICE durable declaration. Payload is
    /// the canonical GQL re-emit form of the Lattice (the same string
    /// `Lattice::to_gql` produces). Replay uses `Lattice::from_gql` to
    /// reconstruct, so the WAL round-trip is bit-identical to the
    /// declaration the user wrote.
    #[cfg(feature = "gauge")]
    pub fn log_lattice_declare(&mut self, gql: &str) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, gql);
        self.write_entry(OP_LATTICE_DECLARE, &payload)
    }

    /// TDD-HAL-II.4b: log a GAUGE_FIELD durable declaration. Variant
    /// is metadata-only per Bee's locked decision 1: re-running the
    /// init recipe at replay produces a byte-identical buffer. Mutated
    /// buffers (post-HEATBATH_SWEEP) are a P1 follow-up via a
    /// separate `GAUGE_FIELD_CHECKPOINT` op; II.4b targets declaration
    /// durability only.
    ///
    /// Payload format:
    ///   - name (string)
    ///   - lattice_name (string)
    ///   - group_tag (u8) — 0x01 = SU2, 0x02 = SU3, 0x03 = U1, 0x04 = ZN
    ///   - if group_tag == ZN: modulus n (u32 LE)
    ///   - init_tag (u8) — 0x01 = Identity, 0x02 = HaarRandom, 0x03 = FromField
    ///   - if init_tag == HaarRandom: seed_present (u8) + optional u64 LE
    ///   - if init_tag == FromField: source name (string)
    ///   - if init_tag == Identity: nothing (seed_present = 0 always)
    #[cfg(feature = "gauge")]
    pub fn log_gauge_field_declare(
        &mut self,
        name: &str,
        lattice_name: &str,
        group: crate::gauge::Group,
        init_kind: &crate::gauge::GaugeFieldInit,
        init_seed: Option<u64>,
    ) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, name);
        write_string(&mut payload, lattice_name);
        match group {
            crate::gauge::Group::SU2 => payload.push(0x01),
            crate::gauge::Group::SU3 => payload.push(0x02),
            crate::gauge::Group::U1 => payload.push(0x03),
            crate::gauge::Group::ZN { n } => {
                payload.push(0x04);
                payload.extend_from_slice(&n.to_le_bytes());
            }
        }
        match init_kind {
            crate::gauge::GaugeFieldInit::Identity => {
                payload.push(0x01);
            }
            crate::gauge::GaugeFieldInit::HaarRandom => {
                payload.push(0x02);
                match init_seed {
                    Some(s) => {
                        payload.push(1);
                        payload.extend_from_slice(&s.to_le_bytes());
                    }
                    None => payload.push(0),
                }
            }
            crate::gauge::GaugeFieldInit::FromField(src) => {
                payload.push(0x03);
                write_string(&mut payload, src);
            }
            // INIT FLUX (2026-07-16): U(1)-only bundle materialization —
            // PERSIST is rejected at declaration, so a flux init can
            // never legitimately reach the WAL declaration encoder. No
            // byte tag is allocated (the WAL format is unchanged);
            // surface a typed refusal instead of writing a corrupt entry.
            crate::gauge::GaugeFieldInit::FluxRandom
            | crate::gauge::GaugeFieldInit::FluxUniform => {
                return Err(io::Error::new(
                    io::ErrorKind::InvalidData,
                    "INIT FLUX gauge fields are not WAL-persistable (the \
                     materialized theta bundle is the durable artifact)",
                ));
            }
            // INIT FROM BUNDLE (2026-07-18): the chosen per-edge buffer is
            // the real state and PERSIST is rejected at declaration, so a
            // FROM_BUNDLE init can never legitimately reach the WAL
            // declaration encoder. No byte tag is allocated (the WAL format
            // is unchanged); surface a typed refusal like INIT FLUX does.
            crate::gauge::GaugeFieldInit::FromBundle(_) => {
                return Err(io::Error::new(
                    io::ErrorKind::InvalidData,
                    "INIT FROM BUNDLE gauge fields are not WAL-persistable via \
                     the declaration tuple (the chosen per-edge buffer is the \
                     state; PERSIST is rejected at declaration)",
                ));
            }
        }
        self.write_entry(OP_GAUGE_FIELD_DECLARE, &payload)
    }

    /// TDD-HAL-V.1: log a post-thermalization GAUGE_FIELD buffer
    /// snapshot. Payload is the explicit little-endian encoding of
    /// `GaugeFieldSnapshotPayload` per locked decision D-V-A; the
    /// payload's `sha256` field is computed over the LE buffer bytes
    /// at construction time and is the citation handle the replay
    /// path re-verifies against (D-V-C).
    #[cfg(feature = "gauge")]
    pub fn log_gauge_field_snapshot(
        &mut self,
        payload: &GaugeFieldSnapshotPayload,
    ) -> io::Result<()> {
        let bytes = payload.to_le_bytes();
        self.write_entry(OP_GAUGE_FIELD_SNAPSHOT, &bytes)
    }

    /// AURORA Phase 2: log a HAMILTONIAN_DECLARE record. Metadata-only
    /// — `(name, kind_tag, group_tag, registered_at)`. Replay handling
    /// is deferred to a follow-up workflow; this is currently audit /
    /// introspection only.
    ///
    /// Payload format (all multi-byte fields little-endian):
    ///   [u32 name_len][name_bytes]
    ///   [u32 kind_tag_len][kind_tag_bytes]
    ///   [u32 group_tag_len][group_tag_bytes]
    ///   [u64 registered_at]
    #[cfg(feature = "gauge")]
    pub fn log_hamiltonian_declare(
        &mut self,
        name: &str,
        kind_tag: &str,
        group_tag: &str,
        registered_at: u64,
    ) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, name);
        write_string(&mut payload, kind_tag);
        write_string(&mut payload, group_tag);
        payload.extend_from_slice(&registered_at.to_le_bytes());
        self.write_entry(OP_HAMILTONIAN_DECLARE, &payload)
    }

    /// AURORA Phase 3: log an `INTEGRATOR_CHOICE` record. Emitted once
    /// per `SYMPLECTIC_FLOW` invocation, after capability dispatch
    /// resolves and before the integrator loop opens. Diagnostic only —
    /// replay does not re-execute (per the same forward-compat policy
    /// as `HamiltonianDeclare`).
    ///
    /// Payload format (all multi-byte fields little-endian):
    ///   [u32 path_len][path_bytes]
    ///   [u32 factory_name_len][factory_name_bytes]
    ///   [u32 handle_name_len][handle_name_bytes]
    #[cfg(feature = "gauge")]
    pub fn log_integrator_choice(
        &mut self,
        path: &str,
        factory_name: &str,
        handle_name: &str,
    ) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, path);
        write_string(&mut payload, factory_name);
        write_string(&mut payload, handle_name);
        self.write_entry(OP_INTEGRATOR_CHOICE, &payload)
    }

    /// IMAGINE coherence Phase 2: log an `IMAGINE_FALLBACK` record.
    /// Emitted by the `bundle_imagine_coherence` HTTP handler when the
    /// tame-metric fallback engages (bundle K mean exceeds the
    /// configured threshold and the caller did not pass an explicit
    /// `metric_curvature` override). Diagnostic only — replay does not
    /// re-execute the fallback decision; the audit is for downstream
    /// consumers (Marcella's confidence routing, operator dashboards)
    /// to know which trajectories were integrated on a substituted
    /// geometry instead of the literal substrate metric.
    ///
    /// Payload format (all multi-byte fields little-endian):
    ///   [u32 bundle_name_len][bundle_name_bytes]
    ///   [f64 original_k]
    ///   [f64 substituted_k]
    ///   [u64 timestamp_ms]
    #[cfg(feature = "imagine")]
    pub fn log_imagine_fallback(
        &mut self,
        bundle: &str,
        original_k: f64,
        substituted_k: f64,
        timestamp_ms: u64,
    ) -> io::Result<()> {
        let mut payload = Vec::new();
        write_string(&mut payload, bundle);
        payload.extend_from_slice(&original_k.to_le_bytes());
        payload.extend_from_slice(&substituted_k.to_le_bytes());
        payload.extend_from_slice(&timestamp_ms.to_le_bytes());
        self.write_entry(OP_IMAGINE_FALLBACK, &payload)
    }

    /// Sync the WAL to disk (fsync).
    pub fn sync(&mut self) -> io::Result<()> {
        if self.poisoned { return Err(io::Error::other("WAL is poisoned; restart required")); }
        self.writer.flush()?;
        self.writer.get_ref().sync_all()
    }

    pub fn entry_count(&self) -> u64 {
        self.entry_count
    }

    fn write_entry(&mut self, op: u8, payload: &[u8]) -> io::Result<()> {
        if self.poisoned { return Err(io::Error::other("WAL is poisoned; restart required")); }
        let total_len = 1 + payload.len(); // op + payload
        let len_bytes = (total_len as u32).to_le_bytes();

        // Stream the CRC over op then payload — equivalent to crc32 of the
        // concatenation, with no intermediate entry buffer. On-disk bytes
        // are identical: [len][op][payload][crc].
        let state = crc32_update(0xFFFF_FFFF, &[op]);
        let checksum = !crc32_update(state, payload);

        self.writer.write_all(&len_bytes)?;
        self.writer.write_all(&[op])?;
        self.writer.write_all(payload)?;
        self.writer.write_all(&checksum.to_le_bytes())?;
        self.entry_count += 1;
        Ok(())
    }
}

/// WAL reader — replays entries from a log file.
/// How far past a corrupt record to look for a real boundary before
/// concluding the tail is genuinely torn. 64 MiB is far more than any
/// plausible single-write tear; the 2026-08-12 gap was 4 bytes.
const RESYNC_SCAN_LIMIT: u64 = 64 * 1024 * 1024;
/// Consecutive clean records required to accept a candidate offset. Eight
/// makes a coincidental CRC-32C match at a false boundary vanishingly
/// unlikely, so resync cannot invent structure out of damaged bytes.
const RESYNC_CONFIRM_RECORDS: usize = 8;
/// Upper bound on a single entry's declared length while resynchronising —
/// a corrupt length field must not send the scanner off the end.
const MAX_WAL_ENTRY_LEN: usize = 512 * 1024 * 1024;

pub struct WalReader {
    file: File,
}

/// A single WAL entry.
#[derive(Debug, Clone)]
pub enum WalEntry {
    /// Atomic after-images, published only after the whole frame passes CRC.
    Transaction { bundle_name: String, changes: Vec<TransactionChange> },
    CreateBundle(BundleSchema),
    Insert {
        bundle_name: String,
        record: Record,
    },
    /// Same as `Insert`, but the record's fiber values are sealed with the
    /// bundle's gauge key. Replay must unseal before handing it to the store.
    /// A separate variant rather than a flag so the compiler names every site
    /// that has to decide what to do about it.
    InsertSealed {
        bundle_name: String,
        record: Record,
    },
    Update {
        bundle_name: String,
        key: Record,
        patches: Record,
    },
    Delete {
        bundle_name: String,
        key: Record,
    },
    DropBundle(String),
    /// A measured value overrides a previously completed (predicted) value.
    MeasurementOverride {
        bundle_name: String,
        field: String,
        key: Record,
        old_completed_value: f64,
        old_confidence: f64,
        new_measured_value: f64,
        timestamp: u64,
    },
    Checkpoint,
    /// Feature #9: Trigger definition persisted to WAL.
    CreateTrigger {
        name: String,
        bundle: String,
        channel: String,
        operation: String,
        filter_str: Option<String>,
    },
    /// Feature #9: Drop a trigger by name.
    DropTrigger(String),
    /// TDD-HAL-II.4b: durable LATTICE declaration. Payload is the
    /// canonical GQL re-emit form; replay parses it via
    /// `Lattice::from_gql` and installs the result in
    /// `lattice::registry`.
    #[cfg(feature = "gauge")]
    LatticeDeclare {
        /// Canonical GQL re-emit (whitespace-stable, see
        /// `Lattice::to_gql`).
        gql: String,
    },
    /// TDD-HAL-II.4b: durable GAUGE_FIELD declaration. Metadata-only
    /// (Bee's locked decision 1) — buffer is re-materialized via
    /// `SU2GaugeField::new(name, lattice, init_kind, init_seed)` at
    /// replay time, which produces a byte-identical buffer for the
    /// SU(2)+Haar+seed path and an identity buffer for the Identity
    /// path.
    #[cfg(feature = "gauge")]
    GaugeFieldDeclare {
        name: String,
        lattice_name: String,
        group: crate::gauge::Group,
        init_kind: crate::gauge::GaugeFieldInit,
        init_seed: Option<u64>,
    },
    /// TDD-HAL-V.1: durable post-thermalization buffer snapshot for an
    /// already-declared `GAUGE_FIELD`. Payload is the LE-encoded
    /// `GaugeFieldSnapshotPayload`; replay (P1, follow-up gate) installs
    /// `payload.buffer` into the live handle after re-deriving SHA-256
    /// from the LE bytes and comparing against `payload.sha256`.
    #[cfg(feature = "gauge")]
    GaugeFieldSnapshot(GaugeFieldSnapshotPayload),
    /// AURORA Phase 2: durable HAMILTONIAN_DECLARE record. Metadata-
    /// only — declares that a `HamiltonianFactory` named `name`
    /// (with `kind_tag` / `group_tag`) was registered at
    /// `registered_at`. Replay handling is deferred to a follow-up
    /// workflow; the host binary must explicitly re-register at
    /// startup per the AURORA Q5 contract.
    #[cfg(feature = "gauge")]
    HamiltonianDeclare {
        name: String,
        kind_tag: String,
        group_tag: String,
        registered_at: u64,
    },
    /// AURORA Phase 3: which integrator path `SYMPLECTIC_FLOW`
    /// selected for one invocation. Emitted once at flow entry,
    /// after capability dispatch and before the integrator loop.
    /// `path` is a discriminant string (`"bracket_step"` |
    /// `"stormer_verlet_kdk"`); new families append without breaking
    /// existing replay (forward-compat skip-unknown applies on
    /// older binaries).
    #[cfg(feature = "gauge")]
    IntegratorChoice {
        path: String,
        factory_name: String,
        handle_name: String,
    },
    /// IMAGINE coherence Phase 2: durable audit when the tame-metric
    /// fallback engages. Records the bundle name, the original K mean
    /// that triggered the fallback, the substituted (tame) K actually
    /// fed to the integrator, and a unix millisecond timestamp.
    /// Diagnostic only — replay does not re-execute the decision.
    #[cfg(feature = "imagine")]
    ImagineFallback {
        bundle: String,
        original_k: f64,
        substituted_k: f64,
        timestamp_ms: u64,
    },
}

impl WalReader {
    /// Open an existing WAL file for reading.
    pub fn open(path: &Path) -> io::Result<Self> {
        let file = File::open(path)?;
        Ok(Self { file })
    }

    /// Read all valid entries from the WAL.
    pub fn read_all(&mut self) -> io::Result<Vec<WalEntry>> {
        self.file.seek(SeekFrom::Start(0))?;
        let mut entries = Vec::new();
        loop {
            match self.read_one() {
                Ok(Some(entry)) => entries.push(entry),
                Ok(None) => break,
                Err(e) if e.kind() == io::ErrorKind::UnexpectedEof => break,
                Err(e) => return Err(e),
            }
        }
        Ok(entries)
    }

    /// Streaming replay — calls `f` for each entry without buffering the entire WAL.
    /// Stops at EOF or an UnexpectedEof error (truncated final entry is silently ignored).
    /// Returns Err on CRC failures or other I/O errors.
    pub fn replay<F>(&mut self, mut f: F) -> io::Result<()>
    where
        F: FnMut(WalEntry) -> io::Result<()>,
    {
        self.file.seek(SeekFrom::Start(0))?;
        loop {
            match self.read_one() {
                Ok(Some(entry)) => f(entry)?,
                Ok(None) => break,
                Err(e) if e.kind() == io::ErrorKind::UnexpectedEof => break,
                Err(e) => return Err(e),
            }
        }
        Ok(())
    }

    /// Read the next entry, stepping over corrupt records when — and only
    /// when — intact records follow.
    ///
    /// **TDD-DUR W5.** A CRC mismatch used to abort replay, and the caller
    /// (`Engine::finish_wal_replay_prefix`) turned that abort into `Ok(())`
    /// and kept only the prefix. That is right for a torn final write from a
    /// crash and wrong for corruption in the middle of a file, and nothing
    /// distinguished the two.
    ///
    /// On 2026-08-12 a 1.35 GB production WAL had one bad record about 90%
    /// through. Every restart silently discarded the 390 records after it —
    /// including a force-verified id_verification, four Stripe webhook-dedup
    /// rows, three chat conversations, an onboarding token and an audit row.
    /// None had expired. Four had no expiry at all.
    ///
    /// Now a mismatch triggers a bounded forward scan for a real record
    /// boundary, confirmed by `RESYNC_CONFIRM_RECORDS` consecutive clean
    /// records so a chance CRC hit cannot fake one. Found: skip the damaged
    /// span, log it loudly, keep reading. Not found: the tail really is torn,
    /// and the error propagates exactly as before.
    fn read_one(&mut self) -> io::Result<Option<WalEntry>> {
        loop {
            let start = self.file.stream_position()?;
            match self.read_one_raw() {
                Err(e)
                    if e.kind() == io::ErrorKind::InvalidData
                        && e.to_string().contains("WAL CRC mismatch") =>
                {
                    match self.resync_after(start)? {
                        Some(next) => {
                            eprintln!(
                                "  WARNING: corrupt WAL record at byte {start}; \
                                 resynchronised at {next} ({} bytes skipped) — \
                                 records after the damage are being replayed, \
                                 not discarded",
                                next - start
                            );
                            self.file.seek(SeekFrom::Start(next))?;
                            continue;
                        }
                        None => return Err(e),
                    }
                }
                other => return other,
            }
        }
    }

    /// Scan forward from just after a corrupt record for a byte offset where
    /// `RESYNC_CONFIRM_RECORDS` consecutive records parse and checksum
    /// cleanly. Returns `None` if no such point exists within
    /// `RESYNC_SCAN_LIMIT` — which is the genuine torn-tail case.
    fn resync_after(&mut self, bad_start: u64) -> io::Result<Option<u64>> {
        let file_len = self.file.metadata()?.len();
        let scan_end = file_len.min(bad_start.saturating_add(RESYNC_SCAN_LIMIT));
        if bad_start + 1 >= scan_end {
            return Ok(None);
        }

        let window_len = (scan_end - (bad_start + 1)) as usize;
        let mut window = vec![0u8; window_len];
        self.file.seek(SeekFrom::Start(bad_start + 1))?;
        self.file.read_exact(&mut window)?;

        for cand in 0..window_len.saturating_sub(8) {
            if Self::records_parse_at(&window, cand, RESYNC_CONFIRM_RECORDS) {
                return Ok(Some(bad_start + 1 + cand as u64));
            }
        }
        Ok(None)
    }

    /// Do `want` consecutive well-formed, correctly-checksummed records start
    /// at `buf[at]`? Accepts a short run that reaches the end of the buffer,
    /// so a resync point near EOF is still recognised.
    fn records_parse_at(buf: &[u8], at: usize, want: usize) -> bool {
        let mut off = at;
        for i in 0..want {
            if off + 8 > buf.len() {
                return i > 0;
            }
            let ln = u32::from_le_bytes(buf[off..off + 4].try_into().unwrap()) as usize;
            if ln == 0 || ln > MAX_WAL_ENTRY_LEN || off + 4 + ln + 4 > buf.len() {
                return i > 0 && off + 4 + ln + 4 > buf.len();
            }
            let stored = u32::from_le_bytes(buf[off + 4 + ln..off + 8 + ln].try_into().unwrap());
            if crc32(&buf[off + 4..off + 4 + ln]) != stored {
                return false;
            }
            off += 4 + ln + 4;
        }
        true
    }

    fn read_one_raw(&mut self) -> io::Result<Option<WalEntry>> {
        // Read length
        let mut len_buf = [0u8; 4];
        match self.file.read_exact(&mut len_buf) {
            Ok(()) => {}
            Err(e) if e.kind() == io::ErrorKind::UnexpectedEof => return Ok(None),
            Err(e) => return Err(e),
        }
        let total_len = u32::from_le_bytes(len_buf) as usize;

        if total_len == 0 || total_len > MAX_WAL_ENTRY_LEN {
            return Err(io::Error::new(io::ErrorKind::InvalidData, "invalid WAL frame length"));
        }

        // Read entry (op + payload)
        let mut entry = vec![0u8; total_len];
        self.file.read_exact(&mut entry)?;

        // Read CRC
        let mut crc_buf = [0u8; 4];
        self.file.read_exact(&mut crc_buf)?;
        let stored_crc = u32::from_le_bytes(crc_buf);
        let computed_crc = crc32(&entry);

        if stored_crc != computed_crc {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("WAL CRC mismatch: stored={stored_crc:#x}, computed={computed_crc:#x}"),
            ));
        }

        let op = entry[0];
        let payload = &entry[1..];

        match op {
            transaction_persistence::OP_TRANSACTION => transaction_persistence::decode(payload).map(Some),
            OP_CREATE_BUNDLE => {
                let schema = decode_schema(payload)?;
                Ok(Some(WalEntry::CreateBundle(schema)))
            }
            OP_INSERT => {
                let (bundle_name, record) = decode_insert(payload)?;
                Ok(Some(WalEntry::Insert {
                    bundle_name,
                    record,
                }))
            }
            OP_INSERT_SEALED => {
                let (bundle_name, record) = decode_insert(payload)?;
                Ok(Some(WalEntry::InsertSealed {
                    bundle_name,
                    record,
                }))
            }
            OP_UPDATE => {
                let (bundle_name, key, patches) = decode_update(payload)?;
                Ok(Some(WalEntry::Update {
                    bundle_name,
                    key,
                    patches,
                }))
            }
            OP_DELETE => {
                let (bundle_name, key) = decode_insert(payload)?;
                Ok(Some(WalEntry::Delete { bundle_name, key }))
            }
            OP_DROP_BUNDLE => {
                let mut offset = 0;
                let bundle_name = read_string(payload, &mut offset)?;
                Ok(Some(WalEntry::DropBundle(bundle_name)))
            }
            OP_MEASUREMENT_OVERRIDE => {
                let mut offset = 0;
                let bundle_name = read_string(payload, &mut offset)?;
                let field = read_string(payload, &mut offset)?;
                let key = decode_record(payload, &mut offset)?;
                let old_completed_value =
                    f64::from_le_bytes(payload[offset..offset + 8].try_into().unwrap());
                offset += 8;
                let old_confidence =
                    f64::from_le_bytes(payload[offset..offset + 8].try_into().unwrap());
                offset += 8;
                let new_measured_value =
                    f64::from_le_bytes(payload[offset..offset + 8].try_into().unwrap());
                offset += 8;
                let timestamp = u64::from_le_bytes(payload[offset..offset + 8].try_into().unwrap());
                let _ = timestamp; // consume
                Ok(Some(WalEntry::MeasurementOverride {
                    bundle_name,
                    field,
                    key,
                    old_completed_value,
                    old_confidence,
                    new_measured_value,
                    timestamp,
                }))
            }
            OP_CHECKPOINT => Ok(Some(WalEntry::Checkpoint)),
            OP_CREATE_TRIGGER => {
                let mut offset = 0;
                let name = read_string(payload, &mut offset)?;
                let bundle = read_string(payload, &mut offset)?;
                let channel = read_string(payload, &mut offset)?;
                let operation = read_string(payload, &mut offset)?;
                let has_filter = if offset < payload.len() { payload[offset] } else { 0 };
                offset += 1;
                let filter_str = if has_filter == 1 {
                    Some(read_string(payload, &mut offset)?)
                } else {
                    None
                };
                Ok(Some(WalEntry::CreateTrigger {
                    name,
                    bundle,
                    channel,
                    operation,
                    filter_str,
                }))
            }
            OP_DROP_TRIGGER => {
                let mut offset = 0;
                let name = read_string(payload, &mut offset)?;
                Ok(Some(WalEntry::DropTrigger(name)))
            }
            #[cfg(feature = "gauge")]
            OP_LATTICE_DECLARE => {
                let mut offset = 0;
                let gql = read_string(payload, &mut offset)?;
                Ok(Some(WalEntry::LatticeDeclare { gql }))
            }
            #[cfg(feature = "gauge")]
            OP_GAUGE_FIELD_DECLARE => {
                let mut offset = 0;
                let name = read_string(payload, &mut offset)?;
                let lattice_name = read_string(payload, &mut offset)?;
                let group_tag = payload[offset];
                offset += 1;
                let group = match group_tag {
                    0x01 => crate::gauge::Group::SU2,
                    0x02 => crate::gauge::Group::SU3,
                    0x03 => crate::gauge::Group::U1,
                    0x04 => {
                        let n = u32::from_le_bytes(
                            payload[offset..offset + 4].try_into().unwrap(),
                        );
                        offset += 4;
                        crate::gauge::Group::ZN { n }
                    }
                    bad => {
                        return Err(io::Error::new(
                            io::ErrorKind::InvalidData,
                            format!("unknown gauge group tag: {bad:#x}"),
                        ))
                    }
                };
                let init_tag = payload[offset];
                offset += 1;
                let (init_kind, init_seed) = match init_tag {
                    0x01 => (crate::gauge::GaugeFieldInit::Identity, None),
                    0x02 => {
                        let seed_present = payload[offset];
                        offset += 1;
                        let seed = if seed_present == 1 {
                            let s = u64::from_le_bytes(
                                payload[offset..offset + 8].try_into().unwrap(),
                            );
                            offset += 8;
                            Some(s)
                        } else {
                            None
                        };
                        let _ = offset; // silence trailing-offset lint
                        (crate::gauge::GaugeFieldInit::HaarRandom, seed)
                    }
                    0x03 => {
                        let src = read_string(payload, &mut offset)?;
                        (crate::gauge::GaugeFieldInit::FromField(src), None)
                    }
                    bad => {
                        return Err(io::Error::new(
                            io::ErrorKind::InvalidData,
                            format!("unknown gauge init tag: {bad:#x}"),
                        ))
                    }
                };
                Ok(Some(WalEntry::GaugeFieldDeclare {
                    name,
                    lattice_name,
                    group,
                    init_kind,
                    init_seed,
                }))
            }
            #[cfg(feature = "gauge")]
            OP_GAUGE_FIELD_SNAPSHOT => {
                let payload = GaugeFieldSnapshotPayload::from_le_bytes(payload)?;
                Ok(Some(WalEntry::GaugeFieldSnapshot(payload)))
            }
            #[cfg(feature = "gauge")]
            OP_HAMILTONIAN_DECLARE => {
                let mut offset = 0;
                let name = read_string(payload, &mut offset)?;
                let kind_tag = read_string(payload, &mut offset)?;
                let group_tag = read_string(payload, &mut offset)?;
                if offset + 8 > payload.len() {
                    return Err(io::Error::new(
                        io::ErrorKind::UnexpectedEof,
                        "HAMILTONIAN_DECLARE registered_at",
                    ));
                }
                let registered_at = u64::from_le_bytes(
                    payload[offset..offset + 8].try_into().unwrap(),
                );
                Ok(Some(WalEntry::HamiltonianDeclare {
                    name,
                    kind_tag,
                    group_tag,
                    registered_at,
                }))
            }
            #[cfg(feature = "gauge")]
            OP_INTEGRATOR_CHOICE => {
                let mut offset = 0;
                let path = read_string(payload, &mut offset)?;
                let factory_name = read_string(payload, &mut offset)?;
                let handle_name = read_string(payload, &mut offset)?;
                Ok(Some(WalEntry::IntegratorChoice {
                    path,
                    factory_name,
                    handle_name,
                }))
            }
            #[cfg(feature = "imagine")]
            OP_IMAGINE_FALLBACK => {
                let mut offset = 0;
                let bundle = read_string(payload, &mut offset)?;
                if offset + 24 > payload.len() {
                    return Err(io::Error::new(
                        io::ErrorKind::UnexpectedEof,
                        "IMAGINE_FALLBACK payload truncated",
                    ));
                }
                let original_k = f64::from_le_bytes(
                    payload[offset..offset + 8].try_into().unwrap(),
                );
                offset += 8;
                let substituted_k = f64::from_le_bytes(
                    payload[offset..offset + 8].try_into().unwrap(),
                );
                offset += 8;
                let timestamp_ms = u64::from_le_bytes(
                    payload[offset..offset + 8].try_into().unwrap(),
                );
                Ok(Some(WalEntry::ImagineFallback {
                    bundle,
                    original_k,
                    substituted_k,
                    timestamp_ms,
                }))
            }
            _ => Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("Unknown WAL op: {op:#x}"),
            )),
        }
    }
}

// ── Encoding helpers ──

fn write_string(buf: &mut Vec<u8>, s: &str) {
    buf.extend_from_slice(&(s.len() as u32).to_le_bytes());
    buf.extend_from_slice(s.as_bytes());
}

fn read_string(data: &[u8], offset: &mut usize) -> io::Result<String> {
    if *offset + 4 > data.len() {
        return Err(io::Error::new(
            io::ErrorKind::UnexpectedEof,
            "string length",
        ));
    }
    let len = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap()) as usize;
    *offset += 4;
    if *offset + len > data.len() {
        return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "string data"));
    }
    let s = String::from_utf8(data[*offset..*offset + len].to_vec())
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
    *offset += len;
    Ok(s)
}

/// Append the wire encoding of a Value to `buf` — same bytes as the old
/// `encode_value(v) -> Vec<u8>`, minus the per-field allocation.
fn encode_value_into(buf: &mut Vec<u8>, v: &Value) {
    match v {
        Value::Integer(i) => {
            buf.push(0x01);
            buf.extend_from_slice(&i.to_le_bytes());
        }
        Value::Float(f) => {
            buf.push(0x02);
            buf.extend_from_slice(&f.to_le_bytes());
        }
        Value::Text(s) => {
            buf.push(0x03);
            write_string(buf, s);
        }
        Value::Bool(b) => {
            buf.push(0x04);
            buf.push(*b as u8);
        }
        Value::Timestamp(t) => {
            buf.push(0x05);
            buf.extend_from_slice(&t.to_le_bytes());
        }
        Value::Null => {
            buf.push(0x00);
        }
        Value::Vector(v) => {
            buf.push(0x06);
            buf.extend_from_slice(&(v.len() as u32).to_le_bytes());
            for &x in v {
                buf.extend_from_slice(&x.to_le_bytes());
            }
        }
        Value::Binary(b) => {
            buf.push(0x07);
            buf.extend_from_slice(&(b.len() as u32).to_le_bytes());
            buf.extend_from_slice(b);
        }
    }
}

/// Whole-buffer convenience wrapper (test use only — production paths
/// append via `encode_value_into`).
#[cfg(test)]
fn encode_value(v: &Value) -> Vec<u8> {
    let mut buf = Vec::new();
    encode_value_into(&mut buf, v);
    buf
}

fn decode_value(data: &[u8], offset: &mut usize) -> io::Result<Value> {
    if *offset >= data.len() {
        return Err(io::Error::new(io::ErrorKind::UnexpectedEof, "value tag"));
    }
    let tag = data[*offset];
    *offset += 1;
    match tag {
        0x00 => Ok(Value::Null),
        0x01 => {
            let v = i64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
            *offset += 8;
            Ok(Value::Integer(v))
        }
        0x02 => {
            let v = f64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
            *offset += 8;
            Ok(Value::Float(v))
        }
        0x03 => {
            let s = read_string(data, offset)?;
            Ok(Value::Text(s))
        }
        0x04 => {
            let b = data[*offset] != 0;
            *offset += 1;
            Ok(Value::Bool(b))
        }
        0x05 => {
            let v = i64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
            *offset += 8;
            Ok(Value::Timestamp(v))
        }
        0x06 => {
            let len = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap()) as usize;
            *offset += 4;
            let mut v = Vec::with_capacity(len);
            for _ in 0..len {
                let x = f64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
                *offset += 8;
                v.push(x);
            }
            Ok(Value::Vector(v))
        }
        0x07 => {
            let len = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap()) as usize;
            *offset += 4;
            let b = data[*offset..*offset + len].to_vec();
            *offset += len;
            Ok(Value::Binary(b))
        }
        _ => Err(io::Error::new(
            io::ErrorKind::InvalidData,
            format!("unknown value tag: {tag:#x}"),
        )),
    }
}

fn encode_field_type(ft: &FieldType) -> Vec<u8> {
    let mut buf = Vec::new();
    match ft {
        FieldType::Numeric => buf.push(0x01),
        FieldType::Categorical => buf.push(0x02),
        FieldType::OrderedCat { order } => {
            buf.push(0x03);
            buf.extend_from_slice(&(order.len() as u32).to_le_bytes());
            for s in order {
                write_string(&mut buf, s);
            }
        }
        FieldType::Timestamp => buf.push(0x04),
        FieldType::Binary => buf.push(0x05),
        FieldType::Vector { dims } => {
            buf.push(0x06);
            buf.extend_from_slice(&(*dims as u32).to_le_bytes());
        }
    }
    buf
}

fn decode_field_type(data: &[u8], offset: &mut usize) -> io::Result<FieldType> {
    let tag = data[*offset];
    *offset += 1;
    match tag {
        0x01 => Ok(FieldType::Numeric),
        0x02 => Ok(FieldType::Categorical),
        0x03 => {
            let count = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap()) as usize;
            *offset += 4;
            let mut order = Vec::with_capacity(count);
            for _ in 0..count {
                order.push(read_string(data, offset)?);
            }
            Ok(FieldType::OrderedCat { order })
        }
        0x04 => Ok(FieldType::Timestamp),
        0x05 => Ok(FieldType::Binary),
        0x06 => {
            let dims = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap()) as usize;
            *offset += 4;
            Ok(FieldType::Vector { dims })
        }
        _ => Err(io::Error::new(
            io::ErrorKind::InvalidData,
            format!("unknown field type tag: {tag:#x}"),
        )),
    }
}

/// Schema-record version sentinel. A v1 record begins with the u32 byte-length
/// of the bundle name, which can never be `u32::MAX`, so this value is an
/// unambiguous "a version number follows" marker.
const SCHEMA_SENTINEL: u32 = u32::MAX;
/// v2 adds: per-field encryption mode and group, the encryption seed SOURCE,
/// and gauge-key marker 3 (re-derivable, no key material written).
const SCHEMA_V2: u32 = 2;
/// v3 adds: a declared unit per field, and on the bundle a declared order
/// field, retention and row semantics.
const SCHEMA_V3: u32 = 3;

fn encode_opt_string(buf: &mut Vec<u8>, s: &Option<String>) {
    match s {
        Some(v) => {
            buf.push(1);
            write_string(buf, v);
        }
        None => buf.push(0),
    }
}

fn decode_opt_string(data: &[u8], offset: &mut usize) -> io::Result<Option<String>> {
    if *offset >= data.len() {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "truncated optional string"));
    }
    let tag = data[*offset];
    *offset += 1;
    Ok(if tag == 1 { Some(read_string(data, offset)?) } else { None })
}

fn encode_retention(buf: &mut Vec<u8>, r: &crate::types::Retention) {
    use crate::types::Retention as R;
    match r {
        R::Undeclared => buf.push(0),
        R::Days(d) => {
            buf.push(1);
            buf.extend_from_slice(&d.to_le_bytes());
        }
        R::Indefinite => buf.push(2),
    }
}

fn decode_retention(data: &[u8], offset: &mut usize) -> io::Result<crate::types::Retention> {
    use crate::types::Retention as R;
    if *offset >= data.len() {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "truncated retention"));
    }
    let tag = data[*offset];
    *offset += 1;
    Ok(match tag {
        0 => R::Undeclared,
        1 => {
            let d = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap());
            *offset += 4;
            R::Days(d)
        }
        2 => R::Indefinite,
        other => {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("unknown retention tag {other}"),
            ))
        }
    })
}

fn encode_row_semantics(buf: &mut Vec<u8>, s: &crate::types::RowSemantics) {
    use crate::types::RowSemantics as S;
    buf.push(match s {
        S::Unspecified => 0,
        S::ClockSamples => 1,
        S::DiscreteEvents => 2,
    });
}

fn decode_row_semantics(data: &[u8], offset: &mut usize) -> io::Result<crate::types::RowSemantics> {
    use crate::types::RowSemantics as S;
    if *offset >= data.len() {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "truncated row semantics"));
    }
    let tag = data[*offset];
    *offset += 1;
    Ok(match tag {
        0 => S::Unspecified,
        1 => S::ClockSamples,
        2 => S::DiscreteEvents,
        other => {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("unknown row semantics tag {other}"),
            ))
        }
    })
}

/// The OLDEST record version that represents this schema without losing
/// anything.
///
/// Rollback is the reason. A binary predating a version cannot read it: the
/// one in production as of 2026-09-20 has no sentinel handling at all and
/// would misread the marker as a bundle-name length. Compaction re-emits every
/// schema, so writing v3 unconditionally would make every bundle unreadable to
/// the previous binary within one compaction of a deploy -- closing the
/// rollback door for bundles that never used a single new feature.
///
/// So a schema that uses nothing new is still written v1, and one that uses
/// only encryption and a seed source is still written v2. You pay the
/// compatibility cost only for what you actually declared.
fn schema_record_version(schema: &BundleSchema) -> u32 {
    let fields = || schema.base_fields.iter().chain(schema.fiber_fields.iter());
    let uses_v3 = schema.order_field.is_some()
        || schema.retention != crate::types::Retention::Undeclared
        || schema.row_semantics != crate::types::RowSemantics::Unspecified
        || fields().any(|f| f.unit.is_some());
    if uses_v3 {
        return SCHEMA_V3;
    }
    let uses_v2 = schema.seed_source != crate::types::EncryptionSeedSource::Random
        || fields().any(|f| {
            f.encryption != crate::types::EncryptionMode::None || f.encryption_group.is_some()
        });
    if uses_v2 {
        SCHEMA_V2
    } else {
        1
    }
}

fn encode_encryption_mode(buf: &mut Vec<u8>, m: &crate::types::EncryptionMode) {
    use crate::types::EncryptionMode as M;
    match m {
        M::None => buf.push(0),
        M::Affine => buf.push(1),
        M::Opaque => buf.push(2),
        M::Indexed => buf.push(3),
        M::Probabilistic { sigma } => {
            buf.push(4);
            buf.extend_from_slice(&sigma.to_le_bytes());
        }
        M::Isometric => buf.push(5),
    }
}

fn decode_encryption_mode(
    data: &[u8],
    offset: &mut usize,
) -> io::Result<crate::types::EncryptionMode> {
    use crate::types::EncryptionMode as M;
    if *offset >= data.len() {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            "truncated encryption mode",
        ));
    }
    let tag = data[*offset];
    *offset += 1;
    Ok(match tag {
        0 => M::None,
        1 => M::Affine,
        2 => M::Opaque,
        3 => M::Indexed,
        4 => {
            let sigma = f64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
            *offset += 8;
            M::Probabilistic { sigma }
        }
        5 => M::Isometric,
        other => {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("unknown encryption mode tag {other}"),
            ))
        }
    })
}

/// The seed SOURCE, never the seed. `Hex` deliberately stores only the fact
/// that a literal was used: writing the literal would put the seed in the log,
/// which is the defect this encoding exists to remove.
fn encode_seed_source(buf: &mut Vec<u8>, s: &crate::types::EncryptionSeedSource) {
    use crate::types::EncryptionSeedSource as S;
    match s {
        S::Random => buf.push(0),
        S::Hex(_) => buf.push(1),
        S::Env(name) => {
            buf.push(2);
            write_string(buf, name);
        }
    }
}

fn decode_seed_source(
    data: &[u8],
    offset: &mut usize,
) -> io::Result<crate::types::EncryptionSeedSource> {
    use crate::types::EncryptionSeedSource as S;
    if *offset >= data.len() {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            "truncated seed source",
        ));
    }
    let tag = data[*offset];
    *offset += 1;
    Ok(match tag {
        0 => S::Random,
        1 => S::Hex(String::new()),
        2 => S::Env(read_string(data, offset)?),
        other => {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("unknown seed source tag {other}"),
            ))
        }
    })
}

/// Resolve an env-sourced seed at load time. Mirrors `parser::resolve_seed`,
/// restricted to the one source that can be resolved without holding key
/// material. The error names the bundle and the variable, because the operator
/// action is to set it and restart.
fn seed_from_env(bundle: &str, var: &str) -> io::Result<[u8; 32]> {
    let value = std::env::var(var).map_err(|_| {
        io::Error::new(
            io::ErrorKind::NotFound,
            format!(
                "bundle '{bundle}' derives its encryption key from env var {var}, which is not set on this engine. The key is deliberately not stored in the log, so the bundle cannot be opened until the variable is restored."
            ),
        )
    })?;
    crate::crypto::seed_from_hex(&value).map_err(|e| {
        io::Error::new(
            io::ErrorKind::InvalidData,
            format!("bundle '{bundle}': env var {var} is not a valid 64-char hex seed: {e}"),
        )
    })
}

fn encode_field_def(fd: &FieldDef, version: u32) -> Vec<u8> {
    let mut buf = Vec::new();
    write_string(&mut buf, &fd.name);
    buf.extend_from_slice(&encode_field_type(&fd.field_type));
    encode_value_into(&mut buf, &fd.default);
    // range: Option<f64> as tag + f64
    match fd.range {
        Some(r) => {
            buf.push(0x01);
            buf.extend_from_slice(&r.to_le_bytes());
        }
        None => {
            buf.push(0x00);
        }
    }
    buf.extend_from_slice(&fd.weight.to_le_bytes());
    if version < SCHEMA_V2 {
        return buf;
    }
    // v2 tail. A v1 decoder never reads past `weight`, and a v1 record is
    // identified by the absence of the sentinel, so this is additive.
    encode_encryption_mode(&mut buf, &fd.encryption);
    match &fd.encryption_group {
        Some(g) => {
            buf.push(1);
            write_string(&mut buf, g);
        }
        None => buf.push(0),
    }
    if version < SCHEMA_V3 {
        return buf;
    }
    // v3 tail.
    encode_opt_string(&mut buf, &fd.unit);
    buf
}

fn decode_field_def(data: &[u8], offset: &mut usize, version: u32) -> io::Result<FieldDef> {
    let name = read_string(data, offset)?;
    let field_type = decode_field_type(data, offset)?;
    let default = decode_value(data, offset)?;
    let range_tag = data[*offset];
    *offset += 1;
    let range = if range_tag == 0x01 {
        let r = f64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
        *offset += 8;
        Some(r)
    } else {
        None
    };
    let weight = f64::from_le_bytes(data[*offset..*offset + 8].try_into().unwrap());
    *offset += 8;
    // v1 records predate the per-field encryption mode and carry no tail. They
    // decode as plaintext, which is what they were. v2 records carry the real
    // mode, so a restored schema no longer claims plaintext for a field the
    // gauge key is transforming.
    let (encryption, encryption_group) = if version >= 2 {
        let mode = decode_encryption_mode(data, offset)?;
        let has_group = data[*offset] == 1;
        *offset += 1;
        let group = if has_group {
            Some(read_string(data, offset)?)
        } else {
            None
        };
        (mode, group)
    } else {
        (crate::types::EncryptionMode::None, None)
    };
    let unit = if version >= 3 {
        decode_opt_string(data, offset)?
    } else {
        None
    };
    Ok(FieldDef {
        name,
        field_type,
        default,
        range,
        weight,
        encryption,
        encryption_group,
        unit,
    })
}

fn encode_schema(schema: &BundleSchema) -> Vec<u8> {
    let mut buf = Vec::new();
    // Oldest version that loses nothing -- see `schema_record_version`.
    let version = schema_record_version(schema);
    if version >= SCHEMA_V2 {
        buf.extend_from_slice(&SCHEMA_SENTINEL.to_le_bytes());
        buf.extend_from_slice(&version.to_le_bytes());
    }
    write_string(&mut buf, &schema.name);
    buf.extend_from_slice(&(schema.base_fields.len() as u32).to_le_bytes());
    for f in &schema.base_fields {
        buf.extend_from_slice(&encode_field_def(f, version));
    }
    buf.extend_from_slice(&(schema.fiber_fields.len() as u32).to_le_bytes());
    for f in &schema.fiber_fields {
        buf.extend_from_slice(&encode_field_def(f, version));
    }
    buf.extend_from_slice(&(schema.indexed_fields.len() as u32).to_le_bytes());
    for idx in &schema.indexed_fields {
        write_string(&mut buf, idx);
    }
    // ── Gauge key (encryption) ──
    // Marker byte:
    //   0  = no key
    //   1  = v0.1 legacy: each transform is [f64 scale | f64 offset] (Affine only)
    //   2  = v0.2 tagged: each transform has a u8 variant tag followed by
    //        variant-specific payload (Affine: 16 B scale+offset; Opaque/
    //        Indexed: 32 B key)
    //   3  = v2: key is RE-DERIVABLE from (env-sourced seed, fiber fields).
    //        No key material is written. This is the only marker that does not
    //        put the key beside the ciphertext it protects.
    if version >= SCHEMA_V2 {
        encode_seed_source(&mut buf, &schema.seed_source);
    }
    // v3: declared, and for retention and units that is all -- the engine
    // carries them and does not act on them.
    if version >= SCHEMA_V3 {
        encode_opt_string(&mut buf, &schema.order_field);
        encode_retention(&mut buf, &schema.retention);
        encode_row_semantics(&mut buf, &schema.row_semantics);
    }
    let rederivable = matches!(
        schema.seed_source,
        crate::types::EncryptionSeedSource::Env(_)
    );
    if schema.gauge_key.is_some() && rederivable && version >= SCHEMA_V2 {
        buf.push(3u8);
    } else if let Some(ref gk) = schema.gauge_key {
        buf.push(2u8);
        buf.extend_from_slice(&(gk.transforms.len() as u32).to_le_bytes());
        for t in &gk.transforms {
            match t {
                crate::crypto::FieldTransform::Identity => {
                    buf.push(0x00);
                }
                crate::crypto::FieldTransform::Affine { scale, offset } => {
                    buf.push(0x01);
                    buf.extend_from_slice(&scale.to_le_bytes());
                    buf.extend_from_slice(&offset.to_le_bytes());
                }
                crate::crypto::FieldTransform::Opaque { key } => {
                    buf.push(0x02);
                    buf.extend_from_slice(key);
                }
                crate::crypto::FieldTransform::Indexed { key } => {
                    buf.push(0x03);
                    buf.extend_from_slice(key);
                }
                crate::crypto::FieldTransform::Probabilistic {
                    scale,
                    offset,
                    sigma,
                    bucket_key,
                } => {
                    // Tag 0x04: [f64 scale | f64 offset | f64 sigma | 32B bucket_key]
                    buf.push(0x04);
                    buf.extend_from_slice(&scale.to_le_bytes());
                    buf.extend_from_slice(&offset.to_le_bytes());
                    buf.extend_from_slice(&sigma.to_le_bytes());
                    buf.extend_from_slice(bucket_key);
                }
                crate::crypto::FieldTransform::Isometric {
                    group_id,
                    matrix,
                    offset_vec,
                    member_index,
                } => {
                    // Tag 0x05:
                    //   [u32 member_index]
                    //   [u32 group_id_len][group_id_bytes]
                    //   [u32 k][k*k * f64 matrix row-major][k * f64 offset]
                    buf.push(0x05);
                    buf.extend_from_slice(&(*member_index as u32).to_le_bytes());
                    let gid_bytes = group_id.as_bytes();
                    buf.extend_from_slice(&(gid_bytes.len() as u32).to_le_bytes());
                    buf.extend_from_slice(gid_bytes);
                    let k = matrix.len();
                    buf.extend_from_slice(&(k as u32).to_le_bytes());
                    for row in matrix {
                        for v in row {
                            buf.extend_from_slice(&v.to_le_bytes());
                        }
                    }
                    for v in offset_vec {
                        buf.extend_from_slice(&v.to_le_bytes());
                    }
                }
            }
        }
    } else {
        buf.push(0u8);
    }
    // ── Invariant constraints ──
    buf.extend_from_slice(&(schema.invariants.len() as u32).to_le_bytes());
    for inv in &schema.invariants {
        write_string(&mut buf, &inv.expr_field);
        buf.extend_from_slice(&inv.expected.to_le_bytes());
        buf.extend_from_slice(&inv.tol.to_le_bytes());
    }
    buf
}

fn decode_schema(data: &[u8]) -> io::Result<BundleSchema> {
    let mut offset = 0usize;
    // A v2 record opens with the sentinel and a version. A v1 record opens with
    // the u32 byte-length of the bundle name, which is never u32::MAX.
    let mut version = 1u32;
    if data.len() >= 8
        && u32::from_le_bytes(data[0..4].try_into().unwrap()) == SCHEMA_SENTINEL
    {
        version = u32::from_le_bytes(data[4..8].try_into().unwrap());
        if version != SCHEMA_V2 && version != SCHEMA_V3 {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("unsupported schema record version {version}"),
            ));
        }
        offset = 8;
    }
    let name = read_string(data, &mut offset)?;
    let mut schema = BundleSchema::new(&name);

    let base_count = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
    offset += 4;
    for _ in 0..base_count {
        schema
            .base_fields
            .push(decode_field_def(data, &mut offset, version)?);
    }

    let fiber_count = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
    offset += 4;
    for _ in 0..fiber_count {
        schema
            .fiber_fields
            .push(decode_field_def(data, &mut offset, version)?);
    }

    let idx_count = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
    offset += 4;
    for _ in 0..idx_count {
        schema.indexed_fields.push(read_string(data, &mut offset)?);
    }

    if version >= 2 {
        schema.seed_source = decode_seed_source(data, &mut offset)?;
    }
    if version >= 3 {
        schema.order_field = decode_opt_string(data, &mut offset)?;
        schema.retention = decode_retention(data, &mut offset)?;
        schema.row_semantics = decode_row_semantics(data, &mut offset)?;
    }

    // ── Gauge key (encryption) — may be absent in old WAL entries ──
    // Marker byte: 0 = no key, 1 = v0.1 legacy (scale+offset only),
    // 2 = v0.2 tagged (per-transform variant byte + payload).
    if offset < data.len() {
        let marker = data[offset];
        offset += 1;
        if marker == 1 {
            // v0.1 backwards-compat: every transform is Affine
            let n = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
            offset += 4;
            let mut transforms = Vec::with_capacity(n);
            for _ in 0..n {
                let scale = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                offset += 8;
                let off_val = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                offset += 8;
                transforms.push(crate::crypto::FieldTransform::Affine {
                    scale,
                    offset: off_val,
                });
            }
            schema.gauge_key = Some(crate::crypto::GaugeKey { transforms });
        } else if marker == 2 {
            // v0.2: tagged per-transform variants
            let n = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
            offset += 4;
            let mut transforms = Vec::with_capacity(n);
            for _ in 0..n {
                let tag = data[offset];
                offset += 1;
                match tag {
                    0x00 => {
                        transforms.push(crate::crypto::FieldTransform::Identity);
                    }
                    0x01 => {
                        let scale = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                        offset += 8;
                        let off_val = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                        offset += 8;
                        transforms.push(crate::crypto::FieldTransform::Affine {
                            scale,
                            offset: off_val,
                        });
                    }
                    0x02 => {
                        let mut key = [0u8; 32];
                        key.copy_from_slice(&data[offset..offset + 32]);
                        offset += 32;
                        transforms.push(crate::crypto::FieldTransform::Opaque { key });
                    }
                    0x03 => {
                        let mut key = [0u8; 32];
                        key.copy_from_slice(&data[offset..offset + 32]);
                        offset += 32;
                        transforms.push(crate::crypto::FieldTransform::Indexed { key });
                    }
                    0x04 => {
                        // Probabilistic: scale + offset + sigma + bucket_key
                        let scale = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                        offset += 8;
                        let off_val = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                        offset += 8;
                        let sigma = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
                        offset += 8;
                        let mut bucket_key = [0u8; 32];
                        bucket_key.copy_from_slice(&data[offset..offset + 32]);
                        offset += 32;
                        transforms.push(crate::crypto::FieldTransform::Probabilistic {
                            scale,
                            offset: off_val,
                            sigma,
                            bucket_key,
                        });
                    }
                    0x05 => {
                        // Isometric: member_index + group_id + matrix + offset_vec
                        let member_index = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
                        offset += 4;
                        let gid_len = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
                        offset += 4;
                        let group_id = String::from_utf8_lossy(&data[offset..offset + gid_len]).into_owned();
                        offset += gid_len;
                        let k = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
                        offset += 4;
                        let mut matrix = Vec::with_capacity(k);
                        for _ in 0..k {
                            let mut row = Vec::with_capacity(k);
                            for _ in 0..k {
                                row.push(f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap()));
                                offset += 8;
                            }
                            matrix.push(row);
                        }
                        let mut offset_vec = Vec::with_capacity(k);
                        for _ in 0..k {
                            offset_vec.push(f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap()));
                            offset += 8;
                        }
                        transforms.push(crate::crypto::FieldTransform::Isometric {
                            group_id,
                            matrix,
                            offset_vec,
                            member_index,
                        });
                    }
                    other => {
                        return Err(io::Error::new(
                            io::ErrorKind::InvalidData,
                            format!("Unknown FieldTransform tag: {other:#x}"),
                        ));
                    }
                }
            }
            schema.gauge_key = Some(crate::crypto::GaugeKey { transforms });
        } else if marker == 3 {
            // Re-derive rather than read. `GaugeKey::derive` is deterministic in
            // (seed, fiber field definitions); the fields come from this record
            // and the seed from the environment, so nothing about the key itself
            // needed to be written.
            match &schema.seed_source {
                crate::types::EncryptionSeedSource::Env(var) => {
                    let seed = seed_from_env(&schema.name, var)?;
                    schema.gauge_key =
                        Some(crate::crypto::GaugeKey::derive(&seed, &schema.fiber_fields));
                }
                other => {
                    return Err(io::Error::new(
                        io::ErrorKind::InvalidData,
                        format!(
                            "bundle '{}' is marked re-derivable but its seed source is {:?}, which cannot be resolved without key material",
                            schema.name, other
                        ),
                    ));
                }
            }
        }
        // marker == 0 → no key, fall through
    }

    // ── Invariant constraints — may be absent in old WAL entries ──
    if offset + 4 <= data.len() {
        let inv_count = u32::from_le_bytes(data[offset..offset + 4].try_into().unwrap()) as usize;
        offset += 4;
        for _ in 0..inv_count {
            let field = read_string(data, &mut offset)?;
            let expected = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
            offset += 8;
            let tol = f64::from_le_bytes(data[offset..offset + 8].try_into().unwrap());
            offset += 8;
            schema.invariants.push(crate::types::InvariantDef { expr_field: field, expected, tol });
        }
    }

    Ok(schema)
}

/// Append an INSERT payload (bundle name + record) to `buf` — same bytes
/// as the old `encode_insert(..) -> Vec<u8>`, into a caller-owned buffer.
fn encode_insert_into(buf: &mut Vec<u8>, bundle_name: &str, record: &Record) {
    write_string(buf, bundle_name);
    encode_record_into(buf, record);
}

/// Whole-buffer convenience wrapper (test use only — production paths
/// reuse the WalWriter scratch buffer via `encode_insert_into`).
#[cfg(test)]
fn encode_insert(bundle_name: &str, record: &Record) -> Vec<u8> {
    let mut buf = Vec::new();
    encode_insert_into(&mut buf, bundle_name, record);
    buf
}

/// Encode a record (field count + sorted key-value pairs) into a buffer.
fn encode_record_into(buf: &mut Vec<u8>, record: &Record) {
    buf.extend_from_slice(&(record.len() as u32).to_le_bytes());

    // Key sort for canonical field order. The `Vec<&String>` this used to
    // allocate was one malloc/free pair per record on the WAL append path —
    // 100k of them per 100k-row batch_insert. Records with <= INLINE_KEYS
    // fields (every schema-shaped record in practice) now sort in a stack
    // array instead. Same comparator, same resulting order, same bytes on
    // disk; `encode_record_field_order_is_canonical_both_branches` and
    // `wal_entry_on_disk_layout_pinned` pin that.
    const INLINE_KEYS: usize = 16;
    if record.len() <= INLINE_KEYS {
        let mut inline: [Option<&String>; INLINE_KEYS] = [None; INLINE_KEYS];
        for (slot, key) in inline.iter_mut().zip(record.keys()) {
            *slot = Some(key);
        }
        let keys = &mut inline[..record.len()];
        keys.sort_unstable();
        for key in keys.iter() {
            let key = key.expect("inline key slot filled above");
            write_string(buf, key);
            encode_value_into(buf, &record[key]);
        }
    } else {
        let mut keys: Vec<&String> = record.keys().collect();
        keys.sort();
        for key in keys {
            write_string(buf, key);
            encode_value_into(buf, &record[key]);
        }
    }
}

/// Decode a record (field count + key-value pairs) from a buffer at offset.
fn decode_record(data: &[u8], offset: &mut usize) -> io::Result<Record> {
    let field_count = u32::from_le_bytes(data[*offset..*offset + 4].try_into().unwrap()) as usize;
    *offset += 4;
    let mut record = Record::new();
    for _ in 0..field_count {
        let key = read_string(data, offset)?;
        let value = decode_value(data, offset)?;
        record.insert(key, value);
    }
    Ok(record)
}

fn decode_insert(data: &[u8]) -> io::Result<(String, Record)> {
    let mut offset = 0usize;
    let bundle_name = read_string(data, &mut offset)?;
    let record = decode_record(data, &mut offset)?;
    Ok((bundle_name, record))
}

/// Whole-buffer convenience wrapper (test use only — `log_update` encodes
/// directly into the WalWriter scratch buffer with the same byte layout).
#[cfg(test)]
fn encode_update(bundle_name: &str, key: &Record, patches: &Record) -> Vec<u8> {
    let mut buf = Vec::new();
    write_string(&mut buf, bundle_name);
    encode_record_into(&mut buf, key);
    encode_record_into(&mut buf, patches);
    buf
}

fn decode_update(data: &[u8]) -> io::Result<(String, Record, Record)> {
    let mut offset = 0usize;
    let bundle_name = read_string(data, &mut offset)?;
    let key = decode_record(data, &mut offset)?;
    let patches = decode_record(data, &mut offset)?;
    Ok((bundle_name, key, patches))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    fn test_schema() -> BundleSchema {
        BundleSchema::new("users")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::categorical("name"))
            .fiber(FieldDef::numeric("salary").with_range(100_000.0))
            .index("name")
    }

    fn test_record() -> Record {
        let mut r = Record::new();
        r.insert("id".into(), Value::Integer(42));
        r.insert("name".into(), Value::Text("Alice".into()));
        r.insert("salary".into(), Value::Float(75000.0));
        r
    }

    /// Reproduces the pre-2026-09-20 schema record byte for byte: no version
    /// sentinel, no per-field encryption tail, no seed source. Data directories
    /// written before the key-material fix hold records in this shape, so the
    /// decoder has to keep reading them.
    fn encode_schema_v1(schema: &BundleSchema) -> Vec<u8> {
        fn field_v1(fd: &FieldDef) -> Vec<u8> {
            let mut buf = Vec::new();
            write_string(&mut buf, &fd.name);
            buf.extend_from_slice(&encode_field_type(&fd.field_type));
            encode_value_into(&mut buf, &fd.default);
            match fd.range {
                Some(r) => {
                    buf.push(0x01);
                    buf.extend_from_slice(&r.to_le_bytes());
                }
                None => buf.push(0x00),
            }
            buf.extend_from_slice(&fd.weight.to_le_bytes());
            buf
        }
        let mut buf = Vec::new();
        write_string(&mut buf, &schema.name);
        buf.extend_from_slice(&(schema.base_fields.len() as u32).to_le_bytes());
        for f in &schema.base_fields {
            buf.extend_from_slice(&field_v1(f));
        }
        buf.extend_from_slice(&(schema.fiber_fields.len() as u32).to_le_bytes());
        for f in &schema.fiber_fields {
            buf.extend_from_slice(&field_v1(f));
        }
        buf.extend_from_slice(&(schema.indexed_fields.len() as u32).to_le_bytes());
        for idx in &schema.indexed_fields {
            write_string(&mut buf, idx);
        }
        match &schema.gauge_key {
            Some(gk) => {
                buf.push(2u8);
                buf.extend_from_slice(&(gk.transforms.len() as u32).to_le_bytes());
                for tr in &gk.transforms {
                    match tr {
                        crate::crypto::FieldTransform::Identity => buf.push(0x00),
                        crate::crypto::FieldTransform::Affine { scale, offset } => {
                            buf.push(0x01);
                            buf.extend_from_slice(&scale.to_le_bytes());
                            buf.extend_from_slice(&offset.to_le_bytes());
                        }
                        crate::crypto::FieldTransform::Opaque { key } => {
                            buf.push(0x02);
                            buf.extend_from_slice(key);
                        }
                        crate::crypto::FieldTransform::Indexed { key } => {
                            buf.push(0x03);
                            buf.extend_from_slice(key);
                        }
                        _ => panic!("fixture covers the v0.1/v0.2 transforms only"),
                    }
                }
            }
            None => buf.push(0u8),
        }
        buf.extend_from_slice(&0u32.to_le_bytes());
        buf
    }

    /// An engine opened on a directory written before the fix must still read
    /// its schemas, including the key those records carry. The fix stops
    /// WRITING key material; it cannot retroactively remove what is already on
    /// disk, and refusing to read it would take the data with it.
    #[test]
    fn v1_schema_records_still_decode_including_their_key() {
        let mut schema = BundleSchema::new("legacy")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::numeric("amount"))
            .fiber(FieldDef::categorical("who"));
        let key = crate::crypto::GaugeKey::derive(&[3u8; 32], &schema.fiber_fields);
        schema.gauge_key = Some(key.clone());

        let v1 = encode_schema_v1(&schema);
        assert_ne!(
            u32::from_le_bytes(v1[0..4].try_into().unwrap()),
            SCHEMA_SENTINEL,
            "a v1 record must not be mistaken for a versioned one"
        );

        let decoded = decode_schema(&v1).expect("v1 record must still decode");
        assert_eq!(decoded.name, "legacy");
        assert_eq!(decoded.fiber_fields.len(), 2);
        assert_eq!(
            format!("{:?}", decoded.gauge_key.unwrap().transforms),
            format!("{:?}", key.transforms),
            "the key stored in an old record is still the key"
        );
        // v1 carried no per-field mode. Plaintext is what those records said.
        assert!(decoded
            .fiber_fields
            .iter()
            .all(|f| f.encryption == crate::types::EncryptionMode::None));
    }

    /// A schema is written in the OLDEST version that represents it.
    ///
    /// This is the rollback guarantee. A binary predating a version cannot read
    /// it, and compaction re-emits every schema — so writing the newest version
    /// unconditionally would make every bundle unreadable to the previous
    /// binary within one compaction of a deploy, including bundles that never
    /// used a single new feature.
    #[test]
    fn a_schema_is_written_in_the_oldest_version_that_represents_it() {
        let sentinel = |b: &[u8]| {
            b.len() >= 8 && u32::from_le_bytes(b[0..4].try_into().unwrap()) == SCHEMA_SENTINEL
        };
        let version_of = |b: &[u8]| u32::from_le_bytes(b[4..8].try_into().unwrap());

        // Nothing new used: no sentinel at all, so a pre-sentinel binary reads it.
        let plain = BundleSchema::new("plain")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::numeric("v"));
        let enc = encode_schema(&plain);
        assert!(
            !sentinel(&enc),
            "a schema using nothing new must still be written v1"
        );
        assert_eq!(decode_schema(&enc).unwrap().name, "plain");

        // Encryption + a seed source needs v2, and no more than v2.
        let mut v2 = BundleSchema::new("v2")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::numeric("v").with_encryption(crate::types::EncryptionMode::Opaque))
            .with_seed_source(crate::types::EncryptionSeedSource::Env("X".into()));
        v2.gauge_key = Some(crate::crypto::GaugeKey::derive(&[1u8; 32], &v2.fiber_fields));
        let enc = encode_schema(&v2);
        assert!(sentinel(&enc), "encryption needs a versioned record");
        assert_eq!(version_of(&enc), SCHEMA_V2, "and needs no more than v2");

        // A declaration pushes it to v3, and only then.
        let v3 = BundleSchema::new("v3")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::numeric("v"))
            .with_order_field("id");
        let enc = encode_schema(&v3);
        assert_eq!(version_of(&enc), SCHEMA_V3);
        let back = decode_schema(&enc).unwrap();
        assert_eq!(back.order_field.as_deref(), Some("id"));

        // A unit alone is enough to need v3.
        let unit_only = BundleSchema::new("u")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::numeric("v").with_unit("USD"));
        assert_eq!(version_of(&encode_schema(&unit_only)), SCHEMA_V3);
    }

    /// Schema round-trip through encode/decode.
    #[test]
    fn schema_roundtrip() {
        let schema = test_schema();
        let encoded = encode_schema(&schema);
        let decoded = decode_schema(&encoded).unwrap();
        assert_eq!(decoded.name, schema.name);
        assert_eq!(decoded.base_fields.len(), schema.base_fields.len());
        assert_eq!(decoded.fiber_fields.len(), schema.fiber_fields.len());
        assert_eq!(decoded.indexed_fields, schema.indexed_fields);
        assert_eq!(decoded.base_fields[0].name, "id");
        assert_eq!(decoded.fiber_fields[0].name, "name");
        assert_eq!(decoded.fiber_fields[1].range, Some(100_000.0));
    }

    /// WAL-1: gauge_key survives encode → decode (was silently dropped before fix).
    #[test]
    fn schema_roundtrip_with_gauge_key() {
        use crate::types::EncryptionMode;
        // Test schema with mixed-mode fiber fields so the WAL roundtrip
        // exercises every FieldTransform variant tag.
        let mut schema = BundleSchema::new("users")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::categorical("name").with_encryption(EncryptionMode::Opaque))
            .fiber(FieldDef::categorical("kind").with_encryption(EncryptionMode::Indexed))
            .fiber(
                FieldDef::numeric("salary")
                    .with_range(100_000.0)
                    .with_encryption(EncryptionMode::Affine),
            )
            .index("name");
        let seed = crate::crypto::GaugeKey::random_seed();
        schema.gauge_key = Some(crate::crypto::GaugeKey::derive(&seed, &schema.fiber_fields));
        let n_transforms = schema.gauge_key.as_ref().unwrap().transforms.len();
        let encoded = encode_schema(&schema);
        let decoded = decode_schema(&encoded).unwrap();
        let gk = decoded.gauge_key.expect("gauge_key must survive WAL roundtrip");
        assert_eq!(gk.transforms.len(), n_transforms);

        // Each transform variant must roundtrip with its associated material
        // (scale/offset for Affine, key bytes for Opaque/Indexed).
        let orig = &schema.gauge_key.as_ref().unwrap().transforms;
        for (a, b) in orig.iter().zip(gk.transforms.iter()) {
            match (a, b) {
                (
                    crate::crypto::FieldTransform::Affine { scale: s1, offset: o1 },
                    crate::crypto::FieldTransform::Affine { scale: s2, offset: o2 },
                ) => {
                    assert!((s1 - s2).abs() < 1e-15);
                    assert!((o1 - o2).abs() < 1e-15);
                }
                (
                    crate::crypto::FieldTransform::Opaque { key: k1 },
                    crate::crypto::FieldTransform::Opaque { key: k2 },
                ) => assert_eq!(k1, k2),
                (
                    crate::crypto::FieldTransform::Indexed { key: k1 },
                    crate::crypto::FieldTransform::Indexed { key: k2 },
                ) => assert_eq!(k1, k2),
                (
                    crate::crypto::FieldTransform::Identity,
                    crate::crypto::FieldTransform::Identity,
                ) => {}
                (left, right) => panic!(
                    "WAL roundtrip changed FieldTransform variant: {:?} → {:?}",
                    left, right
                ),
            }
        }
    }

    /// WAL-2: invariants survive encode → decode.
    #[test]
    fn schema_roundtrip_with_invariants() {
        let schema = BundleSchema::new("quat")
            .base(FieldDef::numeric("id"))
            .fiber(FieldDef::numeric("q0"))
            .fiber(FieldDef::numeric("q1"))
            .fiber(FieldDef::numeric("q2"))
            .fiber(FieldDef::numeric("q3"))
            .with_invariant(crate::types::InvariantDef {
                expr_field: "q0".to_string(),
                expected: 1.0,
                tol: 1e-9,
            });
        let encoded = encode_schema(&schema);
        let decoded = decode_schema(&encoded).unwrap();
        assert_eq!(decoded.invariants.len(), 1);
        assert_eq!(decoded.invariants[0].expr_field, "q0");
        assert!((decoded.invariants[0].expected - 1.0).abs() < 1e-15);
        assert!((decoded.invariants[0].tol - 1e-9).abs() < 1e-30);
    }

    /// Insert record round-trip.
    #[test]
    fn insert_roundtrip() {
        let rec = test_record();
        let encoded = encode_insert("users", &rec);
        let (name, decoded) = decode_insert(&encoded).unwrap();
        assert_eq!(name, "users");
        assert_eq!(decoded, rec);
    }

    /// CRC32 detects corruption.
    #[test]
    fn crc_integrity() {
        let data = b"Hello, GIGI!";
        let c1 = crc32(data);
        let c2 = crc32(data);
        assert_eq!(c1, c2);

        let mut corrupted = data.to_vec();
        corrupted[5] ^= 0xFF;
        assert_ne!(crc32(&corrupted), c1);
    }

    /// Full WAL write + replay cycle.
    #[test]
    fn wal_write_read_cycle() {
        let dir = std::env::temp_dir().join("gigi_wal_test");
        let _ = fs::create_dir_all(&dir);
        let wal_path = dir.join("test.wal");
        let _ = fs::remove_file(&wal_path);

        // Write
        {
            let mut wal = WalWriter::open(&wal_path).unwrap();
            wal.log_create_bundle(&test_schema()).unwrap();
            wal.log_insert("users", &test_record()).unwrap();

            let mut r2 = Record::new();
            r2.insert("id".into(), Value::Integer(99));
            r2.insert("name".into(), Value::Text("Bob".into()));
            r2.insert("salary".into(), Value::Float(90000.0));
            wal.log_insert("users", &r2).unwrap();

            wal.log_checkpoint().unwrap();
            wal.sync().unwrap();
            assert_eq!(wal.entry_count(), 4);
        }

        // Read
        {
            let mut reader = WalReader::open(&wal_path).unwrap();
            let entries = reader.read_all().unwrap();
            assert_eq!(entries.len(), 4);

            match &entries[0] {
                WalEntry::CreateBundle(s) => assert_eq!(s.name, "users"),
                _ => panic!("Expected CreateBundle"),
            }
            match &entries[1] {
                WalEntry::Insert {
                    bundle_name,
                    record,
                } => {
                    assert_eq!(bundle_name, "users");
                    assert_eq!(record.get("id"), Some(&Value::Integer(42)));
                }
                _ => panic!("Expected Insert"),
            }
            match &entries[3] {
                WalEntry::Checkpoint => {}
                _ => panic!("Expected Checkpoint"),
            }
        }

        let _ = fs::remove_file(&wal_path);
        let _ = fs::remove_dir(dir);
    }

    /// Value encoding covers all types.
    #[test]
    fn value_all_types() {
        let values = vec![
            Value::Integer(i64::MIN),
            Value::Integer(i64::MAX),
            Value::Float(std::f64::consts::PI),
            Value::Float(-0.0),
            Value::Text(String::new()),
            Value::Text("Hello 🌍".into()),
            Value::Bool(true),
            Value::Bool(false),
            Value::Timestamp(1710000000000),
            Value::Timestamp(-1),
            Value::Null,
        ];
        for v in &values {
            let encoded = encode_value(v);
            let mut offset = 0;
            let decoded = decode_value(&encoded, &mut offset).unwrap();
            assert_eq!(&decoded, v, "round-trip failed for {v:?}");
            assert_eq!(offset, encoded.len());
        }
    }

    /// Update WAL entry round-trip.
    #[test]
    fn update_roundtrip() {
        let mut key = Record::new();
        key.insert("id".into(), Value::Integer(42));
        let mut patches = Record::new();
        patches.insert("name".into(), Value::Text("Alice_v2".into()));
        patches.insert("salary".into(), Value::Float(95000.0));

        let encoded = encode_update("users", &key, &patches);
        let (name, dec_key, dec_patches) = decode_update(&encoded).unwrap();
        assert_eq!(name, "users");
        assert_eq!(dec_key, key);
        assert_eq!(dec_patches, patches);
    }

    /// WAL write+replay cycle with update and delete.
    #[test]
    fn wal_update_delete_cycle() {
        let dir = std::env::temp_dir().join("gigi_wal_test_ud");
        let _ = fs::create_dir_all(&dir);
        let wal_path = dir.join("test_ud.wal");
        let _ = fs::remove_file(&wal_path);

        let mut key = Record::new();
        key.insert("id".into(), Value::Integer(1));
        let mut patches = Record::new();
        patches.insert("name".into(), Value::Text("Updated".into()));

        {
            let mut wal = WalWriter::open(&wal_path).unwrap();
            wal.log_create_bundle(&test_schema()).unwrap();
            wal.log_insert("users", &test_record()).unwrap();
            wal.log_update("users", &key, &patches).unwrap();
            wal.log_delete("users", &key).unwrap();
            wal.log_checkpoint().unwrap();
            wal.sync().unwrap();
            assert_eq!(wal.entry_count(), 5);
        }

        {
            let mut reader = WalReader::open(&wal_path).unwrap();
            let entries = reader.read_all().unwrap();
            assert_eq!(entries.len(), 5);

            match &entries[2] {
                WalEntry::Update {
                    bundle_name,
                    key: k,
                    patches: p,
                } => {
                    assert_eq!(bundle_name, "users");
                    assert_eq!(k, &key);
                    assert_eq!(p, &patches);
                }
                _ => panic!("Expected Update"),
            }
            match &entries[3] {
                WalEntry::Delete {
                    bundle_name,
                    key: k,
                } => {
                    assert_eq!(bundle_name, "users");
                    assert_eq!(k, &key);
                }
                _ => panic!("Expected Delete"),
            }
        }

        let _ = fs::remove_file(&wal_path);
        let _ = fs::remove_dir(dir);
    }

    /// MeasurementOverride WAL entry round-trip.
    #[test]
    fn measurement_override_roundtrip() {
        let dir = std::env::temp_dir().join("gigi_wal_test_mo");
        let _ = fs::create_dir_all(&dir);
        let wal_path = dir.join("test_mo.wal");
        let _ = fs::remove_file(&wal_path);

        let mut key = Record::new();
        key.insert("patient_id".into(), Value::Integer(7));

        // Write
        {
            let mut writer = WalWriter::open(&wal_path).unwrap();
            writer
                .log_measurement_override(
                    "vitals",
                    "heart_rate",
                    &key,
                    72.5,          // old_completed_value
                    0.85,          // old_confidence
                    78.0,          // new_measured_value
                    1710000000000, // timestamp
                )
                .unwrap();
            writer.sync().unwrap();
        }

        // Read back
        {
            let mut reader = WalReader::open(&wal_path).unwrap();
            let entries = reader.read_all().unwrap();
            assert_eq!(entries.len(), 1);
            match &entries[0] {
                WalEntry::MeasurementOverride {
                    bundle_name,
                    field,
                    key: k,
                    old_completed_value,
                    old_confidence,
                    new_measured_value,
                    timestamp,
                } => {
                    assert_eq!(bundle_name, "vitals");
                    assert_eq!(field, "heart_rate");
                    assert_eq!(k, &key);
                    assert!((old_completed_value - 72.5).abs() < f64::EPSILON);
                    assert!((old_confidence - 0.85).abs() < f64::EPSILON);
                    assert!((new_measured_value - 78.0).abs() < f64::EPSILON);
                    assert_eq!(*timestamp, 1710000000000);
                }
                _ => panic!("Expected MeasurementOverride"),
            }
        }

        let _ = fs::remove_file(&wal_path);
        let _ = fs::remove_dir(dir);
    }

    /// TDD-HAL-V.1: GaugeFieldSnapshotPayload round-trips byte-identically
    /// through explicit little-endian encode/decode (Bee's locked decision
    /// D-V-A). Buffer is a 90-edge × 4-component SU(2) buckyball-sized
    /// identity field (q0=1, q1=q2=q3=0 per edge); SHA-256 is initialized
    /// to zeros for this structural-only check (the SHA-recompute gate is
    /// `tdd_hal_v_1_snapshot_payload_sha256_recomputed`).
    #[cfg(feature = "gauge")]
    #[test]
    fn tdd_hal_v_1_snapshot_payload_le_roundtrip() {
        // 90 edges × 4 floats per edge = 360 entries (SU(2) identity).
        let mut buffer = Vec::with_capacity(90 * 4);
        for _ in 0..90 {
            buffer.push(1.0);
            buffer.push(0.0);
            buffer.push(0.0);
            buffer.push(0.0);
        }
        let payload = GaugeFieldSnapshotPayload {
            name: "U".to_string(),
            group: crate::gauge::Group::SU2,
            buffer: buffer.clone(),
            sha256: [0u8; 32],
        };
        let bytes = payload.to_le_bytes();
        let decoded = GaugeFieldSnapshotPayload::from_le_bytes(&bytes).unwrap();
        // Strict equality on every field — Vec<f64> equality is exact
        // here because the buffer is constructed from bit-identical
        // f64 literals (1.0, 0.0) and the LE encoding round-trip
        // preserves all 64 bits.
        assert_eq!(decoded.name, "U");
        assert_eq!(decoded.group, crate::gauge::Group::SU2);
        assert_eq!(decoded.sha256, [0u8; 32]);
        assert_eq!(decoded.buffer.len(), 360);
        assert_eq!(decoded.buffer, buffer);
        // And the whole struct (PartialEq is bit-exact on f64).
        assert_eq!(decoded, payload);
    }

    /// TDD-HAL-V.1: serialized payload size for the SU(2) buckyball
    /// snapshot matches the spec's 2880-byte buffer plus the documented
    /// framing. Buffer-only contribution is 90 × 4 × 8 = 2880 bytes
    /// (spec §0). The total entry framing is name_len_prefix(4) +
    /// name_bytes(1 for "U") + group_tag(1) + sha256(32) +
    /// buffer_len_prefix(4) = 42 framing bytes, total 2922.
    #[cfg(feature = "gauge")]
    #[test]
    fn tdd_hal_v_1_snapshot_payload_size_buckyball() {
        let buffer = vec![0.0f64; 90 * 4]; // SU(2) on the buckyball
        let payload = GaugeFieldSnapshotPayload {
            name: "U".to_string(),
            group: crate::gauge::Group::SU2,
            buffer,
            sha256: [0u8; 32],
        };
        let bytes = payload.to_le_bytes();
        // Buffer-only contribution: 360 entries × 8 bytes/entry = 2880.
        // This is the spec's headline number — the rest is framing.
        let buffer_bytes = 90 * 4 * 8;
        assert_eq!(buffer_bytes, 2880);
        // Framing: 4 (name len) + 1 ("U") + 1 (group tag SU2) + 32 (sha256)
        //         + 4 (buffer length count) = 42 bytes.
        let framing = 4 + "U".len() + 1 + 32 + 4;
        assert_eq!(framing, 42);
        assert_eq!(bytes.len(), framing + buffer_bytes);
        assert_eq!(bytes.len(), 2922);
    }

    /// TDD-HAL-V.1: SHA-256 of the buffer bytes is recomputable at
    /// decode time and must agree with the payload's `sha256` field
    /// when the buffer is intact (Bee's locked decision D-V-C: the
    /// same SHA-256 is the citation handle in the WAL entry AND the
    /// Rows envelope returned to the caller). This gate catches a bug
    /// where the payload's sha256 disagrees with the actual buffer.
    #[cfg(feature = "gauge")]
    #[test]
    fn tdd_hal_v_1_snapshot_payload_sha256_recomputed() {
        // Realistic thermalized-ish buffer: 360 distinct f64 values.
        let buffer: Vec<f64> = (0..(90 * 4))
            .map(|i| (i as f64) * 0.001 + 0.123_456_789)
            .collect();
        // Construct via the canonical helper so sha256 is the SHA over
        // the LE-encoded buffer.
        let payload =
            GaugeFieldSnapshotPayload::from_buffer("U".to_string(), crate::gauge::Group::SU2, buffer.clone());
        // Sanity: the stored sha256 is not the zero hash.
        assert_ne!(payload.sha256, [0u8; 32]);

        // Round-trip via LE bytes.
        let bytes = payload.to_le_bytes();
        let decoded = GaugeFieldSnapshotPayload::from_le_bytes(&bytes).unwrap();
        assert_eq!(decoded.buffer, buffer);
        assert_eq!(decoded.sha256, payload.sha256);

        // Re-derive SHA-256 from the decoded buffer's LE bytes; this is
        // exactly what the replay path will do. Must match the stored
        // SHA byte-for-byte.
        let recomputed = GaugeFieldSnapshotPayload::compute_buffer_sha256(&decoded.buffer);
        assert_eq!(
            recomputed, decoded.sha256,
            "SHA-256 recomputed at decode time must match payload.sha256"
        );

        // The hash is also stable across two independent computations on
        // the same buffer (sanity check the helper is deterministic).
        let again = GaugeFieldSnapshotPayload::compute_buffer_sha256(&buffer);
        assert_eq!(again, payload.sha256);
    }

    // ── Ingest write-path optimization: durability pins ──────────────────
    //
    // These tests were written BEFORE the CRC table rewrite and the
    // zero-alloc append refactor, against the original bitwise-CRC /
    // concat-Vec implementation. They pin the durability contract so the
    // optimization cannot silently change on-disk bytes, CRC values, or
    // crash-replay behavior.

    /// Bit-serial CRC-32C (Castagnoli, reflected, poly 0x82F63B78) — the
    /// original implementation, kept verbatim as a test oracle. Any faster
    /// production implementation must agree with this on every input.
    fn crc32_bitwise_oracle(data: &[u8]) -> u32 {
        let mut crc: u32 = 0xFFFF_FFFF;
        for &byte in data {
            crc ^= byte as u32;
            for _ in 0..8 {
                if crc & 1 != 0 {
                    crc = (crc >> 1) ^ 0x82F6_3B78;
                } else {
                    crc >>= 1;
                }
            }
        }
        !crc
    }

    /// CRC-32C known-answer vectors from the public literature (RFC 3720
    /// appendix / the standard Castagnoli check values). Pins the exact
    /// polynomial + reflection + init/xorout across any reimplementation.
    #[test]
    fn crc32c_known_answer_vectors() {
        assert_eq!(crc32(b""), 0x0000_0000);
        assert_eq!(crc32(b"123456789"), 0xE306_9283, "standard CRC-32C check value");
        assert_eq!(
            crc32(b"The quick brown fox jumps over the lazy dog"),
            0x2262_0404
        );
        // Oracle agrees with itself on the same vectors.
        assert_eq!(crc32_bitwise_oracle(b"123456789"), 0xE306_9283);
    }

    /// Production crc32 must be byte-identical to the bitwise oracle on
    /// pseudorandom payloads across the length spectrum (0 / 1 / sub-word /
    /// word-boundary / typical-entry ~126B / large).
    #[test]
    fn crc32_matches_bitwise_oracle_on_random_payloads() {
        let mut state: u64 = 0x9E37_79B9_7F4A_7C15;
        let mut next = move || {
            // xorshift* — deterministic, dependency-free
            state ^= state >> 12;
            state ^= state << 25;
            state ^= state >> 27;
            state.wrapping_mul(0x2545_F491_4F6C_DD1D)
        };
        for &len in &[0usize, 1, 3, 7, 8, 9, 15, 126, 127, 1000, 4096, 65536] {
            let mut data = Vec::with_capacity(len);
            while data.len() < len {
                data.extend_from_slice(&next().to_le_bytes());
            }
            data.truncate(len);
            assert_eq!(
                crc32(&data),
                crc32_bitwise_oracle(&data),
                "crc mismatch at len={len}"
            );
        }
    }

    /// Pins the exact on-disk WAL entry layout:
    ///   [u32 LE total_len = 1 + payload.len()] [u8 op] [payload] [u32 LE crc32c(op || payload)]
    /// with the CRC computed by the independent bitwise oracle. Any append-path
    /// refactor must keep the file bytes identical.
    #[test]
    fn wal_entry_on_disk_layout_pinned() {
        let dir = std::env::temp_dir().join("gigi_wal_layout_pin");
        let _ = fs::create_dir_all(&dir);
        let wal_path = dir.join("layout.wal");
        let _ = fs::remove_file(&wal_path);

        let rec = test_record();
        {
            let mut wal = WalWriter::open(&wal_path).unwrap();
            wal.log_insert("users", &rec).unwrap();
            wal.sync().unwrap();
        }
        let file_bytes = fs::read(&wal_path).unwrap();

        // Reconstruct the expected bytes independently.
        let payload = encode_insert("users", &rec);
        let mut entry = Vec::with_capacity(1 + payload.len());
        entry.push(OP_INSERT);
        entry.extend_from_slice(&payload);
        let mut expected = Vec::new();
        expected.extend_from_slice(&((entry.len()) as u32).to_le_bytes());
        expected.extend_from_slice(&entry);
        expected.extend_from_slice(&crc32_bitwise_oracle(&entry).to_le_bytes());

        assert_eq!(
            file_bytes, expected,
            "WAL on-disk entry bytes must be [len][op][payload][crc32c] with \
             the oracle CRC — byte-identical across append-path refactors"
        );

        let _ = fs::remove_file(&wal_path);
        let _ = fs::remove_dir(&dir);
    }

    /// Canonical field order pin for `encode_record_into`, checked against an
    /// oracle that does not share a line of code with it: a `BTreeMap`, whose
    /// iteration order IS sorted-by-key by construction. Exercises both
    /// branches — the inline stack-array sort (<= 16 fields, the bulk-load
    /// shape) and the heap `Vec` fallback (> 16 fields) — and asserts the two
    /// branches agree with each other and with the oracle, byte for byte.
    #[test]
    fn encode_record_field_order_is_canonical_both_branches() {
        use std::collections::BTreeMap;

        fn oracle(record: &Record) -> Vec<u8> {
            let sorted: BTreeMap<&String, &Value> = record.iter().collect();
            let mut buf = Vec::new();
            buf.extend_from_slice(&(record.len() as u32).to_le_bytes());
            for (k, v) in sorted {
                write_string(&mut buf, k);
                encode_value_into(&mut buf, v);
            }
            buf
        }

        // Keys deliberately inserted in non-sorted order and chosen so that
        // byte-order and any "natural" order disagree (z before a, digits,
        // unicode, empty key).
        let mut small = Record::new();
        for (k, v) in [
            ("zeta", Value::Integer(-9)),
            ("alpha", Value::Text("T000000".into())),
            ("", Value::Null),
            ("m10", Value::Float(2.5)),
            ("m2", Value::Bool(true)),
            ("Ω", Value::Binary(vec![1, 2, 3])),
            ("amount", Value::Float(-0.0)),
        ] {
            small.insert(k.to_string(), v);
        }
        assert!(small.len() <= 16, "small record must take the inline branch");

        let mut big = small.clone();
        for i in 0..20 {
            big.insert(format!("extra_{i:02}"), Value::Integer(i as i64));
        }
        assert!(big.len() > 16, "big record must take the Vec fallback branch");

        for rec in [&small, &big] {
            let mut got = Vec::new();
            encode_record_into(&mut got, rec);
            assert_eq!(
                got,
                oracle(rec),
                "encode_record_into diverged from the BTreeMap key-order oracle \
                 ({} fields) — WAL bytes would no longer be canonical",
                rec.len()
            );
        }

        // The two branches must also agree with each other on the SAME record:
        // encode `small` through the fallback by padding to > 16 and back is not
        // possible, so instead assert the shared prefix contract — both produce
        // the oracle, which is the transitive proof.
        let mut a = Vec::new();
        encode_record_into(&mut a, &small);
        let mut b = Vec::new();
        encode_record_into(&mut b, &small);
        assert_eq!(a, b, "encode_record_into must be deterministic");
    }

    /// Crash-replay durability pin: log a schema + many inserts covering
    /// every Value variant, sync, then drop the writer with NO checkpoint
    /// (simulated crash after fsync). A fresh reader must reproduce every
    /// record with full value fidelity, in order.
    #[test]
    fn wal_crash_replay_reproduces_all_records() {
        let dir = std::env::temp_dir().join("gigi_wal_crash_replay");
        let _ = fs::create_dir_all(&dir);
        let wal_path = dir.join("crash.wal");
        let _ = fs::remove_file(&wal_path);

        let n = 250usize;
        let make_record = |i: usize| -> Record {
            let mut r = Record::new();
            r.insert("id".into(), Value::Integer(i as i64));
            r.insert("name".into(), Value::Text(format!("user_{i} 🌍")));
            r.insert("score".into(), Value::Float(i as f64 * 0.25 - 3.0));
            r.insert("active".into(), Value::Bool(i % 2 == 0));
            r.insert("seen_at".into(), Value::Timestamp(1_710_000_000_000 + i as i64));
            r.insert(
                "embedding".into(),
                Value::Vector(vec![i as f64, -(i as f64), 0.5]),
            );
            r.insert("blob".into(), Value::Binary(vec![i as u8, 0xFF, 0x00]));
            r.insert("hole".into(), Value::Null);
            r
        };

        {
            let mut wal = WalWriter::open(&wal_path).unwrap();
            wal.log_create_bundle(&test_schema()).unwrap();
            for i in 0..n {
                wal.log_insert("users", &make_record(i)).unwrap();
            }
            wal.sync().unwrap();
            // NO checkpoint — the writer is dropped as-if the process died
            // right after the fsync returned.
        }

        let mut reader = WalReader::open(&wal_path).unwrap();
        let entries = reader.read_all().unwrap();
        assert_eq!(entries.len(), n + 1, "schema + every insert must replay");
        match &entries[0] {
            WalEntry::CreateBundle(s) => assert_eq!(s.name, "users"),
            other => panic!("entry 0 should be CreateBundle, got {other:?}"),
        }
        for i in 0..n {
            match &entries[i + 1] {
                WalEntry::Insert {
                    bundle_name,
                    record,
                } => {
                    assert_eq!(bundle_name, "users");
                    assert_eq!(
                        record,
                        &make_record(i),
                        "record {i} must replay with full value fidelity"
                    );
                }
                other => panic!("entry {} should be Insert, got {other:?}", i + 1),
            }
        }

        let _ = fs::remove_file(&wal_path);
        let _ = fs::remove_dir(&dir);
    }
}
