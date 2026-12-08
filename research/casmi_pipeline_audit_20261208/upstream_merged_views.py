"""Measure representation information loss in existing opened polarity merges."""
import sys
sys.dont_write_bytecode=True
import importlib,types
import numpy as np
import pandas as pd
from upstream_audit import A,P,allowed,selected_rows,write

def main():
    groups,_=allowed();rows=selected_rows(pd.read_parquet(P/'spectra.parquet'))
    pkg=types.ModuleType('upstream_merge_pinned');pkg.__path__=[str(A/'casmi26-v3-models/code/casmi')];sys.modules[pkg.__name__]=pkg
    spec=importlib.import_module(pkg.__name__+'.spectra');chem=importlib.import_module(pkg.__name__+'.chem');records=[]
    for g in groups:
        rr=rows.get(g['key'],[])
        for mode in sorted({r['ionization_mode'] for r in rr}):
            sr=[r for r in rr if r['ionization_mode']==mode]
            mz,it=spec.merge_spectra([(r['ms2_mzs'],r['ms2_normalized_intensities']) for r in sr]);first=sr[0]
            energies=[float(v) for r in sr for v in np.asarray([] if r['collision_energy_ev'] is None else r['collision_energy_ev'],float).ravel() if np.isfinite(v)]
            precursors=[float(r['precursor_mz']) for r in sr];adducts=sorted({r['adduct'] for r in sr})
            charges=sorted({chem.ADDUCTS[r['adduct']][1] for r in sr if r['adduct'] in chem.ADDUCTS})
            records.append({'key':g['key'],'mode':mode,'rows':[int(r['row_id']) for r in sr],'row_count':len(sr),
                'adducts':adducts,'charges':charges,'encoder_adduct':first['adduct'],'encoder_precursor_mz':float(first['precursor_mz']),
                'precursor_mz_min':min(precursors),'precursor_mz_max':max(precursors),
                'sources':sorted({str(r['ingest_lib']) for r in sr}),'instruments':sorted({str(r['instrument_type']) for r in sr}),
                'distinct_energies':sorted(set(energies)),'encoder_mean_energy':float(np.mean(energies)) if energies else None,
                'merged_raw_peak_count':len(mz),'merged_peaks_above_first_precursor_plus2':int((mz>first['precursor_mz']+2.).sum()),
                'higher_precursor_rows':sum(r['precursor_mz']>first['precursor_mz']+.01 for r in sr)})
    mixed=[r for r in records if len(r['adducts'])>1]
    write('upstream_merge_receipt.json',{'scope':'description of unchanged baseline aggregation; no claim that altering it improves identification',
       'merged_views':len(records),'multirow_merges':sum(r['row_count']>1 for r in records),'mixed_adduct_merges':len(mixed),
       'mixed_charge_merges':sum(len(r['charges'])>1 for r in records),'mixed_instrument_merges':sum(len(r['instruments'])>1 for r in records),
       'mixed_source_merges':sum(len(r['sources'])>1 for r in records),'mixed_energy_merges':sum(len(r['distinct_energies'])>1 for r in records),
       'precursor_spread_above_001_Da':sum(r['precursor_mz_max']-r['precursor_mz_min']>.01 for r in records),
       'mixed_adduct_merges_with_clipped_peaks':sum(r['merged_peaks_above_first_precursor_plus2']>0 for r in mixed),
       'mixed_adduct_merged_peaks_above_first_precursor_plus2':sum(r['merged_peaks_above_first_precursor_plus2'] for r in mixed),
       'records':records})

if __name__=='__main__':main()
