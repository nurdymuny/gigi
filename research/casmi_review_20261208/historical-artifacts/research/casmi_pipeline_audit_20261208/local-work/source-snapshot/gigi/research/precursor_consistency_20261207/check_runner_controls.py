"""Remove orchestration mechanisms in isolated function copies, never input files."""
import inspect
import io
import unittest
import run_census as runner
import test_measured_runner


def suite():
    return unittest.defaultTestLoader.loadTestsFromModule(test_measured_runner)


def main():
    original = runner.measure_queries
    source = inspect.getsource(original)
    digest = runner.sha(runner.HERE / 'run_census.py')
    changes = [
        ('only_motivating_query_gets_alternative', 'include_double=True', 'include_double=(i == 283)'),
        ('remove_measured_column_boundary', 'if set(meta.columns) != set(MEASURED):', 'if False:'),
        ('remove_first_eight_limit', '.head(8)', '.head(9)'),
        ('remove_source_order', "frame.sort_values('row_id')", 'frame'),
        ('widen_probe_window', 'ppm=10.)', 'ppm=30.)'),
    ]
    receipts = []
    try:
        for name, before, after in changes:
            assert source.count(before) == 1, name
            namespace = dict(vars(runner))
            exec(compile(source.replace(before, after), '<isolated-runner-mutant>', 'exec'), namespace)
            runner.measure_queries = namespace['measure_queries']
            output = io.StringIO()
            result = unittest.TextTestRunner(stream=output).run(suite())
            assert result.failures and not result.errors, (name, output.getvalue())
            receipts.append(dict(name=name, killed=True, assertion_failures=len(result.failures),
                                 errors=len(result.errors), output=output.getvalue()))
    finally:
        runner.measure_queries = original
    restored_output = io.StringIO()
    restored = unittest.TextTestRunner(stream=restored_output).run(suite())
    assert restored.wasSuccessful(), restored_output.getvalue()
    assert runner.sha(runner.HERE / 'run_census.py') == digest
    receipt = dict(source_sha256=digest, method='isolated function copies; production source unchanged',
        controls=receipts, restored_tests=restored.testsRun, restored_passed=True,
        original_source_unchanged=True,
        initial_red_observation='Five runner tests were executed before measure_queries existed and failed with AttributeError; see execution history.')
    runner.write(runner.HERE / 'runner-controls.json', receipt)
    print(f'{len(receipts)} runner controls killed; {restored.testsRun} intact runner tests passed')


if __name__ == '__main__':
    main()
