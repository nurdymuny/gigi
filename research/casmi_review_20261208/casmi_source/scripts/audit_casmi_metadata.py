"""Audit source metadata without model fitting or reading the full peak arrays."""
import argparse
import collections
import csv
import json
from pathlib import Path
import pyarrow.parquet as pq

p = argparse.ArgumentParser()
p.add_argument('directory', type=Path)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
columns = ['inchikey14', 'ingest_lib', 'ionization_mode', 'instrument_type', 'adduct']
counts = {key: collections.Counter() for key in columns}
train = pq.ParquetFile(a.directory / 'train.parquet')
rows = 0
for batch in train.iter_batches(batch_size=65536, columns=columns):
    rows += batch.num_rows
    for key in columns:
        counts[key].update(batch.column(key).to_pylist())
assert rows == train.metadata.num_rows
test = pq.read_table(a.directory / 'test.parquet', columns=['molecule_id', 'spectrum_id'])
test_molecules = test['molecule_id'].to_pylist()
test_spectra = test['spectrum_id'].to_pylist()
with (a.directory / 'sample_submission.csv').open(newline='', encoding='utf-8') as stream:
    submission = list(csv.DictReader(stream))
submission_ids = [row['molecule_id'] for row in submission]
assert len(submission_ids) == len(set(submission_ids)), 'duplicate sample-submission molecule'
assert set(submission_ids) == set(test_molecules), 'sample submission and test IDs differ'
identity_counts = counts.pop('inchikey14')
missing = identity_counts.pop(None, 0) + identity_counts.pop('', 0)
report = dict(scope='Metadata audit only; provided InChIKey14 values are not independently canonicalized yet.',
    train_rows=rows, distinct_provided_inchikey14=len(identity_counts),
    rows_missing_identity=missing, provided_identities_with_multiple_rows=sum(v > 1 for v in identity_counts.values()),
    maximum_rows_per_provided_identity=max(identity_counts.values()),
    training_has_molecule_id='molecule_id' in train.schema_arrow.names,
    training_has_spectrum_id='spectrum_id' in train.schema_arrow.names,
    test_rows=test.num_rows, test_molecules=len(set(test_molecules)),
    test_unique_spectrum_ids=len(set(test_spectra)), sample_submission_rows=len(submission),
    sample_submission_ids_match_test=True,
    test_has_structure_labels=bool({'normalized_smiles', 'inchikey14', 'inchikey'} & set(pq.ParquetFile(a.directory / 'test.parquet').schema_arrow.names)),
    categories={key:[dict(value=value,rows=count) for value,count in counter.most_common()] for key,counter in counts.items()},
    limitations=['No peak-level duplicate audit yet.', 'Repeat rows are not necessarily independent measurements.',
        'No model fitted, no held-out score and no leaderboard result.'])
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k:v for k,v in report.items() if k != 'categories'}, indent=2))
