"""Reconstruct immutable archived B0/common38 external scores; perform no fitting."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='2'
import csv
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import numpy as np
from scipy import sparse

HERE=Path(__file__).resolve().parent
GIGI=HERE.parents[1]
CASMI=GIGI.parent/'voracity-casmi26'
AUDIT=HERE.parent/'casmi_pipeline_audit_20261208'
OLD=HERE.parent/'layered_joint_ranking_20261207/local-work/ranking-v4'
ENERGY=HERE.parent/'fragment_f3_20261207/energy-v2'
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/bits-v1/development'
PINS={
    'groups.json':'26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022',
    'layout.npz':'b55435ea0c7737cc337d11bcd0a941d370b4c42f3bf0eec3332f5ba712e6780a',
    'base8.npz':'40b3d0f4dd7e23907d17ce2e2b46983ddbdf21a8ef2eb1038bdeb50d3bf960e1',
}
MODEL_PINS=(
    '691da2bb873047b03cf2cab10c9e66f69b6815f7718f96a7700efac6164d69f9',
    '839d9ba443a4b385bdf7e63e9158a25f397b4db1c426b2b8fedae707d0dc5a53',
    '72bbc19a3225a8303b6bd1f922544d178a4a33ee7c3f8c0616869c8e866a5ca4',
    '8e8ebc5d1019f72e0b3512e9958bdb453c433a770b063fe9e44bcc6a8d33ecc7',
    '0648c9070e1e6363b71ee230576cada9ba7f08488d99f7e67946257357bd01b7',
)
PRIOR_PINS=(
    '8290b01d1d8663eaa00a1613c60b5d13141a339e652ffea04a2a9c8521546532',
    '5fa94b18ff92040a7e3f7d4b47a94344496b0d4e369cd08110933a5d154c3821',
    'eed7a8ddfd1e67fd60bcdd59c58391b28b0e16690d4e418e10e2963f4da39d43',
    '6763a5552bac2d7666c35f25aca4666d631dc839ac735de6629bbd0360768ed0',
    '33459a2a068d35747ca72a1f1a82fa2a1041f1596e250448252d2208457d2604',
)
REFERENCE_PIN='69800df307a1471463e6b9e7fb95311081c21de092d882aa15d1d0f806b389e1'
CENSUS_PIN='331944dddd606be8d243838aaa5147f5a4f62a0c1c3546449804afffb6cb5cc9'
RESULT_PIN='f5b358752464c0f0e98a0661f2a858180f9def4c9d42cb07330862f825df646e'
RESERVATION_PIN='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
COMMON_SCORE_PIN='296e272782282c4e141dc3ca61e7a6ab194c61c8433e14e759a9114ffa524f69'


def require(value,message):
    if not value:raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def checked(path,digest):
    require(sha(path)==digest,'Archived binding changed: '+str(path));return path


def run():
    checked(AUDIT/'ranking_reference.py',REFERENCE_PIN)
    sys.path.insert(0,str(AUDIT))
    import ranking_reference as ref
    groups=read(checked(CACHE/'groups.json',PINS['groups.json']))
    with checked(CASMI/'evidence/bit-holdout/reservation.csv',RESERVATION_PIN).open(encoding='utf-8-sig',newline='') as stream:
        fresh={row['official_key'] for row in csv.DictReader(stream)}
    require(len(groups)==1280 and len({g['key'] for g in groups})==1280,'Opened query universe changed')
    require(not fresh&{g['key'] for g in groups},'Reserved identity refused before feature read')
    with np.load(checked(CACHE/'layout.npz',PINS['layout.npz']),allow_pickle=False) as raw:
        lengths=np.array(raw['lengths']);baseline=np.array(raw['baseline'])
    starts=np.r_[0,np.cumsum(lengths)]
    require(starts[-1]==len(baseline)==165444,'Archived candidate axis changed')
    require(all(len(g['candidates'])==n==len(set(g['candidates'])) for g,n in zip(groups,lengths)),'Archived candidate universe changed')
    data=SimpleNamespace(groups=groups,lengths=lengths,starts=starts,baseline=baseline)
    base=sparse.load_npz(checked(CACHE/'base8.npz',PINS['base8.npz'])).tocsr()
    census=read(checked(ENERGY/'full-census.json',CENSUS_PIN));matrices=[];available=[]
    require(len(census['records'])==len(groups),'Archived feature census count changed')
    for i,(g,record) in enumerate(zip(groups,census['records'])):
        require(record['index']==i and record['key']==g['key'] and record['candidates']==lengths[i],'Archived feature query axes changed')
        path=ENERGY/'cache/full/queries'/f'{i:04d}.npz'
        with np.load(checked(path,record['features_sha256']),allow_pickle=False) as raw:matrix=np.array(raw['milp'])
        require(matrix.shape==(lengths[i],38) and np.isfinite(matrix).all(),'Archived common38 data changed')
        matrices.append(matrix);available.append(record['common_spectra']>0)
    centered=ref.center(data,np.concatenate(matrices),np.array(available,bool))
    scores={name:np.full(len(baseline),np.nan) for name in ('baseline','common38')}
    allrr={name:{} for name in scores};seen=set();records=[]
    for fold in range(5):
        path=checked(OLD/f'fold-{fold}.json',MODEL_PINS[fold]);saved=read(path)
        prior_path=checked(CASMI/f'evidence/ranking-development-v2/fold-{fold}.json',PRIOR_PINS[fold]);prior=read(prior_path)
        stage=prior['outer_stage'];training=stage['training_ids'];external=stage['external_ids']
        require(saved['training']==training and saved['external']==external,'Archived model roles changed')
        require(not seen&set(external),'Archived external folds overlap');seen.update(external)
        offset=ref.offsets(data,base,stage,training,external);r=ref.rows(data,external)
        model=saved['outer_models']['common_rich'];prediction=ref.predict(data,centered,offset,external,model)
        require(ref.digest(prediction[r])==model['candidate_scores_sha256'],'Archived common38 score bytes did not reproduce')
        for name,values,rrname in (('baseline',offset,'baseline'),('common38',prediction,'common_rich')):
            rr=ref.evaluate(data,values,external)[0]
            require(rr==saved['scores'][rrname],'Archived external reciprocal ranks changed')
            scores[name][r]=values[r];allrr[name].update(rr)
        records.append(dict(fold=fold,model_file=str(path),model_file_sha256=MODEL_PINS[fold],
            prior_file=str(prior_path),prior_file_sha256=PRIOR_PINS[fold],external_ids=external,
            common38_score_sha256=model['candidate_scores_sha256']))
    require(seen==set(range(1280)) and all(np.isfinite(v).all() for v in scores.values()),'Incomplete archived external scores')
    require(ref.digest(scores['common38'])==COMMON_SCORE_PIN,'Archived global score digest changed')
    archived=read(checked(OLD/'results.json',RESULT_PIN));mrr={name:float(np.mean(list(rr.values()))) for name,rr in allrr.items()}
    require(mrr['baseline']==archived['mrr']['baseline'] and mrr['common38']==archived['mrr']['common_rich'],'Archived summary metric changed')
    destination=HERE/'archived-reference.npz'
    arrays=dict(**scores,lengths=lengths,starts=starts,query_keys=np.array([g['key'] for g in groups]))
    if destination.exists():
        with np.load(destination,allow_pickle=False) as old:
            require(set(old.files)==set(arrays),'Archived output schema changed')
            for name,array in arrays.items():require(np.array_equal(old[name],array),'Archived output array changed: '+name)
    else:np.savez_compressed(destination,**arrays)
    receipt=dict(schema=1,kind='archived_reference_no_fitting',queries=1280,candidate_entries=165444,mrr=mrr,
        scores_f64_sha256={name:ref.digest(value) for name,value in scores.items()},npz_sha256=sha(destination),
        source_sha256=sha(__file__),reference_source_sha256=REFERENCE_PIN,groups_sha256=PINS['groups.json'],
        layout_sha256=PINS['layout.npz'],base8_sha256=PINS['base8.npz'],common38_census_sha256=CENSUS_PIN,
        reservation_metadata_sha256=RESERVATION_PIN,results_source_sha256=RESULT_PIN,folds=records,
        fresh_holdout_sealed=True,no_fitting=True,live_gigi_engine=False,
        scope='Exact reconstruction of archived opened-development external scores, not corrected conditions')
    path=HERE/'archived-reference.json'
    if path.exists():require(read(path)==receipt,'Archived reference receipt changed')
    else:path.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(mrr=mrr,npz_sha256=receipt['npz_sha256'],receipt_sha256=sha(path),scores_f64_sha256=receipt['scores_f64_sha256']),indent=2))


if __name__=='__main__':run()
