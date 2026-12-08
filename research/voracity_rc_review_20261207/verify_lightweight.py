"""Small independent RC review; no cohort timing, CASMI measurements or holdout."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BUNDLE = HERE / "voracity_composition"
V2_ROOT = Path("C:/Users/nurdm/AppData/Local/DavisGeometric/biochar-next-measurement/source")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    output = HERE / "independent-lightweight"
    output.mkdir(exist_ok=False)
    (output / "results").mkdir()
    verified = {}
    for line in (BUNDLE / "MANIFEST.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        path = (BUNDLE / name).resolve()
        assert path.is_relative_to(BUNDLE.resolve())
        assert sha(path) == digest, name
        verified[name] = digest
    sys.path.insert(0, str(BUNDLE))
    import numpy as np
    import scipy
    import checks
    import rc
    from algorithm import Problem
    from benchmark import dispatch, score
    from fixtures import two_case

    os.chdir(output)
    capture = io.StringIO()
    with contextlib.redirect_stdout(capture):
        checks.check()
    (output / "checks.log").write_text(capture.getvalue(), encoding="utf-8")
    check_receipt = json.loads((output / "results/checks.json").read_text())

    # The exact reported six-coordinate counterexample; no generated full cohort.
    case = two_case()
    case.problem = Problem(case.problem.dictionary, np.eye(6)[1] + np.eye(6)[4], 4)
    case.clean = case.problem.observation.copy()
    methods = ("greedy", "voracity", "rc", "rc_no_composition", "subspace_pursuit", "pair_seeded", "oracle")
    outcomes = {name: score(case, dispatch(case.problem, name)) for name in methods}

    # Import the actual current V2 reference, leaving all its files unchanged.
    sys.path.insert(0, str(V2_ROOT))
    from experiments.voracity_dual import algorithm as v2
    current = {}
    for name in ("forward", "forward_swap", "backward", "v2"):
        answer = v2.solve(case.problem, name)
        current[name] = dict(support=list(answer.fit.support), loss=answer.fit.loss,
                             backward_status=answer.backward_status,
                             selected_branch=answer.selected_branch, work=answer.work)
    assert outcomes["voracity"]["loss"] > .35
    assert outcomes["rc"]["loss"] < 1e-20
    assert outcomes["rc_no_composition"]["loss"] > .35
    assert current["v2"]["loss"] < 1e-20

    # A source removal, not just a runtime option. Run the supplied positive
    # control against a module with all post-empty multiatom moves removed.
    source = (BUNDLE / "rc.py").read_text()
    old = "if not compose_groups and size and len(group)>1: continue"
    new = "if size and len(group)>1: continue"
    assert source.count(old) == 1
    mutant_source = source.replace(old, new)
    mutant = types.ModuleType("rc_without_post_empty_group_composition")
    exec(compile(mutant_source, "<rc-composition-removed>", "exec"), mutant.__dict__)
    checks.compose = mutant.compose
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            checks.check()
    except AssertionError:
        failure = traceback.format_exc()
        assert 'line 27, in check' in failure, failure
    else:
        raise AssertionError("Composition source removal survived the positive control")
    finally:
        checks.compose = rc.compose
    (output / "composition-removal-failure.txt").write_text(failure, encoding="utf-8")
    assert checks.compose(case.problem).fit.loss < 1e-20

    # Recount supplied records without rerunning their experimental cohorts.
    rows = json.loads((BUNDLE / "results/rows.json").read_text())
    recount = {}
    for cohort in sorted({row["cohort"] for row in rows}):
        recount[cohort] = {}
        for method in sorted({row["method"] for row in rows}):
            selected = [row for row in rows if row["cohort"] == cohort and row["method"] == method]
            recount[cohort][method] = dict(records=len(selected), exact=sum(row["exact"] for row in selected))
    # Supplied results remain byte-identical after checks wrote elsewhere.
    for name, digest in verified.items():
        assert sha(BUNDLE / name) == digest, name
    receipt = dict(
        scope="supplied lightweight checks and single six-coordinate fixture only; cohort results recounted, not rerun",
        python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
        threads=1, full_benchmark_run=False, no_casmi_measurements=True,
        verified_bundle_files=verified,
        current_v2_source_sha256=sha(V2_ROOT / "experiments/voracity_dual/algorithm.py"),
        provided_checks_pass=True,
        projection_identity_max_abs_error=check_receipt["projection_max_abs_error"],
        composition_source_removal=dict(killed=True, designated_assertion="checks.py:27", restored_tiny_control_pass=True),
        counterexample=outcomes, current_v2_on_same_input=current,
        supplied_cohort_recount=recount,
        supplied_files_unchanged=True,
    )
    (output / "review.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("provided_checks_pass", "projection_identity_max_abs_error",
          "composition_source_removal", "current_v2_on_same_input", "supplied_cohort_recount")}, indent=2))


if __name__ == "__main__":
    main()
