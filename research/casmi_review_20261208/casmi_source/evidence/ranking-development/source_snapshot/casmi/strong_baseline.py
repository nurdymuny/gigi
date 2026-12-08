"""Training-only eight-feature baseline with cross-fitted correction offsets."""
from dataclasses import dataclass
import hashlib
import numpy as np
from .bit_fit import prepare_training,fit_correction,predict


@dataclass
class Baseline:
    training_scores: np.ndarray
    external_scores: np.ndarray
    provenance: list
    models: list


def ordered(data,ids,tag):
    return sorted(ids,key=lambda i:hashlib.sha256(f'{tag}:{data.groups[i]["key"]}'.encode()).hexdigest())


def validate_provenance(records,training,external):
    if training&external:raise ValueError('training/external identity overlap')
    seen=set();external_seen=set()
    for r in records:
        fit=set(r['fit_ids']);predicted=set(r['predicted_ids'])
        if fit&predicted:raise ValueError('baseline fit/prediction overlap')
        if not fit<=training:raise ValueError('baseline fit outside allowed training identities')
        target=training if r['kind']=='oof' else external
        if not predicted<=target:raise ValueError('baseline prediction outside declared role')
        used=seen if r['kind']=='oof' else external_seen
        if used&predicted:raise ValueError('duplicate baseline predictions')
        used.update(predicted)
    if seen!=training or external_seen!=external:raise ValueError('baseline prediction coverage incomplete')


def train_baseline(data,x,ids,penalties):
    order=ordered(data,ids,'rank-baseline-tune-v1');n=max(2,len(ids)//5)
    validation=order[:n];fit=order[n:]
    if len(fit)<4:raise ValueError('at least six available training queries required')
    prepared=prepare_training(data,x,fit);trials=[]
    for penalty in penalties:
        model=fit_correction(prepared,penalty)
        score=float(np.mean(list(data.scores(predict(model,x,data.baseline),validation).values())))
        trials.append((score,penalty))
    _,penalty=max(trials,key=lambda v:(v[0],v[1]))
    model=fit_correction(prepare_training(data,x,ids),penalty)
    return model,dict(tuning_fit=fit,tuning_validation=validation,trials=trials)


def crossfit_baseline(data,x,training_ids,external_ids,folds=3,penalties=(.001,.01,.1,1.)):
    training=list(training_ids);external=list(external_ids)
    if x.shape[1]!=8:raise ValueError('strong baseline requires the eight evidence features')
    if len(set(training))!=len(training) or len(set(external))!=len(external) or set(training)&set(external):
        raise ValueError('unique disjoint baseline roles required')
    if not 2<=folds<=len(training)//6:raise ValueError('crossfit needs at least six training queries per fold')
    if not penalties or any(not np.isfinite(p) or p<=0 for p in penalties):raise ValueError('positive finite baseline penalties required')
    order=ordered(data,training,'rank-baseline-crossfit-v1')
    oof=np.full(len(data.baseline),np.nan);outside=oof.copy();provenance=[];models=[]
    for fold in range(folds):
        predicted=order[fold::folds];held=set(predicted);fit=[i for i in order if i not in held]
        model,tuning=train_baseline(data,x,fit,penalties)
        rows=data.rows(predicted);oof[rows]=predict(model,x[rows],data.baseline[rows])
        provenance.append(dict(kind='oof',fit_ids=fit,predicted_ids=predicted,**tuning));models.append(model)
    model,tuning=train_baseline(data,x,training,penalties)
    if external:
        rows=data.rows(external);outside[rows]=predict(model,x[rows],data.baseline[rows])
    provenance.append(dict(kind='external',fit_ids=training,predicted_ids=external,**tuning));models.append(model)
    validate_provenance(provenance,set(training),set(external))
    return Baseline(oof,outside,provenance,models)
