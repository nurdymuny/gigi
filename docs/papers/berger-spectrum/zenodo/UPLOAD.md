# Zenodo upload: The Floor Theorem, version 4

1. Open [the version 3 record](https://doi.org/10.5281/zenodo.24471504) and choose **New version**. Do not
   create a separate record. The [concept DOI](https://doi.org/10.5281/zenodo.24386613) remains the same.
2. Remove the inherited attachments **from the new draft only**. Upload these three files from this
   folder: `paper.pdf`, `floor-theorem-v4-source-and-code.zip`, and `MANIFEST.txt`. Set the PDF as the
   default preview.
3. Set version **4**, the resource type **Publication / Preprint**, the metadata in `metadata.json`,
   and the actual publication date. Paste `description.html` in the description editor's HTML source
   view. `metadata.json`, `description.html` and this guide are form inputs, not manuscript attachments.
4. Retain the earlier manuscript's **CC BY 4.0** terms for the paper and figures, and **PolyForm
   Noncommercial 1.0.0** for the GIGI programs. See `RIGHTS.md` in the ZIP. Zenodo supports mixed
   licenses; do not apply the paper's license as a blanket relicense of the repository software.
   PolyForm URL: <https://polyformproject.org/licenses/noncommercial/1.0.0>.
5. Verify the draft's filenames and checksums against the manifest and preview the record before
   authorizing publication. The previous version, its files and its DOI remain intact.

## Rebuild the package

From the GIGI repository root, use the version 4 builder located with these files. Its second argument is the
[version 3 deposited code ZIP](https://zenodo.org/records/24471504/files/floor-theorem-v3.3-code-and-data.zip).
The builder verifies that archive against Zenodo's checksum, then writes the reviewed v4 PDF, the combined
source-and-code ZIP, and the form files to a new folder. To reproduce the manifest:

```sh
python docs/papers/berger-spectrum/zenodo/build_package.py NEW_OUTPUT_DIRECTORY floor-theorem-v3.3-code-and-data.zip
```

The v3 packaging convention is still available at its frozen tag `floor-theorem-v3.3`.
