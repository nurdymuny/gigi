"""An isolated local GIGI instance for auditable native ranking fits."""
import hashlib
import json
import os
import socket
import subprocess
import time
import urllib.request
from pathlib import Path


class NativeEngine:
    def __init__(self, binary, directory):
        self.binary = Path(binary)
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.receipts = []
        self.process = None

    def __enter__(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0)); self.port = sock.getsockname()[1]
        env = dict(os.environ, PORT=str(self.port), GIGI_DATA_DIR=str(self.directory / 'engine-data'),
                   GIGI_API_KEY='local-casmi-experiment-only', GIGI_JWT_SECRET='local-casmi-test-only')
        env.pop('GIGI_APP_BUNDLES', None); env.pop('TIGRIS_BUCKET_NAME', None)
        with (self.directory / 'engine.log').open('w') as log:
            self.process = subprocess.Popen([str(self.binary)], env=env, stdout=log, stderr=log,
                                            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        try:
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                if self.process.poll() is not None:
                    raise RuntimeError('isolated engine exited; inspect engine.log')
                try:
                    self.call('/v1/voracity'); return self
                except OSError:
                    time.sleep(.1)
            raise TimeoutError('engine did not become ready')
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def call(self, path, body=None):
        request = urllib.request.Request(f'http://127.0.0.1:{self.port}' + path,
                    data=None if body is None else json.dumps(body, allow_nan=False).encode(),
                    headers={'Content-Type': 'application/json', 'X-API-Key': 'local-casmi-experiment-only'})
        start = time.perf_counter()
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)
        self.receipts.append(dict(path=path, request=body, result=result, seconds=time.perf_counter() - start))
        return result

    def prepare(self, dictionary, target):
        frame = self.call('/v1/voracity/prepare', {'dictionary': dictionary.tolist()})['frame']
        batch = self.call('/v1/voracity/project', {'frame': frame, 'observations': [target.tolist()]})['batch']
        return dict(frame=frame, batch=batch)

    def query(self, prepared, budget=4, method='v2'):
        return self.call('/v1/voracity/query', dict(prepared, budget=budget, method=method))['results'][0]

    def __exit__(self, *args):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate(); self.process.wait(timeout=20)
        with self.binary.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        (self.directory / 'receipts.json').write_text(json.dumps(dict(binary_sha256=digest, receipts=self.receipts), indent=2))
