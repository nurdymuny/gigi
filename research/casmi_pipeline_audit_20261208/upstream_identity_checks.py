"""Canonicalize only opened query structures and admitted candidate rows."""
import sys
sys.dont_write_bytecode=True
import hashlib,json,time
import numpy as np
import pandas as pd
from upstream_audit import HERE,W,C,P,A,allowed,read,write

def worker_identity(pair):
    from rdkit import Chem,RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    pid,smiles=pair;mol=Chem.MolFromSmiles(smiles)
    if mol is None:return pid,None
    Chem.RemoveStereochemistry(mol)
    return pid,Chem.MolToInchiKey(rdMolStandardize.TautomerEnumerator().Canonicalize(mol))[:14]

def main():
    began=time.perf_counter();groups,_=allowed();pids=sorted({pid for g in groups for pid in g['pids']})
    import rdkit
    from rdkit import Chem,RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    assert rdkit.__version__=='2026.03.3';RDLogger.DisableLog('rdApp.*');taut=rdMolStandardize.TautomerEnumerator()
    def identity(smiles):
        mol=Chem.MolFromSmiles(smiles)
        if mol is None:return None
        Chem.RemoveStereochemistry(mol);return Chem.MolToInchiKey(taut.Canonicalize(mol))[:14]
    # Metadata-only public pool; canonicalization is restricted to admitted pids.
    pool=pd.read_parquet(A/'casmi26-v2-pool/pool_meta.parquet',columns=['smiles'])
    keyed={};errors=[]
    from concurrent.futures import ProcessPoolExecutor
    tasks=[(pid,pool.iloc[pid].smiles) for pid in pids]
    with ProcessPoolExecutor(max_workers=4) as workers:
        for j,(pid,key) in enumerate(workers.map(worker_identity,tasks,chunksize=64)):
            keyed[pid]=key
            if (j+1)%10000==0:print(f'upstream identities {j+1}/{len(pids)}',flush=True)
    for qi,g in enumerate(groups):
        for ci,(pid,key) in enumerate(zip(g['pids'],g['candidates'])):
            if keyed[pid]!=key:errors.append({'query':qi,'candidate':ci,'pid':pid,'expected':key,'actual':keyed[pid]})
    frame=pd.read_parquet(P/'spectra.parquet',columns=['official_key','normalized_smiles','row_id','ms2_mzs','ms2_normalized_intensities','peak_sha256'])
    structures=frame[['official_key','normalized_smiles']].drop_duplicates();bad_query=[];bad_peak=[]
    for row in structures.itertuples():
        if identity(row.normalized_smiles)!=row.official_key:bad_query.append(row.official_key)
    for row in frame.itertuples():
        mz=np.asarray(row.ms2_mzs,dtype='<f8');it=np.asarray(row.ms2_normalized_intensities,dtype='<f8');order=np.lexsort((it,mz))
        digest=hashlib.sha256(mz[order].tobytes()+it[order].tobytes()).hexdigest()
        if digest!=row.peak_sha256:bad_peak.append(int(row.row_id))
    write('upstream_identity_receipt.json',{'rdkit':rdkit.__version__,'queries':len(groups),'unique_admitted_candidate_pids':len(pids),
       'candidate_identity_checks':sum(len(g['pids']) for g in groups),'candidate_identity_mismatches':errors,
       'unique_opened_query_structures':len(structures),'query_identity_mismatches':bad_query,'opened_peak_digest_checks':len(frame),
       'peak_digest_mismatches':bad_peak,'elapsed_seconds':time.perf_counter()-began,'scope':'opened1280 and public admitted candidates only; no official-train identity table read'})

if __name__=='__main__':main()
