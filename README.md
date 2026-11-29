# FAIRmorph Validations

**Independent, reproducible tests of the FAIRmorph Engine with real research data.**

[FAIRmorph](https://www.fairmorph.org/) is open-source software that guides ecological researchers from raw field data to documented, checked and reusable data packages. This repository checks, from the outside, that the [Engine](https://github.com/FAIRmorph/fairmorph-engine) processes a real dataset correctly. It contains dataset-specific inputs, checks and evidence — not the Engine itself.

> **Proof of concept** for an application to Germany's Prototype Fund ([application and six-month plan, German](https://www.fairmorph.org/guide/prototype-fund/)). The results are neither an approved research publication nor a general-purpose publisher.

## Result

The test with the public **CS-PHOC** Antarctic seal census **passes**:

- **Integrity:** the original files stay unchanged, and the Engine's verified RUN matches its recorded inputs, configuration and checksums.
- **Content:** an independent audit compares every recorded value in the generated test exports (Darwin Core Archive, TSV, GeoJSON) with the original data.
- **Reproducible:** the whole test runs automatically in [GitHub Actions](https://github.com/FAIRmorph/fairmorph-validations/actions) from pinned sources.

The exports are test-only (`publication_ready: false`). Technical correctness for this dataset is not scientific approval, general-purpose export support or a completed Workbench workflow.

## Start here

- **[Results and interpretation](cs-phoc/validation/README.md)** — what was checked, the evidence and its limits
- **[Reproduce the test](docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md)** — original dataset, exact commands and audit interpretation
- [Test export formats](cs-phoc/validation/TEST-EXPORTS.md) and [independent content audit](cs-phoc/validation/INDEPENDENT-CONTENT-AUDIT.md)
- [Installation](INSTALL.md) and [original data and licences](THIRD-PARTY-NOTICES.md)

## What is tested where

| Layer | Provided by | Role in this test |
| --- | --- | --- |
| **Original CS-PHOC data** | [US AMLR / CS-PHOC](https://github.com/us-amlr/cs-phoc) | Two pinned, unmodified source CSVs |
| **FAIRmorph Engine** | [Engine repository](https://github.com/FAIRmorph/fairmorph-engine) | Import, a rule file with 23 field definitions and generic steps, refusal of the unconfirmed rule file, typed reading with a field audit and a verified RUN |
| **Dataset-specific code** | This repository | Test exports (DwC-A, TSV, GeoJSON) and the independent audit |
| **FAIRmorph Workbench** | [Workbench repository](https://github.com/FAIRmorph/fairmorph-workbench) | Not part of this test |

**Interpretation matters:** a recorded zero stays zero; a blank cell is omitted. GeoJSON points are census-site locations, not positions of individual animals. The TSV prepares a possible PANGAEA submission; it is not one.

## Reproduce

Requires **Python 3.11+** and Git. The [reproduction guide](docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md) lists the pinned revisions and every command:

```bash
python scripts/run_cs_phoc.py --upstream dependencies/cs-phoc --project validation-output/cs-phoc.fairmorph
RUN_ID=$(python -c 'import json,glob; files=glob.glob("artifacts/*-result.json"); assert len(files)==1, files; print(json.load(open(files[0]))["run_id"])')
python scripts/export_cs_phoc_test_formats.py --project validation-output/cs-phoc.fairmorph --run-id "$RUN_ID" --output validation-output/cs-phoc-test-exports
python scripts/audit_cs_phoc_test_exports.py --project validation-output/cs-phoc.fairmorph --exports validation-output/cs-phoc-test-exports --report validation-output/cs-phoc-final-content-audit.json
```

A successful audit reports `status: passed`.

## AI use and licences

The English field descriptions for this test were drafted with AI assistance, are labelled **"AI Description — added by FAIRmorph"** and are stored in the rule file with origin `ai_assistance`; data types, missing values and the meaning of zero follow the authors' data README. The test confirms them under an automated identity – an automated test confirmation, not a scientific approval. The original CS-PHOC authors did not write, review or endorse them. The Engine and Workbench do not use AI to interpret data.

Validation code and documentation: [Apache 2.0](LICENSE). The CS-PHOC source data keep their [CC0 1.0](THIRD-PARTY-NOTICES.md) designation; please cite the original data and publication. Generated projects, source objects and bulk exports are not committed.

Contributions and questions are welcome — see the [contribution guide](https://github.com/FAIRmorph/.github/blob/main/CONTRIBUTING.md).
