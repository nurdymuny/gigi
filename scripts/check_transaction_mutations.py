"""Remove transaction mechanisms in an ISOLATED checkout; require assertion failures.

Each source file is restored byte-for-byte in finally. Do not run concurrently
with another build or editor. Output must be a new directory. No fixture changes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    engine = root / 'src/engine_transaction.rs'
    wal = root / 'src/wal.rs'
    commit = '''        self.wal.commit_transaction(bundle_name, &logged)
            .map_err(|e| format!("transaction persistence failed: {e}"))?;'''
    publish = '''        let mut target = self.bundle_mut(bundle_name).expect("validated transaction bundle");
        apply_transaction(&mut target, &schema, &changes);'''
    torn = 'every_torn_transaction_prefix_is_atomic_and_followed_by_durable_commits'
    cases = [
        ('omit_durable_commit', engine, commit, '        let _ = &logged;',
         ['--test', 'transaction_durability', 'committed_transaction_survives_restart']),
        ('split_atomic_frame', engine, commit,
         '''        for change in &logged {
            self.wal.commit_transaction(bundle_name, std::slice::from_ref(change))
                .map_err(|e| format!("transaction persistence failed: {e}"))?;
        }''', ['--test', 'transaction_durability', torn]),
        ('publish_before_durable_commit', engine, commit + '\n' + publish,
         publish + '\n' + commit,
         ['--lib', 'engine::transaction_persistence::tests::failed_commit_is_not_published_and_does_not_reappear_on_restart']),
        ('omit_torn_tail_recovery', wal, '        transaction_persistence::recover_tail(path)?;',
         '        // MUTANT: append behind torn bytes.', ['--test', 'transaction_durability', torn]),
        ('replace_append_with_stale_cursor', wal,
         '        let file = OpenOptions::new().create(true).append(true).open(path)?;',
         '''        let mut file = OpenOptions::new().create(true).truncate(false).read(true).write(true).open(path)?;
        file.seek(SeekFrom::End(0))?;''',
         ['--lib', 'wal::transaction_persistence::tests::transaction_append_does_not_overwrite_records_from_an_older_handle']),
    ]
    results = []
    env = dict(os.environ, CARGO_PROFILE_DEV_DEBUG='0', CARGO_BUILD_JOBS='2')
    try:
        for name, path, needle, replacement, test in cases:
            original = path.read_bytes()
            # Preserve line endings on disk, but exact-match source logically.
            source = original.decode().replace('\r\n', '\n')
            assert source.count(needle) == 1, (name, 'mutation anchor drift')
            try:
                path.write_text(source.replace(needle, replacement), encoding='utf-8', newline='\n')
                command = ['cargo', 'test', '--locked', *test, '--', '--exact', '--nocapture']
                process = subprocess.run(command, cwd=root, env=env, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, text=True, timeout=600)
                (out / (name + '.log')).write_text(process.stdout, encoding='utf-8')
                caught = (process.returncode != 0 and 'test result: FAILED.' in process.stdout
                          and 'panicked at' in process.stdout and 'running 1 test' in process.stdout)
                results.append({'mutation': name, 'command': command, 'exit_code': process.returncode,
                                'behavioral_failure': caught, 'original_sha256': hashlib.sha256(original).hexdigest()})
                print(name, 'caught' if caught else 'NOT CAUGHT', flush=True)
                assert caught, f'{name}: expected an executed assertion failure, see log'
            finally:
                path.write_bytes(original)
                assert path.read_bytes() == original
    finally:
        (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
