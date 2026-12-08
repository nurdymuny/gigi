"""Live GIGI: learned contrast recovery and geometric ablations after a reversible map."""
import json,os,sys
from pathlib import Path
import numpy as np
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from casmi.folding import fit_fold,Fold
from casmi.native import NativeEngine
from casmi.bit_experiment import compress_pairs
from test_folding import fixture
DEPS=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/gigi-voracity-runtime'
OUT=ROOT/'evidence/fold-native-controls'


def normalized(matrix):
    value=matrix.toarray() if sparse.issparse(matrix) else matrix
    return value/np.linalg.norm(value,axis=0)


def main():
    records=[]
    with NativeEngine(DEPS/'target/release/gigi-stream.exe',OUT) as engine:
        data,x,_=fixture();fold=fit_fold(data,x,list(range(80)))
        y=x.toarray()[:,0]/fold.scale[0]-x.toarray()[:,1]/fold.scale[1];y/=np.linalg.norm(y)
        folded=fold.transform(x)
        def recovery(matrix,method):
            frame=engine.prepare(normalized(matrix),y)
            answer=engine.query(frame,budget=1,method=method)
            assert answer['loss']<1e-12,answer
            return answer
        for method in ['forward','v2']:
            intact=recovery(folded,method)
            failures=[]
            for name,matrix in [('remove_fold',x),('remove_contrast',folded[:,[0]])]:
                try:recovery(matrix,method)
                except AssertionError:failures.append(name)
                else:raise AssertionError(name+' escaped live gate')
            recovery(folded,method)
            raw=engine.query(engine.prepare(normalized(x),y),budget=1,method=method)
            records.append(dict(test='learned_contrast',method=method,raw_loss=raw['loss'],folded_loss=intact['loss'],
                                failed_ablations=failures,restored_pass=True))
        cases={c['name']:c for c in json.loads((DEPS/'source/tests/fixtures/voracity/reference.json').read_text())['cases']}
        for mechanism,name,disabled in [('backward','weak_difference_1009','forward_swap'),('swaps','coherent_0','hybrid'),('forward_retention_route','coherent_1','backward')]:
            case=cases[name];wanted=np.array(case['dictionary']); y=np.array(case['observation'])
            p=wanted.shape[1];rotation=np.eye(p);rotation[:2,:2]=np.array([[1,1],[1,-1]])/np.sqrt(2.)
            known=Fold(np.ones(p),rotation,[dict(shared=0,contrast=1)],'specified_test_map',tuple(range(p)))
            raw=wanted@rotation.T; actual=known.transform(sparse.csr_matrix(raw)).toarray()
            np.testing.assert_allclose(actual,wanted,atol=1e-12)
            a,b=compress_pairs([(actual,y)]);frame=engine.prepare(a,b)
            expected=case['expected']['v2']
            def gate(method):
                value=engine.query(frame,budget=case['budget'],method=method)
                assert value['support']==expected['support'],value
                np.testing.assert_allclose(value['loss'],expected['loss'],rtol=1e-8,atol=1e-9)
                return value
            gate('v2')
            try:gate(disabled)
            except AssertionError:pass
            else:raise AssertionError('disabled geometry escaped: '+mechanism)
            gate('v2')
            records.append(dict(test='specified_coordinate_map',mechanism=mechanism,disabled=disabled,assertion_failed=True,restored_pass=True))
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,
        caveat='Backward-only API ablation changes multiple paths; isolated production forward-retention mutations remain in evidence/bit-rust-controls.'),indent=2)+'\n')
    print(json.dumps(records,indent=2))


if __name__=='__main__':main()
