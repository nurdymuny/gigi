# Version 1 Zenodo upload

Manuscript and evidence pin: `38c292af470743d719b5b82a20963f188537482b`.
The two package builds were byte-identical. The author approved deposit
and confirmed the funding and competing-interest declarations.

From the repository root:

```sh
python docs/papers/right-energy-wrong-response/zenodo/build_zenodo.py NEW_OUTPUT_DIRECTORY
```

Create a new Zenodo publication / preprint (not a version of another
paper). Upload exactly the four files in the output directory:

| File | Bytes | SHA256 |
|---|---:|---|
| right-energy-wrong-response.pdf | 281276 | 4dc1eb755e9955120c9a18e6f05ea3410df8a1306afaf5f915011c5fa94daaee |
| right-energy-wrong-response-latex.zip | 29888 | 338df9c0d9754ccbda02c1de18e841628848280e5bef614ead6515affdc6cb12 |
| right-energy-wrong-response-code-and-data.zip | 466521 | 44075ff1922cfa3abdb6c3ce5df70f64cc27c3c61f8636bc20abcb5f613f3478 |
| MANIFEST.txt | 411 | a928e5801c22e609aae8e588e0430ab334a3304b0bded5384988d67d8a27b429 |

Use [metadata.json](metadata.json) and [description.html](description.html)
for the title, author, ORCID, affiliations, description, keywords, version,
related works, language and notes. The manuscript and original figure are
CC BY 4.0; repository code, style and evidence retain the PolyForm
Noncommercial license (RIGHTS.md).

Verify file names and sizes in the staged deposit, then publish. Record the
version DOI and public checksums only after publication has been observed.
No DOI has yet been assigned in this repository record.
