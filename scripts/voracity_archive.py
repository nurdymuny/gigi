"""Archive only explicitly selected public verification artifacts, never census/auth data."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];RUN=ROOT.parent;OUT=ROOT/'research/voracity-runtime'
OUT.mkdir(parents=True,exist_ok=True)
files={'benchmark-evidence/results.json':'timing-initial.json','benchmark-quiet/results.json':'timing-before-lru.json','benchmark-final/results.json':'timing-final.json','live-final/receipts.json':'live-restart.json','tdd-red.log':'tdd-red.txt','restart-red.log':'restart-red.txt','cache-red.log':'cache-red.txt','registry-isolated-1.log':'registry-isolated-1.txt','registry-isolated-2.log':'registry-isolated-2.txt','all-targets.log':'all-targets-parallel.txt','all-targets-serial.log':'all-targets-before-lru.txt','all-targets-final.log':'all-targets-final.txt','deployment-public.json':'deployment.json'}
files['all-targets-final.log']='all-targets-debug-partial.txt'
for src,dst in files.items():
    if not (RUN/src).exists():raise FileNotFoundError(RUN/src)
    shutil.copyfile(RUN/src,OUT/dst)
shutil.copyfile(RUN/'all-targets-link-lock.log',OUT/'all-targets-link-lock.txt')
shutil.copyfile(RUN/'environment-public.json',OUT/'environment.json')
shutil.copyfile(RUN/'transport-final/results.json',OUT/'transport.json')
shutil.copyfile(RUN/'release-voracity-tests.log',OUT/'release-voracity-tests.txt')
shutil.copyfile(RUN/'all-targets-release.log',OUT/'all-targets-release.txt')
shutil.copyfile(RUN/'verification-public.json',OUT/'verification.json')
for src,dst in [('mutation-evidence-v3','mutations-before-lru'),('mutation-forward-control','forward-safeguard'),('mutations-final','mutations'),('mutation-output-shape','output-shape-control')]:
    if (RUN/src/'summary.json').exists():shutil.copytree(RUN/src,OUT/dst,dirs_exist_ok=True)
manifest={str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='manifest.json'}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Archived',len(manifest),'public artifacts')
