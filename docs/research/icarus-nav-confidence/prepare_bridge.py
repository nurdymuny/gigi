"""Extract pinned source modules (byte-identical Git blobs) into a scratch crate."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('gigi',type=Path)
    p.add_argument('icarus',type=Path)
    p.add_argument('dest',type=Path)
    a = p.parse_args()
    here = Path(__file__).resolve().parent
    shutil.copytree(here/'bridge',a.dest,dirs_exist_ok=True)
    pins = [(a.gigi,'ff87d8e484c922050f43a896e669f83d010c9db4','src/geometry/wasserstein.rs','wasserstein.rs'),
            (a.icarus,'e4d81ee61dded78613cb583cac9e50948f2453d0','icarus-adapter/src/envelope.rs','envelope.rs')]
    receipt = []
    for repo,commit,source,name in pins:
        data=subprocess.check_output(['git','-C',str(repo),'show',commit+':'+source])
        (a.dest/'src'/name).write_bytes(data)
        receipt.append(dict(commit=commit,path=source,sha256=hashlib.sha256(data).hexdigest()))
    (a.dest/'sources.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
