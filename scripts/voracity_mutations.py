"""Actual source-removal gates in an isolated minimal crate, never production."""
import argparse,hashlib,json,os,shutil,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--only');a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
mutations=[
 ('remove_backward','src/voracity/solver.rs','if matches!(method,"v2"|"hybrid"|"backward") {','if method=="backward" {','voracity_runtime','recovery_compact_batch_and_restart'),
 ('remove_qr_rotations','src/voracity/solver.rs','let (c,s)=if h==0. {(1.,0.)} else {(a/h,b/h)};','let (c,s)=(1.,0.);','lib','voracity::solver::tests::qr_deletions_preserve_the_actual_dictionary'),
 ('remove_dual_normalization','src/voracity/solver.rs','a[i]*a[i]/inverse.row(i).norm_squared()','a[i]*a[i]','voracity_reference','unchanged_archived_cohort_and_noisy_controls_match_python'),
 ('remove_swaps','src/voracity/solver.rs','if matches!(method,"v2"|"forward_swap") {','if method=="forward_swap" {','voracity_reference','unchanged_archived_cohort_and_noisy_controls_match_python'),
 ('remove_perpendicular','src/voracity/solver.rs','residual.norm_squared()+self.o.perpendicular','residual.norm_squared()','voracity_runtime','recovery_compact_batch_and_restart'),
 ('remove_frame_binding','src/voracity.rs','if b.frame!=fid {','if false {','voracity_runtime','failed_batch_has_no_partial_commit_and_frame_binding'),
 ('remove_checksum','src/voracity.rs','if digest(&bytes)!=id {','if false {','voracity_runtime','disk_corruption_and_failed_write_are_not_acknowledged'),
 ('remove_condition_guard','src/voracity/solver.rs','else if self.f.condition.unwrap_or(f64::INFINITY)>CONDITION_LIMIT {','else if false {','voracity_runtime','rank_condition_and_wide_refusals_preserve_fallback'),
 ('remove_owner_scope','src/voracity.rs','digest(owner.as_bytes())','digest(b"owner")','voracity_runtime','failed_batch_has_no_partial_commit_and_frame_binding'),
 ('remove_persistence','src/voracity.rs','Ok(id)\n}', 'let _ = fs::remove_file(&path); Ok(id)\n}', 'voracity_runtime','recovery_compact_batch_and_restart'),
 ('remove_float_roundtrip','Cargo.toml','"preserve_order","float_roundtrip"','"preserve_order"','voracity_reference','unchanged_archived_cohort_and_noisy_controls_match_python'),
 ('remove_forward_comparison','src/voracity/solver.rs','method=="backward" || self.better(&back,&best)','true','voracity_reference','noisy_forward_candidate_is_retained_when_backward_is_worse'),
 ('remove_cache_recency','src/voracity.rs','self.recency.retain(|p|p.as_path()!=path);\n        self.recency.push_back(path.to_path_buf());','', 'lib','voracity::tests::cache_keeps_hot_geometry_when_new_batches_arrive'),
 ('remove_returned_coefficients','src/voracity/solver.rs','"coefficients":best.coefficients.as_slice()','"coefficients":Vec::<f64>::new()','voracity_reference','unchanged_archived_cohort_and_noisy_controls_match_python'),
]
records=[]
with tempfile.TemporaryDirectory(prefix='voracity-removals-') as td:
    root=Path(td);(root/'src/voracity').mkdir(parents=True);(root/'tests/fixtures/voracity').mkdir(parents=True)
    names=['src/voracity.rs','src/voracity/solver.rs'];originals={n:(ROOT/n).read_bytes() for n in names}
    for name in names+['tests/voracity_runtime.rs','tests/voracity_reference.rs','tests/fixtures/voracity/reference.json']:shutil.copy2(ROOT/name,root/name)
    (root/'src/lib.rs').write_text('pub mod voracity;\n')
    (root/'Cargo.toml').write_text('[package]\nname="gigi"\nversion="0.4.1"\nedition="2021"\n[dependencies]\nnalgebra="0.33"\nserde={version="1",features=["derive"]}\nserde_json={version="1",features=["preserve_order","float_roundtrip"]}\nsha2="0.10"\ntempfile="3"\n')
    originals_to_restore=dict(originals);originals_to_restore['Cargo.toml']=(root/'Cargo.toml').read_bytes()
    env=dict(os.environ,CARGO_PROFILE_DEV_DEBUG='0',CARGO_BUILD_JOBS='2');env.setdefault('CARGO_TARGET_DIR',str(ROOT.parent/'mutation-target'))
    def run(name,test=None,gate=None):
        cmd=['cargo','test','--offline']
        if test=='lib':cmd+=['--lib',gate,'--','--exact']
        elif test:cmd+=['--test',test,gate,'--','--exact']
        proc=subprocess.run(cmd,cwd=root,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (a.output/(name+'.txt')).write_text(proc.stdout,encoding='utf-8')
        record={'name':name,'exit':proc.returncode,'assertion_failure':'assertion' in proc.stdout,'compiled':'could not compile' not in proc.stdout}
        records.append(record);print(record,flush=True);assert record['compiled']
        if test:assert proc.returncode!=0 and record['assertion_failure'],name
        else:assert proc.returncode==0,name
    run('baseline')
    for name,file,old,new,test,gate in mutations:
        if a.only and name!=a.only:continue
        for n,data in originals_to_restore.items():(root/n).write_bytes(data)
        source=(root/file).read_text();assert source.count(old)==1,(name,source.count(old))
        source=source.replace(old,new)
        if name=='remove_forward_comparison':
            old_guard='if method!="backward" && self.better(&forward,&best)'
            assert source.count(old_guard)==1;source=source.replace(old_guard,'if false')
        (root/file).write_text(source,encoding='utf-8');run(name,test,gate)
    for n,data in originals_to_restore.items():(root/n).write_bytes(data)
    run('restored');assert all((ROOT/n).read_bytes()==data for n,data in originals.items())
    (a.output/'summary.json').write_text(json.dumps({'records':records,'sources':{n:hashlib.sha256(data).hexdigest() for n,data in originals.items()},'originals_untouched':True},indent=2)+'\n')
