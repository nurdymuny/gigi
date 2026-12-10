"""Synthetic tests for the original-source export, including removed safeguards."""
from pathlib import Path
import subprocess
import sys
import tempfile
import core as C

HERE = Path(__file__).resolve().parent


def main():
    base = subprocess.run([sys.executable, '-m', 'unittest', 'test_export', '-v'], cwd=HERE, capture_output=True, text=True)
    C.require(base.returncode == 0, base.stderr)
    source = (HERE/'export_oracle_on_mac.py').read_text()
    mutants = []
    for name, old, new in [
        ('NP_filter_removed', "filter=ds.field('ingest_lib') == 'enveda-np-examples'", 'filter=None'),
        ('first_source_row_replaced', "queries.setdefault(row['inchikey14'], row['normalized_smiles'])", "queries[row['inchikey14']] = row['normalized_smiles']")]:
        C.require(source.count(old) == 1, 'mutation target differs')
        with tempfile.TemporaryDirectory(prefix='oracle-export-control-') as d:
            d = Path(d)
            (d/'export_oracle_on_mac.py').write_text(source.replace(old, new))
            for n in ('test_export.py', 'core.py'):
                (d/n).write_bytes((HERE/n).read_bytes())
            p = subprocess.run([sys.executable, '-m', 'unittest', 'test_export', '-v'], cwd=d, capture_output=True, text=True)
            output = p.stdout+p.stderr
            killed = p.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=1)' in output
            C.require(killed, 'mutant did not fail by assertion: '+output)
            mutants.append(dict(name=name, killed=killed, output=output))
    C.write_json(HERE/'export-controls.json', dict(tests=base.stderr, mutants=mutants,
        exporter_sha256=C.sha(HERE/'export_oracle_on_mac.py'), real_raw_data_read=False,
        limitation='The full Mac export has not run; only the synthetic selector and its two mutants were tested.'))
    print('Export selector passes; both source-removal controls fail by assertion.')


if __name__ == '__main__':
    main()
