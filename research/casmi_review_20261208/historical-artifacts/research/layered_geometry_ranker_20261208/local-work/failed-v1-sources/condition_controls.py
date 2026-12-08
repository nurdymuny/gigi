"""Source-removal condition gates; all fixtures are invented, not heldout data."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
HERE=Path(__file__).resolve().parent

def run(directory,test=None):
    result=subprocess.run([sys.executable,'-B','-m','unittest','-v',test or 'test_condition_views'],cwd=directory,capture_output=True,text=True)
    return dict(exit_code=result.returncode,output=result.stdout+result.stderr)

def main():
    source=(HERE/'condition_views.py').read_text(encoding='utf-8');baseline=run(HERE);assert baseline['exit_code']==0,baseline
    mutations={
      'ignore_polarity':("if mode is not None and mode!=entry[3]:reasons.append('polarity_adduct_conflict')","if False:reasons.append('polarity_adduct_conflict')",'test_polarity_contradiction_refused'),
      'ignore_charge':("if not np.isfinite(v) or abs(v)!=charge or (v<0 and entry[3]>0):reasons.append('charge_adduct_conflict')","if False:reasons.append('charge_adduct_conflict')",'test_explicit_charge_contradiction_refused'),
      'cross_adduct_merge':("('adduct','mode','charge','instrument','source','energy')","('mode','charge','instrument','source','energy')",'test_cross_adduct_never_merges'),
      'cross_energy_merge':("('adduct','mode','charge','instrument','source','energy')","('adduct','mode','charge','instrument','source')",'test_cross_energy_never_merges'),
      'cross_instrument_merge':("('adduct','mode','charge','instrument','source','energy')","('adduct','mode','charge','source','energy')",'test_cross_instrument_never_merges'),
      'cross_source_merge':("('adduct','mode','charge','instrument','source','energy')","('adduct','mode','charge','instrument','energy')",'test_cross_source_never_merges'),
      'unknown_equals_unknown':("if condition['instrument'] is None or condition['source'] is None or condition['energy_state']!='known':return None","if condition['energy_state']!='known':return None",'test_unknown_conditions_not_equal'),
      'energy_mean_imputation':("energy=float(values[0]) if state=='known' else None","energy=float(np.mean(values)) if len(values) else None; state='known' if len(values) else state",'test_mixed_energy_is_not_mean'),
      'ignore_precursor':("if max(values)-min(values)<=min(values)*CONFIG['precursor_merge_ppm']*1e-6:","if True:",'test_precursor_mismatch_splits_merge'),
      'drop_cache_binding':("if actual!=expected:raise ValueError('condition cache binding mismatch')","if False:raise ValueError('condition cache binding mismatch')",'test_binding_detects_prediction_bytes'),
      'drop_encoder_condition_fields':('**model_metadata(condition)','ce=99.,ce_known=1.,mode=-1.','test_encoder_item_preserves_condition_fields'),
    }
    results={}
    for name,(old,new,test) in mutations.items():
        assert source.count(old)==1,(name,source.count(old))
        path=HERE/'local-work/condition-mutants'/name;path.mkdir(parents=True,exist_ok=True)
        (path/'condition_views.py').write_text(source.replace(old,new,1),encoding='utf-8')
        (path/'test_condition_views.py').write_bytes((HERE/'test_condition_views.py').read_bytes())
        result=run(path,'test_condition_views.ConditionTests.'+test)
        result['killed']=result['exit_code']!=0 and 'FAIL:' in result['output'] and 'AssertionError' in result['output']
        assert result['killed'],(name,result);results[name]=result
    restored=run(HERE);assert restored['exit_code']==0
    receipt=dict(tests=18,baseline=baseline,restored=restored,mutants=results,
        sources={n:hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in ('condition_views.py','test_condition_views.py','condition_controls.py')})
    (HERE/'condition-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('18 condition tests pass; 11 source-removal mutants killed; restored green')

if __name__=='__main__':main()
