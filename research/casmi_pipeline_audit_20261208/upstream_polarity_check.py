"""Exact opened-row witnesses for polarity/adduct metadata disagreement."""
import sys
sys.dont_write_bytecode=True
import pandas as pd
from upstream_audit import P,F,allowed,selected_rows,chem_only,read,write
groups,_=allowed();rows=selected_rows(pd.read_parquet(P/'spectra.parquet',columns=['official_key','row_id','ionization_mode','adduct','precursor_mz','instrument_type','ingest_lib']))
chem=chem_only();census=read(F/'full-census.json')['records'];records=[]
for qi,g in enumerate(groups):
    for si,r in enumerate(rows.get(g['key'],[])):
        sign=1 if str(r['ionization_mode']).lower() in ['positive','pos','1'] else -1
        if r['adduct'] in chem.ADDUCTS and sign!=chem.ADDUCTS[r['adduct']][3]:
            records.append({'query_index':qi,'key':g['key'],'source_index':si,'row_id':int(r['row_id']),
                'adduct':r['adduct'],'declared_mode':r['ionization_mode'],'adduct_polarity':chem.ADDUCTS[r['adduct']][3],
                'precursor_mz':float(r['precursor_mz']),'graph_common':si in census[qi]['common_indices'],
                'instrument_type':str(r['instrument_type']),'ingest_lib':str(r['ingest_lib'])})
write('upstream_polarity_mismatches.json',{'count':len(records),'records':records,'scope':'metadata contradiction, not inferred correct replacement'})
print(records)
