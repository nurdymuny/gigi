"""Project only the opened cohort's frozen FPNet outputs; never run the encoder."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import sha
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26'
OUT=CACHE/'molecular-geometry-v1'
WIDTH=64;SEED=2026120701


def projection(nbits,width=WIDTH,seed=SEED):
    rng=np.random.default_rng(seed)
    rows=np.repeat(np.arange(nbits),3)
    columns=rng.integers(0,width,size=len(rows));values=rng.choice([-1.,1.],len(rows))/np.sqrt(3)
    return sparse.coo_matrix((values,(rows,columns)),shape=(nbits,width)).tocsr()


def main():
    if (OUT/'manifest.json').exists():raise ValueError('completed geometry inputs exist; do not overwrite')
    old=CACHE/'bits-v1/development';manifest=json.loads((old/'manifest.json').read_text())
    reservation=ROOT/'evidence/bit-holdout/reservation.csv'
    assert sha(reservation)==manifest['reservation_sha256']
    for name in ['groups.json','view-alignment.json','layout.npz','base8.npz']:
        assert sha(old/name)==manifest['files'][name]
    groups=json.loads((old/'groups.json').read_text());alignment=json.loads((old/'view-alignment.json').read_text())
    fresh=set(pd.read_csv(reservation).official_key);assert not fresh&{g['key'] for g in groups}
    predictions=CACHE/'pilot-v1/fpnet-predictions.npz';pool=CACHE/'baseline/assets/casmi26-v2-pool/pool_fp.npy'
    assert sha(predictions)==manifest['source_logits_sha256'] and sha(pool)==manifest['source_fingerprints_sha256']
    with np.load(predictions) as loaded:
        assert loaded['view_hash'].item()==sha(CACHE/'pilot-v1/spectra.parquet')
        logits=loaded['z']
    packed=np.load(pool,mmap_mode='r');proj=projection(logits.shape[1])
    pids=np.unique(np.concatenate([np.asarray(g['pids'],dtype=int) for g in groups]));lookup={int(pid):i for i,pid in enumerate(pids)}
    projected=np.empty((len(pids),WIDTH))
    for lo in range(0,len(pids),512):
        selected=pids[lo:lo+512]
        bits=np.unpackbits(packed[selected],axis=1,bitorder='big')[:,:logits.shape[1]].astype(float)
        projected[lo:lo+len(selected)]=proj.T.dot(bits.T).T
    queries=[];views=[];candidates=[];lengths=[];view_lengths=[];truth=[];consumed=[];measured=[]
    for g,a in zip(groups,alignment):
        assert g['key']==a['key'] and a['singles']==g['spectra']
        start=a['start'];singles=a['singles'];merges=a['merges']
        available=singles>0 and merges>0;measured.append(available)
        if available:
            single=expit(logits[start:start+singles].astype(float))
            merged=expit(logits[start+singles:start+singles+merges].astype(float)).mean(axis=0)
            queries.append(proj.T.dot(merged));views.append(proj.T.dot(single.T).T)
        else:
            assert singles==merges==0
            queries.append(np.zeros(WIDTH));views.append(np.empty((0,WIDTH)))
        candidates.append(projected[[lookup[int(pid)] for pid in g['pids']]])
        lengths.append(len(g['pids']));view_lengths.append(singles)
        truth.append(g['candidates'].index(g['key']) if g['key'] in g['candidates'] else -1)
        consumed.extend(range(start,start+singles+merges))
    assert consumed==list(range(len(logits)))
    OUT.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(OUT/'inputs.npz',query=np.array(queries),candidates=np.vstack(candidates),
                        starts=np.r_[0,np.cumsum(lengths)],truth=np.array(truth),views=np.vstack(views),
                        view_starts=np.r_[0,np.cumsum(view_lengths)],measured=np.array(measured))
    sparse.save_npz(OUT/'projection.npz',proj)
    receipt=dict(molecules=len(groups),candidates=sum(lengths),single_views=sum(view_lengths),
                 all_encoder_views=len(logits),unmeasured_queries=sum(not v for v in measured),input_bits=logits.shape[1],projected_dimensions=WIDTH,
                 seed=SEED,projection='fixed sparse signed sketch, three entries per source bit; lossy',
                 fresh_holdout_opened=False,encoder_inference=False,
                 source_manifest_sha256=sha(old/'manifest.json'),reservation_sha256=sha(reservation),
                 source_logits_sha256=sha(predictions),source_fingerprints_sha256=sha(pool),
                 builder_sha256=sha(Path(__file__)),files={n:sha(OUT/n) for n in ['inputs.npz','projection.npz']})
    (OUT/'manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    evidence=ROOT/'evidence/molecular-geometry';evidence.mkdir(exist_ok=True)
    (evidence/'input-manifest.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
