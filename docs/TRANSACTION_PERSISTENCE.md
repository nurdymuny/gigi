# Durable single-bundle REST transactions

`POST /v1/bundles/{name}/transaction` now calls `Engine::execute_transaction`.
Previously it called the in-memory store directly: the endpoint acknowledged a
commit, but its records disappeared after a process restart before a snapshot.

## Commit and recovery contract

1. Parse all operations, then stage them in a private bundle. Failed validation
   changes neither the live bundle nor WAL bytes. This includes an error after
   earlier inserts, updates, increments and deletes in the same request.
2. Encode resolved record after-images and deletions in **one CRC-protected WAL
   frame**, opcode `0x10`. Encrypted fields remain sealed in the log. Increment
   replay restores its resolved value; it does not add the increment twice.
3. Write and `sync_all` that frame before publishing effects or acknowledging
   `status: committed`. The engine write lock covers the whole operation.
4. Replay applies only complete frames whose CRC and payload decode succeed.
   Both heap and snapshot-backed mmap replay understand transactions. An
   incomplete final frame contributes no changes.
5. Before accepting new writes, opening the WAL removes an incomplete suffix
   under the reader's existing CRC/recovery policy, saving its original bytes
   in `gigi.wal.torn-<uuid>`. Otherwise new commits appended after torn bytes
   would disappear at the next replay. Mid-log CRC recovery still uses the
   existing bounded resynchronisation policy; this is not corruption repair.

A transaction write/sync error truncates and syncs back to its pre-write offset.
Normal writes keep append semantics, including when startup replaces the Engine
and an older handle flushes an observability record. On Windows, rollback uses
a separate write-capable handle because append-only handles cannot truncate.
The transaction bypasses the buffered writer, so dropping that writer cannot
flush failed transaction bytes again. If rollback itself fails, the writer is
poisoned and the API reports an **indeterminate commit outcome**, requiring
restart/recovery; it does not claim a successful rollback. Persistence errors
are HTTP 503. Ordinary missing-record/validation refusals remain HTTP 409.
After an ambiguous response or connection loss, inspect records before retrying:
this endpoint does not provide an idempotency key or exactly-once network delivery.

## Scope and limits

- This fixes the single-bundle REST route and the new Engine method. It does not
  claim to redesign the separate feature-gated interactive transaction API.
- `BundleStore::execute_transaction` and `BundleMut::execute_transaction` remain
  in-memory helpers; durable callers must use the Engine method.
- Maximum 10,000 operations and 64 MiB encoded transaction payload. Staging copies
  the bundle, with O(bundle size) memory/time, like the previous rollback
  snapshot. This is a correctness fix, not a high-throughput transaction design.
- Base-key changes are refused: use delete plus insert in the same transaction.
  Timestamp coercion and base-field presence checks run before WAL writes.
  Integer overflow and nonfinite increments are refused.
- Post-commit maintenance cannot change a committed response into an apparent
  failure. An explicit checkpoint or subsequent ordinary write performs deferred
  checkpoint maintenance. Transaction-only workloads should schedule checkpoints.
- Storage that falsely acknowledges fsync and physical disk failure are outside
  these process-crash tests. No power-loss hardware test was performed.
- New WAL files containing opcode `0x10` require this engine version or later.
  Older binaries cannot replay them. Keep a backup before upgrading; do not point
  an older binary at a data directory containing these transactions.
- Previously lost transactions cannot be recovered from a WAL that never
  recorded them. Reload them from source data or a surviving snapshot.

## Reproduce the checks

Use an isolated checkout and Cargo target, with no other engine using the binary:

```powershell
$env:CARGO_TARGET_DIR = 'C:/path/to/transaction-test-target'
$env:CARGO_PROFILE_DEV_DEBUG = '0'
$env:CARGO_BUILD_JOBS = '2'
cargo test --locked --all-targets
cargo build --locked --bin gigi-stream
python scripts/verify_transaction_restart.py `
  --binary "$env:CARGO_TARGET_DIR/debug/gigi-stream.exe" `
  --output '../transaction-live-new-run'
```

The live check uses a fresh authenticated engine on `127.0.0.1`, performs mixed
operations and a deliberately failed transaction, kills its own process, then
compares exact records after two restarts. Moving a write outside the transaction
leaves a planted partial record, demonstrating that its rollback control can fail.
It never calls a snapshot endpoint. Exact HTTP receipts and binary hash are saved.

The Rust tests additionally cut a two-record transaction at **every byte offset**,
assert neither record appears, commit another record and restart again. Tests
cover both replay modes, index replacement, snapshots, encrypted fields and
injected write failure after a complete frame but before fsync acknowledgement.
An additional test opens two writer handles in sequence and verifies the newer
handle appends after records flushed by the older one instead of overwriting them.

Run actual mechanism-removal tests only in an isolated checkout, with no concurrent
build or edit. The script restores files byte-for-byte even when a check fails:

```powershell
python scripts/check_transaction_mutations.py --output '../transaction-mutants-new-run'
cargo test --locked --all-targets
cargo build --locked --bin gigi-stream
```

The mutants omit persistence, split the atomic frame, publish before durable
commit, omit torn-tail recovery, and replace append mode with a stale cursor.
Each must compile, execute exactly one
selected test, and fail an assertion. Compiler failures do not count. Rebuild
afterward so the live binary is the restored implementation.

The biochar benchmark must use its existing `frozen_v2` corpus, evaluator and
manifest without regeneration. Store the repaired run alongside the original
failure; a persistence repair does not establish better scientific fault detection
than SQLite/SciPy.
