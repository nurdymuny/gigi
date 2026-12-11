"""Synthetic source-removal controls; never read challenge data."""
from pathlib import Path
import subprocess
import sys
import tempfile
import core as C

HERE = Path(__file__).resolve().parent
MUTANTS = [
    ('pre_score_commit_guard_removed', "    subprocess.run(['git','diff','--exit-code','HEAD','--',*paths],cwd=repo,check=True,stdout=subprocess.DEVNULL)", '    pass', 'test_commit_guard'),
    ('oracle_hash_removed', '    C.verify(path, digest)', '    pass', 'test_pinned_input_hash'),
    ('official_identity_removed', "        C.require(q['official_key'] == label['truth'], 'oracle official identity mismatch')", '        pass', 'test_identity_binding'),
    ('source_binding_removed', "    C.require(len(set(source)) == 250 and source == sorted(source) and set(source) <= excluded,\n              'oracle source population/order mismatch')", '    pass', 'test_source_order_and_exclusion'),
    ('parent_exclusion_removed', "        C.require(all(type(p) is int for p in pids) and pids == sorted(set(pids))\n                  and set(pids) <= library, 'oracle parent library mismatch')", '        pass', 'test_parent_exclusion'),
    ('catalog_binding_removed', "        C.require(label['identities'][pos] == label['truth']\n                  and canonicalize(pool.smiles.iloc[pid]) == label['truth'], 'Tier 0 catalog identity mismatch')", '        pass', 'test_truth_catalog_binding'),
    ('census_removed', "    C.require(sum(bool(x) for x in relevant) == 85, 'oracle must have 85 feasible queries')", '    pass', 'test_census'),
    ('provenance_removed', "    C.require(all(oracle.get(k) == v for k,v in expected.items()), 'oracle provenance mismatch')", '    pass', 'test_provenance'),
    ('output_isolation_removed', "    C.require(not out.resolve().is_relative_to(frozen.resolve())\n              and not frozen.resolve().is_relative_to(out.resolve()), 'separate output directory required')", '    pass', 'test_separate_output'),
    ('immutability_removed', "    C.require(tree_hashes(frozen) == before, 'frozen directory changed')", '    pass', 'test_frozen_changes_refused'),
    ('random_repetitions_collapsed', "range(32)] if name == 'random'", "range(1)] if name == 'random'", 'test_registered_statistics'),
    ('interval_adjustment_removed', ".025 if name in ('mass_only', 'random') else .05", '.05', 'test_registered_statistics'),
    ('method_check_removed', "        C.require(set(r['ranks']) == RANK_NAMES, 'registered methods differ')", '        pass', 'test_registered_statistics'),
]


def main():
    base = subprocess.run([sys.executable,'-m','unittest','test_core','test_export','test_oracle_adapter','-v'],cwd=HERE,capture_output=True,text=True)
    C.require(base.returncode == 0, base.stdout+base.stderr)
    source = (HERE/'evaluate_mac_oracle.py').read_text()
    receipts = []
    for name, old, new, test in MUTANTS:
        C.require(source.count(old) == 1, 'mutation target differs: '+name)
        with tempfile.TemporaryDirectory(prefix='relative-oracle-mutation-') as d:
            folder = Path(d)
            for n in ('core.py','run.py','test_oracle_adapter.py'):
                (folder/n).write_bytes((HERE/n).read_bytes())
            (folder/'evaluate_mac_oracle.py').write_text(source.replace(old,new))
            proc = subprocess.run([sys.executable,'-m','unittest','test_oracle_adapter.AdapterControls.'+test,'-v'],cwd=folder,capture_output=True,text=True)
            output = proc.stdout+proc.stderr
            # A missing method must become a deliberate refusal; a KeyError is
            # not accepted as a correctly enforced input contract.
            killed = proc.returncode != 0 and 'AssertionError' in output and 'FAILED (failures=' in output
            C.require(killed, 'surviving mutation: '+name+'\n'+output)
            receipts.append(dict(name=name,killed=killed,output=output))
    C.write_json(HERE/'oracle-adapter-controls.json',dict(tests=base.stderr,mutants=receipts,
        mutants_killed=len(receipts),challenge_data_read=False,
        source_sha256={n:C.sha(HERE/n) for n in ('evaluate_mac_oracle.py','test_oracle_adapter.py','check_oracle_adapter.py')},
        initial_red='ModuleNotFoundError: evaluate_mac_oracle (tests written before implementation)'))
    print(dict(tests_pass=True,mutants_killed=len(receipts)))


if __name__ == '__main__':
    main()
