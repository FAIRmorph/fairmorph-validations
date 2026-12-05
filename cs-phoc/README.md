# The data validation case

[CS-PHOC](https://doi.org/10.48361/gklk1u) is a published dataset of weekly seal census counts at Cape Shirreff, Livingston Island, Antarctica, by US AMLR and INACH (Woodman et al., 2024, [Sci Data 11, 895](https://doi.org/10.1038/s41597-024-03744-9)). You will find the original datasets there.

 This directory holds everything the [validation](validation/README.md) for the FARImorph project uses besides the Engine and the upstream repository.

| Path | What it is |
| --- | --- |
| [`example/`](example/README.md) | The example kit: the two published CSV files and the prepared rule file with `pup_count` left open. The Workbench demonstrator bundles this folder. |
| `answers/` | Two answers for `pup_count`: the one documented by the authors, and "empty means no pups present" |
| `dataset-metadata.json` | Title, creators, abstract, licence and contact, taken from the authors' EML |
| `assumptions.json` | The authors' statements that the result is checked against, with their sources |
| `source.json` | Pinned upstream commit, Git object IDs and SHA-256 of every input and of the published archive |
| `reference/ipt-v2.4/dwca.zip` | The authors' published Darwin Core Archive, version 2.4, unchanged |
| [`validation/`](validation/README.md) | The results |

The rule file and the answers are the only places where decisions live. The 22 prepared field descriptions were drafted with AI assistance, are labelled as such and were reviewed by the FAIRmorph maintainer; their types, limits, missing values and the meaning of zero, the processing steps and the Darwin Core mapping follow the authors' README and scripts. They are prepared once for this dataset and are not FAIRmorph defaults.

Licences: the CS-PHOC files are CC0 1.0; see [third-party notices](../THIRD-PARTY-NOTICES.md).
