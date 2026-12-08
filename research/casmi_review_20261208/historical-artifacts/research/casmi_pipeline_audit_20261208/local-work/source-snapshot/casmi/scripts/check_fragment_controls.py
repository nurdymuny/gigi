"""Executed source-removal controls; import failures never count as kills."""
import difflib,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'evidence/fragment-explanation/controls'
MUTANTS=[
 ('remove_relationships','fragment_score.py','bool(selected.intersection(n.parents))','False','test_planted_edge_and_relative_penalty'),
 ('remove_penalty','fragment_score.py','self.kappa*self.graph.weights[n.peak]','0.0','test_planted_edge_and_relative_penalty'),
 ('absolute_penalty','fragment_score.py','self.kappa*self.graph.weights[n.peak]','self.kappa','test_relative_scale_with_many_small_peaks'),
 ('remove_pair_stage','fragment_search.py',"elif kind=='pair':","elif kind=='pair':\n            return current",'test_pair_stage'),
 ('remove_backward','fragment_search.py',"if kind=='backward':","if kind=='backward':\n            return current",'test_backward_stage'),
 ('remove_single_stage','fragment_search.py',"elif kind=='single':","elif kind=='single':\n            return current",'test_single_stage'),
 ('remove_retention','fragment_search.py','return new if better(new,budget.score(new),old,budget.score(old)) else old','return new','test_retention'),
 ('remove_exclusivity','fragment_score.py','if len(peaks)!=len(set(peaks)):','if False:','test_exclusivity'),
 ('remove_graph_binding','fragment_score.py','if expected_hash is not None and graph.digest != expected_hash:','if False:','test_shared_graph'),
 ('remove_work_limit','fragment_search.py','if len(self.cache)>=self.limit: raise Exhausted()','if False: raise Exhausted()','test_budget'),
 ('sum_tolerance','fragment_graph.py','tolerance=np.maximum(.01,15e-6*mz)','tolerance=.01+15e-6*mz','test_tolerance'),
 ('remove_atom_subset','fragment_graph.py','if not set(child.atoms)<set(parent.atoms):return False','if False:return False','test_loss_admission'),
 ('remove_composition','fragment_graph.py',"if any(cc.get(el,0)<0 or pc.get(el,0)-cc.get(el,0)<0 for el in pc.keys()|cc.keys()):return False",'if False:return False','test_loss_admission'),
 ('remove_fresh_guard','fragment_graph.py',"if set(requested)&set(fresh):raise Refusal('sealed holdout identity requested before measurement loading')",'if False:raise Refusal("disabled")','test_sealed_boundary'),
 ('candidate_specific_mask','fragment_graph.py',"all(row[i]=='ok' for row in statuses)","statuses[0][i]=='ok'",'test_common_spectrum_mask'),
 ('wrong_mean_coverage','fragment_graph.py','np.float32(np.mean(values))','np.float32(np.max(values))','test_legacy_coverage_aggregation'),
 ('remove_rounding','fragment_graph.py','float(np.floor(mass*1000+.5)/1000) if len(bonds) else mass','mass','test_mass_provenance_and_rounding'),
 ('remove_graph_edges','fragment_graph.py',"parents=tuple(sorted(set(parents)));edge_count+=len(parents)","parents=();edge_count+=len(parents)",'test_graph_observation_and_edges'),
 ('remove_oracle_indicator','fragment_oracle.py','row([(i,1),(n+i,-1)]+[(index[a],-1) for a in v.parents],0)','row([(i,1),(n+i,-1)]+[(index[a],-1) for a in v.parents],1)','test_oracle_indicator'),
 ('unary_surrogate','fragment_search.py','v=self.problem.score(a); self.cache[a]=v; return v','v=sum(self.problem.unary(self.problem.nodes[i]) for i in a); self.cache[a]=v; return v','test_full_objective_parent_recomputation'),
 ('remove_cut_check','fragment_graph.py','if not set(parent.cuts)<set(child.cuts) or len(added)!=1:return False','if False:return False','test_loss_admission'),
 ('remove_internal_cut','fragment_graph.py','if a not in parent.atoms or b not in parent.atoms:return False','if False:return False','test_loss_admission'),
 ('remove_adduct_guard','fragment_graph.py',"if adduct not in ('[M+H]+','[M-H]-'):raise Refusal('unsupported_relation_adduct')",'if False:raise Refusal("disabled")','test_graph_observation_and_edges'),
 ('remove_node_limit','fragment_graph.py',"if len(records)>=max_nodes:raise Refusal('explanation_node_limit')",'if False:raise Refusal("disabled")','test_graph_observation_and_edges'),
 ('remove_edge_limit','fragment_graph.py',"if edge_count>max_edges:raise Refusal('relation_edge_limit')",'if False:raise Refusal("disabled")','test_graph_observation_and_edges'),
 ('collapse_mass_provenance','fragment_graph.py','output.append(Fragment(tuple(atoms),tuple(cuts),tuple(sorted(composition.items())),mass,rounded))',
  'if not any(f.rounded==rounded for f in output):output.append(Fragment(tuple(atoms),tuple(cuts),tuple(sorted(composition.items())),mass,rounded))','test_mass_provenance_and_rounding'),
 ('remove_spectrum_cap','fragment_graph.py',".groupby('ionization_mode',sort=True).head(8)",'.head(1000000)','test_frozen_spectrum_selection'),
]


def main():
    OUT.mkdir(parents=True,exist_ok=True);records=[]
    sources={f:(ROOT/'casmi'/f).read_text() for f in {m[1] for m in MUTANTS}}
    with tempfile.TemporaryDirectory(prefix='fragment-controls-') as tempdir:
        temp=Path(tempdir)
        for name in ['casmi','scripts','tests']:
            shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        dest=temp/'outputs/public-baseline/assets-docs';dest.mkdir(parents=True)
        shutil.copy2(ROOT/'outputs/public-baseline/assets-docs/MANIFEST.json',dest/'MANIFEST.json')
        def run(name,gate=None):
            command=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_fragments.py','-v']
            if gate:command+=['-k',gate]
            r=subprocess.run(command,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:
                assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log and 'ERROR:' not in log,(name,log)
            else:assert r.returncode==0,log
            records.append(dict(name=name,gate=gate,exit_code=r.returncode,intended_assertion_failed=bool(gate)))
            print(name, 'killed' if gate else 'passed',flush=True)
        run('intact')
        for name,file,old,new,gate in MUTANTS:
            source=sources[file];expected=2 if name=='sum_tolerance' else 1
            assert source.count(old)==expected,(name,source.count(old))
            altered=source.replace(old,new)
            (temp/'casmi'/file).write_text(altered)
            (OUT/(name+'.diff')).write_text(''.join(difflib.unified_diff(source.splitlines(True),altered.splitlines(True),fromfile=file,tofile=file)))
            run(name,gate);(temp/'casmi'/file).write_text(source)
        run('restored')
    hashes={f'casmi/{f}':hashlib.sha256((ROOT/'casmi'/f).read_bytes()).hexdigest() for f in sources}
    hashes['tests/test_fragments.py']=hashlib.sha256((ROOT/'tests/test_fragments.py').read_bytes()).hexdigest()
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources_sha256=hashes),indent=2)+'\n')


if __name__=='__main__':main()
