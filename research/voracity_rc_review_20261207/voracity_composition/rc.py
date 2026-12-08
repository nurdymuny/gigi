from algorithm import Solver, discover, structural_completions, choose_completed, TOL

def compose(problem,width=2,threshold=.90,compose_groups=True):
    if type(width) is not int or width<1: raise ValueError('positive integer width required')
    solver=Solver(problem); baseline=solver.greedy()
    structural,audit,v1_trace=structural_completions(solver,threshold)
    v1=choose_completed(solver,baseline,structural); best=v1
    edges,components=discover(problem.dictionary,threshold); k=problem.budget
    groups=sorted({(j,) for j in range(problem.dictionary.shape[1])}|{g for g in edges+components if 1<len(g)<=k})
    layers=[{} for _ in range(k+1)]; layers[0][()]=solver.fit(())
    parents={}; trace=[]; proposals=0
    tol=TOL*max(1.,float(problem.observation@problem.observation))
    for size,layer in enumerate(layers):
        frontier=sorted(layer.values(),key=lambda f:(f.loss,f.support))[:width]
        for state in frontier:
            if size==k: continue
            for group in groups:
                if not compose_groups and size and len(group)>1: continue
                union=tuple(sorted(set(state.support)|set(group)))
                if not size<len(union)<=k: continue
                trial=solver.fit(union); proposals+=1
                if union not in layers[len(union)]:
                    layers[len(union)][union]=trial
                    parents[union]=(state.support,group, +float(state.loss-trial.loss))
                if trial.loss<best.loss-tol: best=trial
        trace.append(dict(cardinality=size,candidates=len(layer),retained=[f.support for f in frontier]))
    path=[]
    if best is not v1:
        node=best.support
        while node:
            prev,group,gain=parents[node]; path.append(dict(parent=prev,group=group,support=node,gain=gain));node=prev
    return solver.result(best,structure=audit,trace=dict(v1=v1_trace,layers=trace,selected_path=path[::-1],proposals=proposals,v1_loss=v1.loss),baseline_loss=baseline.loss,used_greedy_safeguard=best is baseline)
