# Third-party data, licences and attribution

## This repository

Validation code, rule files, answers and documentation written for this repository are licensed under the **Apache License, Version 2.0** ([LICENSE](LICENSE)). This does not change the licence of the third-party data below.

## CS-PHOC data

- Dataset: Woodman S M, Borras-Chavez R, Goebel M E, Torres D, Aguayo A, Krause D J (2026). *CS-PHOC: weekly census counts of Southern Ocean phocids at Cape Shirreff, Livingston Island.* Version 2.4. SCAR - AntOBIS. https://doi.org/10.48361/gklk1u
- Publication: Woodman, S.M. et al. CS-PHOC: weekly census counts of Southern Ocean phocids at Cape Shirreff, Livingston Island. *Sci Data* 11, 895 (2024). https://doi.org/10.1038/s41597-024-03744-9
- Source repository: https://github.com/us-amlr/cs-phoc, pinned at `64f0b77e631c711c681306bbb56a7636ae91a471`
- Licence: **CC0 1.0 Universal** (https://creativecommons.org/publicdomain/zero/1.0/), as declared by the authors

This repository redistributes, unchanged:

| File | Origin |
| --- | --- |
| `cs-phoc/example/cs-phoc-events.csv`, `cs-phoc/example/cs-phoc-counts.csv` | `data/manuscript/` of the source repository at the pinned commit |
| `cs-phoc/reference/ipt-v2.4/dwca.zip` | The published Darwin Core Archive, version 2.4, from https://ipt-obis.gbif.us/archive.do?r=usamlr_cs-phoc&v=2.4, retrieved 2026-11-29; it includes the authors' metadata (`eml.xml`) |
| `cs-phoc/dataset-metadata.json` | Title, creators, abstract and contact taken from that metadata |

Checksums of all of them are in [`cs-phoc/source.json`](cs-phoc/source.json). CC0 does not require attribution, but please cite the dataset and the publication. The field descriptions, answers and the rule file in this repository were written for FAIRmorph; the CS-PHOC authors did not write, review or endorse them.

## Other datasets

A future dataset gets its own notice with source, version, checksums, licence, citation and any restrictions on redistribution. Do not assume that other datasets are CC0.
