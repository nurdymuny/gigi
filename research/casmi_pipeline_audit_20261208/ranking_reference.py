"""Independent opened-development ranking replay/refit. Never opens fresh measurements.

Only the frozen admission/data loader is reused. Offsets, transforms, objective,
gradient, Hessian, fits, scores, orders and RR are implemented here independently.
Production functions are used ONLY in separately labelled planted wiring controls.
Run with voracity-casmi26/.venv/Scripts/python.exe -B this_file.
"""
import os
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable]='2'
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
sys.dont_write_bytecode=True
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

OUT=Path(__file__).resolve().parent
STUDY=OUT.parent/'layered_joint_ranking_20261207'
WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
BANK=STUDY/'local-work/full-v4'
MODELS=STUDY/'local-work/ranking-v4'
NAMES=('common_rich','greedy_joint','voracity_joint','milp_joint','separable','unlinked')

def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(np.asarray(x,dtype='<f8').tobytes()).hexdigest()
def plain(x):
    if isinstance(x,np.ndarray): return x.tolist()
    if isinstance(x,np.generic): return x.item()
    if isinstance(x,dict): return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)): return [plain(v) for v in x]
    return x
def write(name,value):
    assert name.startswith('ranking_')
    (OUT/name).write_text(json.dumps(plain(value),indent=2,allow_nan=False)+'\n',encoding='utf-8')
def rows(data,ids):
    return np.concatenate([np.arange(data.starts[i],data.starts[i+1]) for i in ids])
def order(scores,keys):
    assert np.isfinite(scores).all()
    return np.lexsort((np.asarray(keys,dtype=str),-np.asarray(scores)))
def evaluate(data,score,ids):
    rr={}; ranks={}; orders={}
    for i in ids:
        g=data.groups[i]; a,b=data.starts[i:i+2]; ix=order(score[a:b],g['candidates'])
        orders[i]=ix
        where=np.flatnonzero(np.asarray(g['candidates'])[ix]==g['key'])
        rank=int(where[0]+1) if len(where) else None
        ranks[i]=rank; rr[g['key']]=1./rank if rank is not None and rank<=25 else 0.
    return rr,ranks,orders
def offsets(data,base,stage,training,external):
    assert stage['training_ids']==training and stage['external_ids']==external
    saved=stage['baseline']; seen={'oof':set(),'external':set()}
    assert len(saved['provenance'])==len(saved['models'])
    score=np.full(len(data.baseline),np.nan)
    for record,model in zip(saved['provenance'],saved['models']):
        fit=set(record['fit_ids']); predicted=set(record['predicted_ids']); kind=record['kind']
        assert kind in seen and not fit&predicted and fit<=set(training)
        assert predicted<=(set(training) if kind=='oof' else set(external))
        assert not seen[kind]&predicted
        seen[kind]|=predicted
        r=rows(data,record['predicted_ids'])
        score[r]=float(model['beta'])*data.baseline[r]+base[r]@(np.array(model['coefficients'])/np.array(model['scale']))
    assert seen=={'oof':set(training),'external':set(external)}
    assert evaluate(data,score,external)[0]==saved['external_rr']
    return score
def center(data,matrix,available):
    result=np.array(matrix,dtype=float,copy=True)
    for i,(a,b) in enumerate(zip(data.starts[:-1],data.starts[1:])):
        if b>a: result[a:b]-=np.mean(result[a:b],axis=0)
        if not available[i]: result[a:b]=0.
    return result
def scales(data,centered,training,available):
    selected=[i for i in training if available[i] and data.lengths[i]>0]
    if not selected:return np.ones(centered.shape[1])
    second=np.array([np.mean(centered[data.starts[i]:data.starts[i+1]]**2,axis=0) for i in selected])
    return np.maximum(np.sqrt(np.mean(second,axis=0)),1e-6)
def predict(data,centered,offset,ids,model):
    score=offset.copy()
    if not model['zero']:
        r=rows(data,ids); x=centered/np.array(model['scale'])
        score[r]+=x[r]@np.array(model['coefficients'])
    return score
