# FAIRmorph Validations

**A test of FAIRmorph with real, published research data.**

## What this repository provides

- **The question:** Can FAIRmorph turn real raw data into exactly what its authors published — without changing anything unnoticed on the way?
- **The data:** CS-PHOC, a public census of seals in Antarctica. Its authors published both the raw tables and a finished archive on the biodiversity portal OBIS.
- **The test:** The raw tables go through FAIRmorph with the authors' own documented decisions, and the result is compared record by record with the authors' archive. The test code itself changes nothing.
- **The outcome:** The result matches the publication record by record (one of 31 terms cannot be compared), no value was changed unnoticed, and anyone can run the test again.

## Part of FAIRmorph

[FAIRmorph](https://www.fairmorph.org/) is open-source software that guides ecological researchers from raw field data to documented, checked and reusable data packages. It has three repositories: the [Engine](https://github.com/FAIRmorph/fairmorph-engine) processes and checks the data, the [Workbench](https://github.com/FAIRmorph/fairmorph-workbench) is the desktop app researchers work with, and **Validations** tests the result on real, published data. The CS-PHOC files and decisions used here are also the Workbench's built-in example.

> **Proof of concept** for an application to Germany's Prototype Fund ([application and six-month plan, German](https://www.fairmorph.org/guide/prototype-fund/)). Passing this test is not a scientific approval and does not make FAIRmorph production software.

## The CS-PHOC dataset

The Cape Shirreff Phocid Census ([CS-PHOC](https://github.com/us-amlr/cs-phoc)) is a long-term monitoring programme on Livingston Island, Antarctica. Since the austral summer of 1997/98, the U.S. Antarctic Marine Living Resources Program (NOAA) and the Chilean Antarctic Institute (INACH) have counted the seals hauled out on Cape Shirreff, usually once a week. The data are published under CC0 and described in [Woodman et al. 2024, *Scientific Data*](https://doi.org/10.1038/s41597-024-03744-9).

The data are two linked tables: one row per census (dates, season, research programme, whether the Punta San Telmo area was included) and one row per census, location and species — crabeater, elephant, leopard and Weddell seals — with counts by life stage and sex.

Why this dataset suits the test:

- **It is real and open.** Long-term field data from working scientists, free to use and to republish.
- **It has an independent reference.** The authors published both the raw tables and their own Darwin Core Archive on [OBIS](https://doi.org/10.48361/gklk1u), so FAIRmorph's result can be compared with a result FAIRmorph had no part in.
- **It asks the questions FAIRmorph is built for.** A `0` means "counted, none found", an empty cell means "not recorded", species need taxonomic identifiers, and the two tables must be joined into events and occurrences — decisions a person has to make, and which the authors documented.

## Result

The test **passes**. It runs in [GitHub Actions](https://github.com/FAIRmorph/fairmorph-validations/actions) from pinned sources.

| Check | Result |
| --- | --- |
| Archive with the authors' documented answer | 536 events and 16,940 occurrences as published; 30 of 31 terms identical (`dynamicProperties` is not compared: the published value is not valid JSON) |
| Changes on the way | None: the audit records 0 changed, 0 rejected and 0 out-of-limit values; the originals stay unchanged and every RUN verifies |
| A different answer ("empty means no pups present") | Exactly 200 located changes and 200 added `absent` records; the first RUN stays unchanged |

## Get started

Read the **[results](cs-phoc/validation/README.md)**: what is compared, the figures and their limits. To run the test yourself, set up the pinned Engine and CS-PHOC sources as described in **[installation](INSTALL.md)**, then:

```bash
python scripts/validate_cs_phoc.py --upstream dependencies/cs-phoc --output validation-output
```

## In this repository

- [`cs-phoc/`](cs-phoc/README.md) — the test case: the authors' two CSV files, byte-identical to [us-amlr/cs-phoc](https://github.com/us-amlr/cs-phoc) at `64f0b77`, the rule file, the two answers for `pup_count`, the dataset description, the authors' statements and their published archive 2.4
- `scripts/validate_cs_phoc.py` — the test: it runs the Engine, recounts the originals and compares the archives
- `ENGINE_REVISION` — the one Engine commit the test runs against, in CI and locally
- `docs/` — how to reproduce the test and what each check means

## Documentation

- **[Results](cs-phoc/validation/README.md)** — what is compared, the figures and their limits
- **[Reproduce the test](docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md)** — pinned revisions, the command and what each check means
- **[The CS-PHOC case](cs-phoc/README.md)** — the dataset and every file the test uses
- **[Installation](INSTALL.md)** and **[original data and licences](THIRD-PARTY-NOTICES.md)**

## Privacy and scientific boundaries

The test uses only published, openly licensed data (CC0). Its decisions are confirmed under an automated identity, which is not a scientific approval. The English descriptions of 22 fields in the rule file were drafted with AI assistance, are labelled **"AI Description — added by FAIRmorph"** and are stored with origin `ai_assistance`; their data types, limits, missing values and the meaning of zero follow the authors' data README, and the maintainer reviewed them against it. The answer for `pup_count` quotes the README directly. The CS-PHOC authors did not write, review or endorse these descriptions. The Engine and Workbench do not use AI to interpret data.

## How FAIRmorph is developed

FAIRmorph is maintained by Titus Keuler. Code and documentation are written with AI assistance (Claude); every change is reviewed and released by the maintainer. The [AI policy](https://github.com/FAIRmorph/.github/blob/main/AI_POLICY.md) says what the assistant does and does not do.

Contributions and questions are welcome — see the [contribution guide](https://github.com/FAIRmorph/.github/blob/main/CONTRIBUTING.md). Validation code and documentation: [Apache License 2.0](LICENSE). The CS-PHOC data, including the copies in this repository, keep their [CC0 1.0](THIRD-PARTY-NOTICES.md) designation; please cite the original dataset and publication.
