"""Run analytic checks and actual in-memory mechanism deletions; no empirical data."""
import argparse
import io
import json
import platform
from pathlib import Path
from types import ModuleType
import unittest
from unittest.mock import patch

import numpy
import scipy
import matplotlib
import lift_model
import test_lift_model as T


def main(destination):
    result=unittest.TextTestRunner(stream=io.StringIO()).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(T.LiftChecks))
    assert result.wasSuccessful()
    source=Path(lift_model.__file__).read_text()
    definitions=[
        ('coverage_removed','return coverage*value','return value',
         'test_coverage_is_an_exact_multiplier_and_caps_score'),
        ('correlation_ignored','math.sqrt((1+(channels-1)*correlation)/channels)','math.sqrt(1/channels)',
         'test_identical_channels_add_no_information'),
        ('true_score_conditioning_removed','p = float(ndtr(z-separation/noise_scale))',
         'p = float(ndtr(-separation/(math.sqrt(2)*noise_scale)))',
         'test_exchangeable_null_is_uniform_rank_not_independent_pairs'),
        ('rank_cutoff_removed','np.arange(min(n_wrong, cutoff-1)+1)','np.arange(n_wrong+1)',
         'test_full_rank_closed_form_and_endpoints')]
    mutations=[]
    for name,old,new,test in definitions:
        assert source.count(old)==1
        mutant=ModuleType('lift_mutant')
        exec(compile(source.replace(old,new),'<in-memory-mutant>','exec'),mutant.__dict__)
        with patch.object(T,'L',mutant):
            red=unittest.TextTestRunner(stream=io.StringIO()).run(T.LiftChecks(test))
        assert len(red.failures)==1 and not red.errors, (name,red.failures,red.errors)
        mutations.append(dict(mechanism_removed=name,test=test,assertion_failed=True,execution_errors=0))
    receipt=dict(analytic_tests=result.testsRun,analytic_tests_passed=True,removal_controls=mutations,
                 molecular_data_read=False,holdout_opened=False,
                 environment=dict(python=platform.python_version(),numpy=numpy.__version__,
                                  scipy=scipy.__version__,matplotlib=matplotlib.__version__))
    Path(destination).write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True)
    main(parser.parse_args().out)