def training_arrays(data,centered,scale,offset,training,available):
    ids=[i for i in training if available[i] and data.lengths[i]>1 and data.groups[i]['key'] in data.groups[i]['candidates']]
    r=rows(data,ids); lengths=np.asarray(data.lengths[ids]); starts=np.r_[0,np.cumsum(lengths)[:-1]]
    truth=np.array([s+data.groups[i]['candidates'].index(data.groups[i]['key']) for s,i in zip(starts,ids)])
    return ids,centered[r]/scale,offset[r],starts,lengths,truth
class ReferenceObjective:
    def __init__(self,x,offset,starts,lengths,truth,penalty):
        self.x=x; self.offset=offset; self.starts=starts; self.lengths=lengths; self.truth=truth; self.penalty=penalty
        self.n=len(starts)
    def value_grad(self,theta):
        score=self.offset+self.x@theta
        # Direct per-query softmax, independently of the production first-row transform.
        maximum=np.maximum.reduceat(score,self.starts)
        e=np.exp(score-np.repeat(maximum,self.lengths)); sums=np.add.reduceat(e,self.starts)
        p=e/np.repeat(sums,self.lengths)
        value=np.mean(maximum+np.log(sums)-score[self.truth])+.5*self.penalty*np.dot(theta,theta)
        residual=p.copy(); residual[self.truth]-=1.
        grad=self.x.T@residual/self.n+self.penalty*theta
        return float(value),grad
    def hessian(self,theta):
        score=self.offset+self.x@theta; maximum=np.maximum.reduceat(score,self.starts)
        e=np.exp(score-np.repeat(maximum,self.lengths)); p=e/np.repeat(np.add.reduceat(e,self.starts),self.lengths)
        means=np.add.reduceat(p[:,None]*self.x,self.starts)
        return ((self.x.T@(p[:,None]*self.x))-means.T@means)/self.n+self.penalty*np.eye(self.x.shape[1])
    def finite_differences(self,theta):
        rng=np.random.default_rng(438182); dirs=[np.eye(len(theta))[-1]]
        dirs += [v/np.linalg.norm(v) for v in rng.normal(size=(3,len(theta)))]
        h=2e-5; value,g=self.value_grad(theta); H=self.hessian(theta); checks=[]
        for v in dirs:
            fp,gp=self.value_grad(theta+h*v); fm,gm=self.value_grad(theta-h*v)
            checks.append(dict(value_directional_error=abs((fp-fm)/(2*h)-g@v),
                gradient_directional_error=float(np.max(np.abs((gp-gm)/(2*h)-H@v)))))
        return checks
    def fit(self):
        result=minimize(self.value_grad,np.zeros(self.x.shape[1]),jac=True,method='L-BFGS-B',
            options=dict(maxiter=600,gtol=1e-10,ftol=1e-15,maxls=50))
        theta=result.x.copy(); refinements=0
        for _ in range(4):
            value,g=self.value_grad(theta)
            if np.linalg.norm(g)<1e-9:break
            step=np.linalg.solve(self.hessian(theta),g); theta-=step; refinements+=1
        value,g=self.value_grad(theta)
        assert np.linalg.norm(g)<1e-7
        return theta,dict(objective=value,gradient_norm=float(np.linalg.norm(g)),iterations=int(result.nit),
            refinements=refinements,optimizer_success=bool(result.success),message=str(result.message))
def distribution(values):
    x=np.array(values,float)
    if not len(x):return dict(n=0)
    return dict(n=len(x),minimum=float(x.min()),median=float(np.median(x)),mean=float(x.mean()),
        q90=float(np.quantile(x,.9)),q99=float(np.quantile(x,.99)),maximum=float(x.max()))

