"""Read official local Parquet files; no downloads, learning or leaderboard score."""
import argparse,hashlib,json
from pathlib import Path
import pyarrow.parquet as pq
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
files=sorted(a.directory.glob('*.parquet'))
if not files:raise SystemExit('No Parquet files found. Download official data after joining the competition.')
report=[]
for path in files:
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(8*1024*1024),b''):h.update(chunk)
    f=pq.ParquetFile(path)
    report.append(dict(file=path.name,bytes=path.stat().st_size,sha256=h.hexdigest(),rows=f.metadata.num_rows,row_groups=f.metadata.num_row_groups,schema=str(f.schema_arrow)))
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text(json.dumps(dict(status='metadata_audit_only',files=report),indent=2)+'\n')
print('Audited',len(report),'files; no predictive score computed.')
