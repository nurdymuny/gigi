"""Live transaction regression: exact records, failed writes, two abrupt restarts.

Standard-library-only; owns a fresh isolated engine, never a user's server.
On Windows terminate() is TerminateProcess, not graceful shutdown. POSIX uses kill().
No snapshot endpoint is called. HTTP receipts omit authentication secrets.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binary = args.binary.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    secret = secrets.token_hex(24)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    url = f'http://127.0.0.1:{port}'
    process = None
    log = None
    result = {'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
              'passed': False, 'checks': [], 'scope': 'owned-process abrupt termination, no snapshot'}
    receipts = (out / 'http_receipts.jsonl').open('w', encoding='utf-8')

    def call(path, body=None, expected=200):
        request = Request(url + path, data=None if body is None else json.dumps(body).encode(),
                          headers={'Content-Type': 'application/json', 'X-API-Key': secret})
        try:
            with urlopen(request, timeout=60) as response:
                status, data = response.status, json.load(response)
        except HTTPError as error:
            status, data = error.code, json.load(error)
        receipts.write(json.dumps({'path': path, 'request': body, 'status': status, 'response': data}) + '\n')
        receipts.flush()
        assert status == expected, (path, status, data)
        return data

    def start():
        nonlocal process, log
        env = {k: v for k, v in os.environ.items() if not k.startswith(('GIGI_', 'TIGRIS_', 'AWS_'))}
        env.update(PORT=str(port), GIGI_API_KEY=secret, GIGI_DATA_DIR=str(out / 'database'))
        log = (out / 'engine.log').open('a', encoding='utf-8')
        process = subprocess.Popen([str(binary)], cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            assert process.poll() is None, 'engine exited; see engine.log'
            try:
                with urlopen(url + '/v1/health', timeout=1) as response:
                    if response.status == 200:
                        return
            except (URLError, TimeoutError):
                pass
            time.sleep(.2)
        raise TimeoutError('engine readiness')

    def stop():
        if process is not None and process.poll() is None:
            process.kill()
            process.wait(timeout=15)
        if log is not None:
            log.close()

    def tx(ops, expected=200):
        data = call('/v1/bundles/restart_tx/transaction', {'ops': ops}, expected)
        if expected == 200:
            assert data['status'] == 'committed' and data['ops'] == len(ops), data
        else:
            assert 'record not found' in data['error'], data

    def rows():
        data = call('/v1/bundles/restart_tx/query', {'limit': 100})
        assert isinstance(data.get('data'), list) and len(data['data']) < 100, data
        return sorted(data['data'], key=lambda row: row['id'])

    def check(name, expected):
        actual = rows()
        result['checks'].append({'name': name, 'expected': [dict(row) for row in expected], 'actual': actual, 'passed': actual == expected})
        assert actual == expected, f'{name}: {actual!r} != {expected!r}'

    try:
        start()
        call('/v1/bundles', {'name': 'restart_tx', 'schema': {
            'fields': {'id': 'text', 'n': 'integer'}, 'keys': ['id']}}, expected=201)
        call('/v1/bundles/restart_tx/insert', {'records': [{'id': 'a', 'n': 10}, {'id': 'b', 'n': 20}]})
        tx([{'op': 'increment', 'key': {'id': 'a'}, 'field': 'n', 'amount': 7},
            {'op': 'update', 'key': {'id': 'b'}, 'fields': {'n': 21}},
            {'op': 'insert', 'record': {'id': 'c', 'n': 30}},
            {'op': 'delete', 'key': {'id': 'b'}}])
        expected = [{'id': 'a', 'n': 17}, {'id': 'c', 'n': 30}]
        check('commit immediately visible', expected)
        tx([{'op': 'increment', 'key': {'id': 'a'}, 'field': 'n', 'amount': 99},
            {'op': 'delete', 'key': {'id': 'c'}},
            {'op': 'insert', 'record': {'id': 'failed', 'n': 999}},
            {'op': 'increment', 'key': {'id': 'missing'}, 'field': 'n', 'amount': 1}], expected=409)
        # Exact WAL-byte invariance is tested in the Engine fixture. The live
        # server legitimately appends unrelated background observability records.
        check('failure preserves all previous state', expected)
        # Active ablation: moving the first write outside the transaction MUST
        # leave it behind, so the rollback control can distinguish missing atomicity.
        call('/v1/bundles/restart_tx/insert', {'records': [{'id': 'non_atomic', 'n': 1}]})
        tx([{'op': 'delete', 'key': {'id': 'missing'}}], expected=409)
        expected += [{'id': 'non_atomic', 'n': 1}]
        check('atomicity removal leaves the planted partial write', expected)
        stop()
        start()
        check('commits survive and failures remain absent after abrupt restart', expected)
        tx([{'op': 'insert', 'record': {'id': 'post_restart', 'n': 40}}])
        expected += [{'id': 'post_restart', 'n': 40}]
        stop()
        start()
        check('subsequent commit survives second abrupt restart', expected)
        result['passed'] = True
    except Exception as error:
        result['error'] = f'{type(error).__name__}: {error}'
        raise
    finally:
        stop()
        receipts.close()
        (out / 'results.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
