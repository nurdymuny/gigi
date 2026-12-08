"""Retrospective diagnostics of frozen development runs; no fitting or fresh data."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
import json,sys
from pathlib import Path
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import load,sha
from casmi.ranking import stable_rank
OUT=ROOT/'evidence/voracity-diagnosis'
SOURCE=ROOT/'evidence/fold-experiment'
DEPS=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/fold-v1/native'


def main():
    data,matrices=load();bits=matrices['bits'];del matrices
    index={g['key']:i for i,g in enumerate(data.groups)}
    records={};source_hashes={}
    for rule in ['variance','hash']:
        frames=[];screen=Counter();objective=[];fold_usage=Counter()
        for path in sorted(SOURCE.glob(f'{rule}-*-*.json')):
            r=json.loads(path.read_text());source_hashes[path.name]=sha(path)
            small=bits[:,r['map']['columns']].toarray()
            # Inspect every inner/full native decision, including unselected budgets.
            receipt_path=DEPS/f'{rule}-{r["repeat"]}-{r["fold"]}/receipts.json'
            assert sha(receipt_path)==r['receipt_sha256']
            receipt=json.loads(receipt_path.read_text());group=-1;current=None
            for call in receipt['receipts']:
                if call['path'].endswith('/prepare'):
                    group+=1; current={};frames.append(current)
                    current.update(representation=['raw','raw','folded','folded'][group],
                                   stage=['inner','full','inner','full'][group],proposals={})
                elif call['path'].endswith('/query'):
                    req=call['request'];current['proposals'][f'{req["method"]}:{req["budget"]}']=call['result']['results'][0]
            assert group==3
            # A row diagnostic of the frozen objective using its saved calibration.
            models=[v['model'] for rep in r['representations'].values() for v in rep['choices'].values() if not v['model'].get('zero_correction')]
            if models:
                beta=models[0]['beta'];assert all(abs(m['beta']-beta)<1e-6 for m in models)
                sums=np.zeros(6);pairs=0;queries=0;pair_x=[];pair_y=[];pair_bin=[]
                for key in r['train']:
                    i=index[key];g=data.groups[i]
                    if key not in g['candidates'] or len(g['candidates'])<2:continue
                    pos=g['candidates'].index(key);b=data.baseline[data.starts[i]:data.starts[i+1]]
                    neg=[j for j in stable_rank(b,g['candidates']) if j!=pos][:8]
                    margin=beta*(b[pos]-b[neg]);loss=(1-margin)**2/len(neg)
                    masks=[margin>1,(margin>0)&(margin<=1),margin<=0]
                    lo=data.starts[i]
                    pair_x.extend((small[lo+pos]-small[lo+np.array(neg)])/np.sqrt(len(neg)))
                    pair_y.extend((1-margin)/np.sqrt(len(neg)))
                    pair_bin.extend(np.select(masks,[0,1,2]))
                    sums[:3]+=[loss[mask].sum() for mask in masks]
                    sums[3:]+=[mask.sum() for mask in masks];pairs+=len(neg);queries+=1
                # Independently reconstruct the original uncompressed fit. No refitting.
                dx=np.array(pair_x);y=np.array(pair_y);bins=np.array(pair_bin)
                active=r['representations']['raw']['active'];norm=np.linalg.norm(dx,axis=0)
                normalized=dx[:,active]/norm[active]
                native=r['representations']['raw']['native_proposals']['forward:4']
                residual=y-normalized[:,native['support']]@np.array(native['coefficients'])
                error=abs(float(residual@residual)-native['loss'])
                np.testing.assert_allclose(residual@residual,native['loss'],rtol=1e-8,atol=1e-8)
                np.testing.assert_allclose(y@y,sums[:3].sum(),rtol=1e-12)
                after=np.array([np.sum(residual[bins==b]**2) for b in range(3)])
                objective.append(dict(file=path.name,beta=beta,pairs=pairs,queries=queries,
                                      loss_by_margin_bin=sums[:3].tolist(),pairs_by_margin_bin=sums[3:].astype(int).tolist(),
                                      raw_forward_budget4_loss_by_bin=after.tolist(),native_loss_reconstruction_error=error))
            # Can the screened dictionary distinguish the answer from the baseline winner?
            for key in r['test']:
                i=index[key];g=data.groups[i];screen['query_fold_evaluations']+=1
                if key not in g['candidates']:
                    screen['answer_absent']+=1;continue
                lo,hi=data.starts[i:i+2];pos=g['candidates'].index(key)
                top=stable_rank(data.baseline[lo:hi],g['candidates'])[0]
                if top==pos:screen['baseline_top1_correct']+=1;continue
                screen['available_answer_below_top1']+=1
                if np.array_equal(small[lo+pos],small[lo+top]):
                    screen['screen_cannot_distinguish_answer_from_winner']+=1
                    if (bits[lo+pos]-bits[lo+top]).nnz:
                        screen['full_bits_can_distinguish_screen_cannot']+=1
            choice=r['representations']['folded']['choices']['v2']
            active=r['representations']['folded']['active']
            selected={active[j] for j in choice['support']}
            contrasts={p['contrast'] for p in r['map']['pairs']};shared={p['shared'] for p in r['map']['pairs']}
            fold_usage['full_fits']+=1;fold_usage['nonzero_corrections']+=bool(selected)
            fold_usage['fits_selecting_contrast']+=bool(selected&contrasts)
            fold_usage['contrast_coordinates_selected']+=len(selected&contrasts)
            fold_usage['shared_coordinates_selected']+=len(selected&shared)
            fold_usage['unpaired_coordinates_selected']+=len(selected-shared-contrasts)
        decisions={}
        for rep in ['raw','folded']:
            for stage in ['inner','full']:
                rows=[];counts=Counter()
                for frame in frames:
                    if frame['representation']!=rep or frame['stage']!=stage:continue
                    p=frame['proposals']
                    for k in [1,2,4]:
                        f=p[f'forward:{k}'];v=p[f'v2:{k}']
                        counts['proposals']+=1;counts['different_support']+=f['support']!=v['support']
                        counts['backward_selected']+=v['selected_branch']=='backward'
                        counts['proposals_accepting_swaps']+=v['work']['accepted_swaps']>0
                        counts['eligible_backward']+=v['backward_status']=='eligible_completed'
                        rows.append(max(0.,f['loss']-v['loss'])/max(f['loss'],1e-30))
                decisions[f'{rep}_{stage}']=dict(counts,relative_training_loss_reduction_max=max(rows),relative_training_loss_reduction_mean=float(np.mean(rows)))
        sums=np.sum([o['loss_by_margin_bin'] for o in objective],axis=0)
        counts=np.sum([o['pairs_by_margin_bin'] for o in objective],axis=0)
        after=np.sum([o['raw_forward_budget4_loss_by_bin'] for o in objective],axis=0)
        records[rule]=dict(native=decisions,screen=dict(screen),fold_usage=dict(fold_usage),objective=dict(
            bins=['already_correct_margin_above_one','correct_margin_zero_to_one','wrong_or_tied'],
            calibrated_folds=len(objective),loss_fraction=(sums/sums.sum()).tolist(),pair_fraction=(counts/counts.sum()).tolist(),
            raw_forward_budget4_loss_reduction_by_bin=(sums-after).tolist(),
            raw_forward_budget4_loss_reduction_share_by_bin=((sums-after)/(sums-after).sum()).tolist(),
            maximum_native_loss_reconstruction_error=max(o['native_loss_reconstruction_error'] for o in objective),folds=objective))
    result=dict(scope='Retrospective development diagnostics, no fitting/tuning and no causal ablation of real-data performance.',
                fresh_holdout_opened=False,source_hashes=source_hashes,reservation_sha256=sha(ROOT/'evidence/bit-holdout/reservation.csv'),results=records)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'diagnostics.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:{n:v for n,v in value.items() if n!='objective'}|{'objective':{n:v for n,v in value['objective'].items() if n!='folds'}} for k,value in records.items()},indent=2))


if __name__=='__main__':main()
