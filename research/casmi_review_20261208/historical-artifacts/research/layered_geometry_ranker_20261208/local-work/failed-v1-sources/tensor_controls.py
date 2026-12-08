"""Actually replace tensor conversion mechanisms and run planted gates."""
import ast
import hashlib
import inspect
import json
from pathlib import Path
import textwrap
import unittest
import io
import tensor_bank as bank
import test_tensor_bank as tests

HERE=Path(__file__).resolve().parent


def run(test=None):
    stream=io.StringIO()
    suite=unittest.defaultTestLoader.loadTestsFromName('TensorTests.'+test,tests) if test else unittest.defaultTestLoader.loadTestsFromModule(tests)
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    return dict(pass_all=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),output=stream.getvalue())


def main():
    baseline=run();assert baseline['pass_all']
    original=bank.tensorize;source=textwrap.dedent(inspect.getsource(original))
    changes={
        'remove_all_relations':('enumerate(problem.factors)','enumerate(())','test_keeps_every_alternative_peak_layer_and_energy'),
        'remove_raw_energy_vector':("out['layer_energy_values'].extend((raw/100.).tolist())","out['layer_energy_values'].extend([])",'test_keeps_every_alternative_peak_layer_and_energy'),
        'erase_residual_sign':("[weights[pi],node['rho'],float(node['root'])","[weights[pi],abs(node['rho']),float(node['root'])",'test_signed_residual_and_mass_preserved'),
        'erase_actual_energy_gap':('gap=abs(scalar[li]-scalar[ri])/100. if known else 0.','gap=0.','test_energy_factor_uses_actual_gap'),
        'invent_known_assignment':("out['selected_known']=[False]*n","out['selected_known']=[True]*n",'test_unknown_selection_is_not_observed_false'),
        'accept_stale_geometry':("require(problem is None or problem.digest==fresh.digest,'Supplied geometry differs from current observations')","pass",'test_stale_supplied_geometry_is_refused'),
        'hide_invalid_energy':("require(not len(raw) or (np.isfinite(raw).all() and (raw>=0).all()),'Invalid recorded energy: refuse rather than substitute missing')","pass",'test_invalid_energy_refuses_instead_of_becoming_missing'),
        'erase_hydrogen_shift':("out['node_h_shift'].append(int(node['id'].split(':')[2])-2)","out['node_h_shift'].append(0)",'test_hydrogen_shift_and_double_precision_are_retained'),
    }
    receipts={}
    try:
        for name,(before,after,test) in changes.items():
            assert source.count(before)==1,name
            namespace=dict(bank.__dict__);exec(compile(ast.parse(source.replace(before,after,1)),name,'exec'),namespace)
            bank.tensorize=namespace['tensorize'];receipt=run(test)
            assert not receipt['pass_all'] and receipt['failures']>0 and receipt['errors']==0,(name,receipt)
            receipts[name]=dict(killed=True,**receipt)
    finally:bank.tensorize=original
    restored=run();assert restored['pass_all']
    result=dict(baseline=baseline,mutants=receipts,restored=restored,
                source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('tensor_bank.py','test_tensor_bank.py','tensor_controls.py')})
    (HERE/'tensor-controls.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(f'{baseline["tests"]} tests pass;{len(receipts)} tensor source removals detected;restored green')


if __name__=='__main__':main()
