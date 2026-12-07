"""Validate private deployment censuses and emit only aggregate public evidence."""
import argparse,datetime,json,re
from pathlib import Path
p=argparse.ArgumentParser()
for name in ['before','after','smoke','engine-snapshot','volume-snapshots','output']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--snapshot-id',required=True);p.add_argument('--image',required=True);p.add_argument('--code-commit',required=True)
a=p.parse_args()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
before,after,smoke,checkpoint=map(read,[a.before,a.after,a.smoke,a.engine_snapshot])
old={b['name']:b for b in before['bundles']};new={b['name']:b for b in after['bundles']}
missing=set(old)-set(new)
decreased=[n for n in old.keys()&new.keys() if new[n]['records']<old[n]['records']]
changed_fields=[n for n in old.keys()&new.keys() if old[n]['fields']!=new[n]['fields']]
assert not missing, f'{len(missing)} previously present bundles missing'
assert not decreased,f'{len(decreased)} bundle record counts decreased'
assert not changed_fields,f'{len(changed_fields)} field counts changed'
old_routes={e['route'] for e in before['ml']['endpoints']};new_routes={e['route'] for e in after['ml']['endpoints']}
assert old_routes<=new_routes,'an existing catalog route disappeared'
assert after['health']['status']=='ok'
assert smoke['catalog']['implementation']=='native-qr-delete-v1'
r=smoke['result']['results'][0];assert r['support']==[0,1] and abs(r['loss']-.0625)<1e-10
assert checkpoint['status']=='ok' and checkpoint['total_records_snapshotted']>=before['health']['total_records']
backup=next(x for x in read(a.volume_snapshots) if x['id']==a.snapshot_id)
assert backup['status']=='created' and backup['digest']
assert re.fullmatch(r'[0-9a-f]{40}',a.code_commit)
assert re.fullmatch(r'registry\.fly\.io/gigi-stream@sha256:[0-9a-f]{64}',a.image)
public=dict(verified_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),app='gigi-stream',code_commit=a.code_commit,image=a.image,
 before={k:before['health'][k] for k in ['bundles','total_records']},after={k:after['health'][k] for k in ['bundles','total_records']},
 missing_bundles=0,decreased_bundle_counts=0,changed_field_counts=0,existing_catalog_routes_retained=True,
 engine_checkpoint_records=checkpoint['total_records_snapshotted'],volume_snapshot_id=backup['id'],volume_snapshot_status=backup['status'],
 planted_support=r['support'],planted_loss=r['loss'],production_healthy=True,
 scope='Counts and field counts checked for every bundle; not a bytewise audit of all production records. Forced restart persistence was tested on an isolated local release engine.')
a.output.write_text(json.dumps(public,indent=2)+'\n');print(json.dumps(public,indent=2))