def wiring_controls(production,data,matrices,available,fold_records,centered,baseline_all,prediction_all):
    """Production-only tests separated from every independent calculation above."""
    result=fold_records[0]; external=result['external']; model=result['outer_models']['voracity_joint']
    def misranked(i):
        g=data.groups[i];a,b=data.starts[i:i+2]
        return (g['key'] in g['candidates'] and g['candidates'][order(prediction_all[a:b],g['candidates'])[0]]!=g['key'])
    qi=next(i for i in external if available[i] and data.lengths[i]>1 and misranked(i) and np.ptp(matrices['voracity_joint'][data.starts[i]:data.starts[i+1],38])>0)
    a,b=data.starts[qi:qi+2]; keys=data.groups[qi]['candidates']; nc=b-a
    from types import SimpleNamespace
    small=SimpleNamespace(groups=[data.groups[qi]],lengths=np.array([nc]),starts=np.array([0,nc+0]),baseline=np.zeros(nc))
    small.rows=lambda ids: np.arange(nc) if ids else np.array([],int)
    x=matrices['voracity_joint'][a:b].copy(); baseline=baseline_all[a:b].copy()
    coef=np.array(model['coefficients']); assert abs(coef[38])>1e-8
    pred=production.predict_saved(small,x,baseline,[0],np.array([True]),model)
    np.testing.assert_allclose(pred,prediction_all[a:b],atol=1e-12,rtol=1e-12)
    ix=order(pred,keys); target=keys.index(data.groups[qi]['key']); before_rank=int(np.flatnonzero(ix==target)[0]+1)
    injection=(np.ptp(pred)+10.)*model['scale'][38]/coef[38]
    injected=x.copy(); injected[target,38]+=injection
    after=production.predict_saved(small,injected,baseline,[0],np.array([True]),model)
    expected=pred+((np.arange(nc)==target)-1./nc)*injection*coef[38]/model['scale'][38]
    assert np.allclose(after,expected,atol=1e-11,rtol=1e-12)
    assert order(after,keys)[0]==target and ix[0]!=target
    # Every mutation is applied to an in-memory copy of the exact production function.
    shared_source=(STUDY.parent/'candidate_evidence_fingerprint_20261207/ranking.py').read_text(encoding='utf-8')
    tree=ast.parse(shared_source); function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='predict_saved')
    source=ast.get_source_segment(shared_source,function)
    mutants={
        'drop_added_scalar':source.replace("x /= np.asarray(model['scale'])","x[:, -1] = 0.\n    x /= np.asarray(model['scale'])"),
        'drop_entire_correction':source.replace("scores[rows] += x[rows] @ np.asarray(model['coefficients'])","scores[rows] += 0."),
        'remove_centering':source.replace('if end > start: x[start:end] -= x[start:end].mean(axis=0)','if end > start: pass'),
        'remove_scaling':source.replace("x /= np.asarray(model['scale'])","x /= 1."),
    }
    mutations={}
    for name,src in mutants.items():
        assert src!=source
        env=dict(np=np,validate_layout=production.validate_layout);exec(compile(src,'<isolated_mutant_'+name+'>','exec'),env)
        mutant=env['predict_saved'](small,injected,baseline,[0],np.array([True]),model)
        killed=not np.allclose(mutant,expected,atol=1e-11,rtol=1e-12)
        assert killed
        mutations[name]=dict(killed=killed,score_max_error=float(np.max(np.abs(mutant-expected))),
            injected_target_rank=int(np.flatnonzero(order(mutant,keys)==target)[0]+1))
    # Candidate-matrix source removal: remove the scalar column mechanism in memory.
    tree=ast.parse((STUDY/'rank.py').read_text(encoding='utf-8'))
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='candidate_matrix')
    src=ast.get_source_segment((STUDY/'rank.py').read_text(encoding='utf-8'),fn)
    changed=src.replace('masked=np.where(mask,scalar,0.)','masked=np.zeros_like(scalar)')
    env=dict(np=np,require=production.require);exec(compile(changed,'<isolated_matrix_mutant>','exec'),env)
    expected_matrix=production.candidate_matrix(x[:,:38],x[:,38],np.ones(nc,bool),'joint')
    mutant_matrix=env['candidate_matrix'](x[:,:38],x[:,38],np.ones(nc,bool),'joint')
    assert not np.array_equal(expected_matrix,mutant_matrix)
    mutations['remove_scalar_append']=dict(killed=True,max_error=float(np.max(np.abs(expected_matrix-mutant_matrix))))
    masked=production.candidate_matrix(injected[:,:38],injected[:,38],np.zeros(nc,bool),'joint')
    assert np.all(masked[:,38]==0)
    absent=production.predict_saved(small,injected,baseline,[0],np.array([False]),model)
    assert np.array_equal(absent,baseline)
    # Stable lexical tie and beyond-25 loss of resolution are deliberate metric behavior.
    tie=order(np.array([2.,2.,1.]),['Z','A','B']).tolist();assert tie==[1,0,2]
    return dict(production_functions_used_only_here=['predict_saved','candidate_matrix','validate_layout'],
        query_index=qi,candidates=nc,target_candidate=keys[target],target_is_truth=True,actual_saved_baseline=True,before_rank=before_rank,after_rank=1,
        raw_feature_injection=float(injection),scalar_coefficient=float(coef[38]),scale=float(model['scale'][38]),
        score_expected_max_error=float(np.max(np.abs(after-expected))),source_removal_controls=mutations,
        masked_injection_zeroed=True,original_unavailable_exact_baseline=True,lexical_tie_order=tie)

