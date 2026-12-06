"""Compile real mutations of the production module; compiler failures do not count.

An isolated small crate compiles the exact production response.rs bytes and the
repository's integration tests with the repository's resolved dependency versions.
No live checkout is mutated. This complements, never replaces, all-target tests.
Python 3.11+, Cargo, and the main repository's downloaded dependencies required.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    source = (ROOT/'src/response.rs').read_text(encoding='utf-8')
    tests = (ROOT/'tests/forced_response.rs').read_text(encoding='utf-8')
    # Each replacement removes one real mechanism, not a test-only switch.
    mutations = [
        ('forcing', 'g[(i, n)] = f[i] / scale;', 'g[(i, n)] = 0.0;', 'singular_generator_integrates_forcing_and_source'),
        ('phase_carry', 'let mut phase_state = state.clone();', 'let mut phase_state = initial.clone();', 'loading_carries_state_on_real_nonuniform_clock'),
        ('real_clock', 'let seconds = (target - time) * req.time_unit.seconds();', 'let seconds = 0.5 * req.time_unit.seconds();', 'loading_carries_state_on_real_nonuniform_clock'),
        ('readout', 'p.c[i]\n                .iter()', 'p.c[i]\n                .iter().map(|_| &0.0)', 'readout_and_right_continuous_feedthrough'),
        ('mass_units', 'Self::Ug => 0.001,', 'Self::Ug => 1.0,', 'mixed_mass_units_preserve_physical_response'),
        ('structural_balance', 'if residual.abs() > 1e-12 * scale {', 'if false {', 'tiny_undeclared_loss_is_not_tolerated'),
        ('export_integration', 'g[(n + 1, i)] = r[i];', 'g[(n + 1, i)] = 0.0;', 'coupled_release_peak_and_exact_export'),
        ('product_integration', 'let integral = (a + b + c) / 3.0;', 'let integral = (a + c) / 2.0;', 'integrates_product_of_linear_concentration_and_flow'),
        ('right_continuous_boundary', 'if time == ends[phase_index] && phase_index + 1 < req.phases.len() {', 'if false {', 'readout_and_right_continuous_feedthrough'),
        ('unknown_field_refusal', '#[serde(deny_unknown_fields)]', '', 'unknown_fields_are_not_defaults'),
    ]
    lock = tomllib.loads((ROOT/'Cargo.lock').read_text(encoding='utf-8'))
    versions = {p['name']:p['version'] for p in lock['package'] if p['name'] in ['nalgebra','serde','serde_json','sha2']}
    env = dict(os.environ, CARGO_BUILD_JOBS='2', CARGO_PROFILE_TEST_DEBUG='0', CARGO_PROFILE_DEV_DEBUG='0', CARGO_TARGET_DIR=str(out/'target'))
    report = {'source_sha256':hashlib.sha256(source.encode()).hexdigest(), 'test_sha256':hashlib.sha256(tests.encode()).hexdigest(), 'method':'compiled production-module mutations; independent temporary crate; no compile-error kills', 'mutants':[]}
    with tempfile.TemporaryDirectory(prefix='gigi-response-mutations-') as temporary:
        crate = Path(temporary)
        (crate/'src').mkdir()
        (crate/'tests').mkdir()
        (crate/'src/lib.rs').write_text('pub mod response;\n', encoding='utf-8')
        (crate/'tests/forced_response.rs').write_text(tests, encoding='utf-8')
        manifest = '[package]\nname="response-mutation-harness"\nversion="0.1.0"\nedition="2021"\n[lib]\nname="gigi"\n[dependencies]\n'
        for name, version in versions.items():
            features = ', features=["derive"]' if name=='serde' else ', features=["preserve_order"]' if name=='serde_json' else ''
            manifest += f'{name} = {{version="={version}"{features}}}\n'
        (crate/'Cargo.toml').write_text(manifest,encoding='utf-8')
        (crate/'Cargo.lock').write_bytes((ROOT/'Cargo.lock').read_bytes())
        module=crate/'src/response.rs'
        def run(name, code, test=None):
            module.write_text(code,encoding='utf-8')
            command=['cargo','test','--offline','--test','forced_response']
            if test: command += [test,'--','--exact']
            result=subprocess.run(command,cwd=crate,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=600)
            log=result.stdout+'\n'+result.stderr
            (out/f'{name}.log').write_text(log,encoding='utf-8')
            return result.returncode,log
        status, log=run('baseline',source)
        count=re.search(r'test result: ok\. (\d+) passed;',log)
        if status or not count or int(count[1])<21: raise RuntimeError('baseline must compile and run the full nonempty response suite; see baseline.log')
        report['baseline_passed']=int(count[1])
        (out/'harness.Cargo.lock').write_bytes((crate/'Cargo.lock').read_bytes())
        print(f'Baseline: {count[1]} passed',flush=True)
        for name,old,new,test in mutations:
            hits=source.count(old)
            if hits != 1 and name != 'unknown_field_refusal': raise RuntimeError(f'{name}: ambiguous/stale source anchor ({hits})')
            if not hits: raise RuntimeError(f'{name}: no mechanism found')
            mutated=source.replace(old,new)
            status,log=run(name,mutated,test)
            killed=status==101 and f'test {test} ... FAILED' in log and 'test result: FAILED. 0 passed; 1 failed;' in log and 'error[E' not in log
            report['mutants'].append({'name':name,'test':test,'killed_by_behavioral_assertion':killed,'exit_code':status,'mutated_source_sha256':hashlib.sha256(mutated.encode()).hexdigest()})
            (out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
            print(f'{name}: {"KILLED" if killed else "INVALID OR SURVIVED"}',flush=True)
            if not killed: raise RuntimeError(f'{name}: a compiled behavioral failure was required; inspect {name}.log')
        status,log=run('restored',source)
        if status or not re.search(r'test result: ok\. '+str(report['baseline_passed'])+r' passed;',log): raise RuntimeError('restored baseline failed')
        report['restored_passed']=report['baseline_passed']
        (out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print('All mutants killed; restored baseline passed.',flush=True)


if __name__ == '__main__':
    main()
