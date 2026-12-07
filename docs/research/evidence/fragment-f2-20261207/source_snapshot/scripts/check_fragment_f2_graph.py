"""Replay indexed graph construction against all 200 frozen F1 graphs."""
import sys,json,time
from pathlib import Path
from dataclasses import asdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_inputs import load_opened,LOCAL,write,sha
from casmi.fragment_graph import enumerate_fragments,baseline_rows
from casmi.f2_fragment_graph import Prepared,build_indexed


def main():
    groups,spectra,pool,masses,offset,chem,fpnet,frag,_=load_opened()
    rows={int(r['row_id']):r for r in spectra.to_dict('records')};n=0;start=time.perf_counter()
    census=json.loads((ROOT/'evidence/fragment-explanation/f1-census.json').read_text())
    for item in census['selected']:
        row=rows[item['spectrum']];fs,bonds=enumerate_fragments(pool.iloc[item['pid']].smiles,chem,frag)
        pm,pi=fpnet.prep_peaks(row['ms2_mzs'],row['ms2_normalized_intensities'],row['precursor_mz'])
        graph,_=build_indexed(Prepared(fs,bonds,frag),pm,pi*pi,row['adduct'],chem,frag,source_id=item['key'])
        expected=json.loads((LOCAL/'graphs'/(item['key']+'.json')).read_text())
        assert json.loads(json.dumps(asdict(graph)))==expected,item['key']
        assert graph.digest==item['graph_sha256'];n+=1
    write(ROOT/'evidence/fragment-f2/graph-parity.json',dict(graphs=n,exact_nodes_edges_weights_provenance_hashes=True,
        source_sha256=sha(ROOT/'casmi/f2_fragment_graph.py'),seconds=time.perf_counter()-start))
    print(f'PASS: {n} graphs identical including provenance hashes',flush=True)


if __name__=='__main__':main()