def main():
    began=time.perf_counter()
    spec=importlib.util.spec_from_file_location('ranking_audit_admission',STUDY/'rank.py')
    production=importlib.util.module_from_spec(spec);sys.modules[spec.name]=production;spec.loader.exec_module(production)
    data,base,matrices,available,fresh,inputs=production.load_inputs(BANK)
    print('Admitted opened development',len(data.groups),int(data.starts[-1]),flush=True)
    assert len(data.groups)==1280 and not {g['key'] for g in data.groups}&set(fresh)
    assert read(MODELS/'ranking-freeze.json')['inputs']==inputs
    # Direct per-file scalar inspection independently verifies loader mask/column wiring.
    census=read(BANK/'census.json'); raw={k:[] for k in ('greedy','voracity','milp')}; bank_records=[]
    for i,r in enumerate(census['records']):
        with np.load(BANK/r['file'],allow_pickle=False) as values:
            mask=bool(available[i] and r['pair_count']>0 and len(values['certified']) and np.all(values['certified']))
            a,b=data.starts[i:i+2]
            for name in raw:
                v=np.array(values[name]);raw[name].append(v)
                assert np.array_equal(matrices[name+'_joint'][a:b,38],v if mask else np.zeros(b-a))
                assert np.array_equal(matrices[name+'_joint'][a:b,:38],matrices['common_rich'][a:b])
            g=values['greedy'];v=values['voracity'];diff=v-g
            bank_records.append(dict(index=i,key=data.groups[i]['key'],candidates=b-a,joint_available=mask,
                original_available=bool(available[i]),pair_count=r['pair_count'],raw_different_rows=int(np.count_nonzero(diff)),
                raw_max_abs_difference=float(np.max(np.abs(diff))) if len(diff) else 0,
                raw_l2_difference=float(np.linalg.norm(diff)),raw_constant_difference=bool(len(diff)>0 and np.ptp(diff)==0)))
    raw={k:np.concatenate(v) for k,v in raw.items()}
    centered={name:center(data,x,available) for name,x in matrices.items()}
    fold_records=[read(MODELS/f'fold-{f}.json') for f in range(5)]
    index={g['key']:i for i,g in enumerate(data.groups)}
    replays=[];refits=[];choices=[];query_records={r['index']:r for r in bank_records};out_scores={n:np.zeros(len(data.baseline)) for n in ('baseline',)+NAMES}
    fingerprints=[];trace_candidates=[];all_coefficients=[];offset_checks=[]
    for fold,result in enumerate(fold_records):
        prior=read(WORK/f'evidence/ranking-development-v2/fold-{fold}.json')
        training=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']]
        hold=[index[k] for k in prior['inner_validation']]; fitting=[i for i in training if i not in set(hold)]
        assert not set(training)&set(external) and set(hold)<=set(training)
        inner=offsets(data,base,prior['inner_stage'],fitting,hold)
        outer=offsets(data,base,prior['outer_stage'],training,external)
        offset_checks.append(dict(fold=fold,inner_provenance_records=len(prior['inner_stage']['baseline']['models']),
            outer_provenance_records=len(prior['outer_stage']['baseline']['models']),inner_external_rr_exact=True,outer_external_rr_exact=True))
        assert result['training']==training and result['external']==external and result['inner_validation']==hold
        extrows=rows(data,external);out_scores['baseline'][extrows]=outer[extrows]
        local_scores={};fold_heads={}
        for name in NAMES:
            for stage,train,test,offset,models in (
                ('inner',fitting,hold,inner,result['inner_options'][name][1:]),
                ('outer',training,external,outer,[result['outer_models'][name]])):
                scale=scales(data,centered[name],train,available)
                for model in models:
                    rr,ranks,orders=evaluate(data,predict(data,centered[name],offset,test,model),test)
                    score=predict(data,centered[name],offset,test,model); targetrows=rows(data,test)
                    assert rr==model['rr'];exact_hash=digest(score[targetrows])==model['candidate_scores_sha256']
                    # Floating-point byte equality is recorded rather than used as rank correctness.
                    rec=dict(fold=fold,pipeline=name,stage=stage,zero=model['zero'],score_hash_exact=exact_hash,
                        rr_exact=True,mrr=float(np.mean(list(rr.values()))),penalty=model.get('penalty'))
                    if not model['zero']:
                        assert np.array_equal(scale,np.asarray(model['scale']))
                        ids,x,off,starts,lengths,truth=training_arrays(data,centered[name],scale,offset,train,available)
                        assert ids==model['training_ids']
                        objective=ReferenceObjective(x,off,starts,lengths,truth,model['penalty'])
                        theta=np.array(model['coefficients']);value,gradient=objective.value_grad(theta)
                        gap=float(gradient@gradient/(2*model['penalty']));assert gap<=1e-10
                        rec.update(scale_exact=True,objective=value,stationarity_gap=gap,gradient_norm=float(np.linalg.norm(gradient)),
                            training_queries=len(ids),zero_coefficients=np.flatnonzero(theta==0).tolist())
                        if stage=='outer':
                            all_coefficients.append(dict(fold=fold,pipeline=name,penalty=model['penalty'],coefficients=theta,scale=scale))
                            fitted,fitinfo=objective.fit()
                            fitmodel=dict(model,coefficients=fitted)
                            fitted_score=predict(data,centered[name],offset,test,fitmodel)
                            fitrr,fitranks,fitorders=evaluate(data,fitted_score,test)
                            assert fitrr==rr
                            changed_order=sum(not np.array_equal(orders[i],fitorders[i]) for i in test)
                            recfit=dict(fold=fold,pipeline=name,penalty=model['penalty'],**fitinfo,
                                max_abs_coefficient_error=float(np.max(np.abs(fitted-theta))),
                                max_abs_external_score_error=float(np.max(np.abs(fitted_score[targetrows]-score[targetrows]))),
                                full_order_changed_queries=changed_order,true_rank_changed_queries=sum(fitranks[i]!=ranks[i] for i in test),
                                rr_exact=True,objective_difference=float(fitinfo['objective']-value))
                            if fold==0 and name in ('common_rich','greedy_joint','voracity_joint'):
                                recfit['finite_difference_checks']=objective.finite_differences(theta+np.linspace(-.03,.04,len(theta)))
                            refits.append(recfit)
                    replays.append(rec)
                    if stage=='outer':
                        local_scores[name]=score;out_scores[name][extrows]=score[extrows]
                        fold_heads[name]=model
            opts=result['inner_options'][name];zero_rr=evaluate(data,inner,hold)[0]
            assert opts[0]['rr']==zero_rr and opts[0]['mrr']==float(np.mean(list(zero_rr.values())))
            selected=sorted(opts,key=lambda m:(m['mrr'],bool(m['zero']),m.get('penalty',0)))[-1]
            expected={k:selected[k] for k in ('zero','penalty','kappa','mrr') if k in selected}
            assert result['choices'][name]==expected
            assert result['outer_models'][name]['zero']==selected['zero']
            if not selected['zero']:assert result['outer_models'][name]['penalty']==selected['penalty']
            choices.append(dict(fold=fold,pipeline=name,choice=expected,options=[{k:o[k] for k in ('zero','penalty','mrr') if k in o} for o in opts]))
        gs=local_scores['greedy_joint'];vs=local_scores['voracity_joint']
        gm=fold_heads['greedy_joint'];vm=fold_heads['voracity_joint']
        for qi in external:
            a,b=data.starts[qi:qi+2]; rec=query_records[qi];g=data.groups[qi]; nc=b-a
            gx=centered['greedy_joint'][a:b]/np.asarray(gm['scale']);vx=centered['voracity_joint'][a:b]/np.asarray(vm['scale'])
            gc=np.array(gm['coefficients']);vc=np.array(vm['coefficients'])
            scalar_g=gx[:,38]*gc[38];scalar_v=vx[:,38]*vc[38]
            rich_delta=vx[:,:38]@vc[:38]-gx[:,:38]@gc[:38]
            delta=vs[a:b]-gs[a:b]
            go=order(gs[a:b],g['candidates']);vo=order(vs[a:b],g['candidates'])
            gt=int(np.flatnonzero(np.array(g['candidates'])[go]==g['key'])[0]+1) if g['key'] in g['candidates'] else None
            vt=int(np.flatnonzero(np.array(g['candidates'])[vo]==g['key'])[0]+1) if g['key'] in g['candidates'] else None
            position_g=np.empty(nc,int);position_g[go]=np.arange(nc);position_v=np.empty(nc,int);position_v[vo]=np.arange(nc)
            rec.update(fold=fold,masked_different_rows=int(np.count_nonzero(matrices['voracity_joint'][a:b,38]-matrices['greedy_joint'][a:b,38])),
                centered_max_abs_difference=float(np.max(np.abs(centered['voracity_joint'][a:b,38]-centered['greedy_joint'][a:b,38]))) if nc else 0,
                scaled_scalar_max_abs_difference=float(np.max(np.abs(vx[:,38]-gx[:,38]))) if nc else 0,
                scalar_contribution_max_abs_difference=float(np.max(np.abs(scalar_v-scalar_g))) if nc else 0,
                common38_contribution_max_abs_difference=float(np.max(np.abs(rich_delta))) if nc else 0,
                score_max_abs_difference=float(np.max(np.abs(delta))) if nc else 0,
                contribution_decomposition_max_error=float(np.max(np.abs(delta-rich_delta-(scalar_v-scalar_g)))) if nc else 0,
                scores_equal_exact=bool(np.array_equal(gs[a:b],vs[a:b])),full_order_equal=bool(np.array_equal(go,vo)),
                candidate_positions_changed=int(np.count_nonzero(position_g-position_v)),top25_order_equal=bool(np.array_equal(go[:25],vo[:25])),
                top1_equal=bool(nc==0 or go[0]==vo[0]),greedy_truth_rank=gt,voracity_truth_rank=vt,
                greedy_rr=1./gt if gt is not None and gt<=25 else 0.,voracity_rr=1./vt if vt is not None and vt<=25 else 0.,
                greedy_exact_score_ties=nc-len(np.unique(gs[a:b])),voracity_exact_score_ties=nc-len(np.unique(vs[a:b])))
            if gt is not None:
                truth=g['candidates'].index(g['key']); others=np.array([j for j in range(nc) if j!=truth],dtype=int)
                margins_g=gs[a+truth]-gs[a+others]; margins_v=vs[a+truth]-vs[a+others]
                crossings=(position_g[others]<position_g[truth])!=(position_v[others]<position_v[truth])
                direction=margins_v-margins_g
                opposing=(margins_g*direction)<0
                multipliers=-margins_g[opposing]/direction[opposing]
                rec.update(truth_pair_crossings=int(crossings.sum()),
                    min_absolute_truth_margin_greedy=float(np.min(np.abs(margins_g))) if len(others) else None,
                    max_truth_margin_perturbation=float(np.max(np.abs(margins_v-margins_g))) if len(others) else 0,
                    min_gv_delta_multiplier_for_truth_crossing=float(np.min(multipliers)) if len(multipliers) else None,
                    smallest_raw_greedy_scalar_change_for_truth_crossing=float(np.min(np.abs(margins_g))*gm['scale'][38]/abs(gc[38])) if len(others) and gc[38]!=0 else None,
                    uniform_margin_bound_prevents_flip=bool(len(others)==0 or np.min(np.abs(margins_g))>np.max(np.abs(margins_v-margins_g))))
            fingerprints.append(dict(index=qi,greedy_scores_sha256=digest(gs[a:b]),voracity_scores_sha256=digest(vs[a:b]),
                greedy_order_sha256=hashlib.sha256(go.astype('<i8').tobytes()).hexdigest(),voracity_order_sha256=hashlib.sha256(vo.astype('<i8').tobytes()).hexdigest()))
        print('Completed independent outer refits and inner replay fold',fold,flush=True)
        write('ranking_progress.json',dict(completed_folds=fold+1,replays=replays,refits=refits))
    records=[query_records[i] for i in range(1280)]
    metric={}; all_orders={};all_ranks={}
    for name,score in out_scores.items():
        rr,ranks,orders=evaluate(data,score,list(range(1280)))
        saved={k:v for result in fold_records for k,v in result['scores'][name].items()}
        assert rr==saved
        metric[name]=dict(mrr_at25=float(np.mean(list(rr.values()))),untruncated_mrr=float(np.mean([1/r if r else 0 for r in ranks.values()])),
            top1=sum(v==1 for v in rr.values()),missing_truth=sum(r is None for r in ranks.values()),truth_beyond25=sum(r is not None and r>25 for r in ranks.values()))
        all_orders[name]=orders;all_ranks[name]=ranks
    comparisons={}
    for name in NAMES:
        for ref in ('baseline','common_rich','greedy_joint'):
            if name==ref:continue
            comparisons[name+'_vs_'+ref]=dict(full_order_changed_queries=sum(not np.array_equal(all_orders[name][i],all_orders[ref][i]) for i in range(1280)),
                truth_rank_changed_queries=sum(all_ranks[name][i]!=all_ranks[ref][i] for i in range(1280)))
    masks=np.array([r['joint_available'] for r in records]);rawdiff=raw['voracity']-raw['greedy']
    summary=dict(scope='opened-development-only independent replay/refits; fresh measurement paths never opened',molecules=1280,candidate_entries=len(rawdiff),
        original_available=int(available.sum()),joint_available=int(masks.sum()),baseline_fallbacks=int((~available).sum()),
        raw_gv_difference=dict(candidate_rows=int(np.count_nonzero(rawdiff)),queries=sum(r['raw_different_rows']>0 for r in records),
            masked_away_queries=sum(r['raw_different_rows']>0 and not r['joint_available'] for r in records),max_abs=float(np.max(np.abs(rawdiff)))),
        masked_gv_difference_queries=sum(r['masked_different_rows']>0 for r in records),
        centered_gv_difference_queries=sum(r['centered_max_abs_difference']>0 for r in records),
        score_difference_queries=sum(not r['scores_equal_exact'] for r in records),
        full_order_changed_queries=sum(not r['full_order_equal'] for r in records),
        top25_order_changed_queries=sum(not r['top25_order_equal'] for r in records),
        top1_changed_queries=sum(not r['top1_equal'] for r in records),
        true_rank_changed_queries=sum(r['greedy_truth_rank']!=r['voracity_truth_rank'] for r in records),
        rr_changed_queries=sum(r['greedy_rr']!=r['voracity_rr'] for r in records),
        truth_pair_crossings=sum(r.get('truth_pair_crossings',0) for r in records),
        nontruth_candidate_positions_changed=sum(r['candidate_positions_changed'] for r in records),
        distribution={k:distribution([r[k] for r in records]) for k in ('score_max_abs_difference','scalar_contribution_max_abs_difference','common38_contribution_max_abs_difference')},
        replay_count=len(replays),replay_score_hashes_exact=sum(r['score_hash_exact'] for r in replays),
        independent_refits=len(refits),refit_rr_exact=all(r['rr_exact'] for r in refits),
        max_refit_coefficient_error=max(r['max_abs_coefficient_error'] for r in refits),
        max_saved_stationarity_gap=max(r.get('stationarity_gap',0) for r in replays),
        max_refit_gradient_norm=max(r['gradient_norm'] for r in refits),
        metrics=metric,comparisons=comparisons,seconds=time.perf_counter()-began)
    controls=wiring_controls(production,data,matrices,available,fold_records,centered,out_scores['baseline'],out_scores['voracity_joint'])
    # Preserve a row-level decomposition for the strongest raw discrepancy and largest rank perturbation.
    example_groups={
        'largest_raw_difference':sorted(records,key=lambda r:r['raw_max_abs_difference'],reverse=True)[:1],
        'largest_score_difference':sorted(records,key=lambda r:r['score_max_abs_difference'],reverse=True)[:1],
        'changed_order_same_truth_rank':sorted([r for r in records if not r['full_order_equal'] and r['greedy_truth_rank']==r['voracity_truth_rank']],key=lambda r:r['candidate_positions_changed'],reverse=True)[:1],
        'truth_beyond25':sorted([r for r in records if r['greedy_truth_rank'] is not None and r['greedy_truth_rank']>25],key=lambda r:r['score_max_abs_difference'],reverse=True)[:1],
        'masked_joint_scalar':sorted([r for r in records if not r['joint_available'] and r['original_available']],key=lambda r:r['raw_max_abs_difference'],reverse=True)[:1]}
    examples=list({r['index']:r for group in example_groups.values() for r in group}.values())
    write('ranking_walkthroughs.json',{label:group[0] if group else None for label,group in example_groups.items()})
    for rec in examples:
        qi=rec['index'];a,b=data.starts[qi:qi+2];g=data.groups[qi];fold=rec['fold'];models=fold_records[fold]['outer_models']
        xs={n:centered[n][a:b]/np.array(models[n]['scale']) for n in ('greedy_joint','voracity_joint')}
        for j,key in enumerate(g['candidates']):
            trace_candidates.append(dict(query_index=qi,candidate_index=j,candidate_key=key,is_truth=key==g['key'],
                raw_greedy=float(raw['greedy'][a+j]),raw_voracity=float(raw['voracity'][a+j]),
                masked_greedy=float(matrices['greedy_joint'][a+j,38]),masked_voracity=float(matrices['voracity_joint'][a+j,38]),
                centered_greedy=float(centered['greedy_joint'][a+j,38]),centered_voracity=float(centered['voracity_joint'][a+j,38]),
                scaled_greedy=float(xs['greedy_joint'][j,38]),scaled_voracity=float(xs['voracity_joint'][j,38]),
                greedy_scalar_contribution=float(xs['greedy_joint'][j,38]*models['greedy_joint']['coefficients'][38]),
                voracity_scalar_contribution=float(xs['voracity_joint'][j,38]*models['voracity_joint']['coefficients'][38]),
                baseline=float(out_scores['baseline'][a+j]),greedy_score=float(out_scores['greedy_joint'][a+j]),voracity_score=float(out_scores['voracity_joint'][a+j])))
    paths=[STUDY/'rank.py',STUDY.parent/'candidate_evidence_fingerprint_20261207/ranking.py',
        WORK/'casmi/rank_certified.py',WORK/'casmi/rank_voracity.py',WORK/'casmi/bit_fit.py',WORK/'casmi/ranking.py',WORK/'scripts/run_fragment_f2.py',
        BANK/'census.json',BANK/'feature-freeze.json',MODELS/'ranking-freeze.json',MODELS/'results.json',Path(__file__)]
    paths += [MODELS/f'fold-{f}.json' for f in range(5)]
    hashes={str(p):sha(p) for p in paths}
    write('ranking_summary.json',summary);write('ranking_all1280.json',records);write('ranking_score_order_hashes.json',fingerprints)
    write('ranking_refits.json',refits);write('ranking_replays.json',replays);write('ranking_choices.json',choices)
    write('ranking_coefficients.json',all_coefficients);write('ranking_injection_controls.json',controls)
    write('ranking_trace_candidates.json',trace_candidates);write('ranking_source_hashes.json',hashes);write('ranking_offset_checks.json',offset_checks)
    print(json.dumps(plain(summary),indent=2),flush=True)
if __name__=='__main__':main()
