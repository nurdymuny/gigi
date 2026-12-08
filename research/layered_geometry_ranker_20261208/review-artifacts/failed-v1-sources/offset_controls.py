"""Run the actual offset tests against isolated mechanism-removal source copies."""
import contextlib
import io
import types
import unittest
import strong_offsets as original
import test_strong_offsets as tests


def run(module):
    tests.s=module
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(tests.OffsetTests))
    return result,stream.getvalue()


def main():
    source=(original.HERE/'strong_offsets.py').read_text(encoding='utf-8')
    baseline,log=run(original)
    assert baseline.wasSuccessful(),log
    patches={
        'remove_role_overlap_refusal':("require(not set(training)&set(external),'Training/external identity overlap')","pass # removed overlap refusal"),
        'remove_feature_binding':("require(array_digest(array)==expected,'Array values, shape or dtype changed')","pass # removed binding"),
        'remove_condition_features':('result=fitter(data,matrix,fitting,outside)','result=fitter(data,matrix*0.,fitting,outside)'),
        'remove_unavailable_fallback':('score[fallback]=old_offset[fallback]','score[fallback]=0.'),
        'fit_scale_on_external_queries':('selected=[i for i in training if available[i] and data.lengths[i]>0]','selected=[i for i in range(len(data.groups)) if available[i] and data.lengths[i]>0]'),
        'remove_common38_correction':("score[r]+=(centered[r]/np.asarray(model['scale']))@np.asarray(model['coefficients'])",'score[r]+=0.'),
    }
    results={}
    for name,(before,after) in patches.items():
        assert source.count(before)==1,name
        module=types.ModuleType('offset_isolated_'+name);module.__file__=str(original.HERE/'strong_offsets.py')
        exec(compile(source.replace(before,after),'<isolated_'+name+'>','exec'),module.__dict__)
        result,output=run(module)
        killed=not result.wasSuccessful();assert killed,name+' survived'
        results[name]=dict(killed=killed,failures=[case.id() for case,_ in result.failures],errors=[case.id() for case,_ in result.errors],output=output)
    restored,log=run(original);assert restored.wasSuccessful(),log
    receipt=dict(baseline_pass=True,restored_pass=True,tests=baseline.testsRun,mutants=results,
        sources={name:original.sha(original.HERE/name) for name in ('strong_offsets.py','test_strong_offsets.py','offset_controls.py')},
        method='isolated in-memory source replacements; original sources unchanged')
    original.write(original.HERE/'offset-controls.json',receipt)
    print(f'{baseline.testsRun} intact tests pass; {len(results)} source mutants killed; restored tests pass')


if __name__=='__main__':main()
