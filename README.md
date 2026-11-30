# FAIRmorph Validations

**Independent, reproducible tests of the FAIRmorph Engine with real research data.**

[FAIRmorph](https://www.fairmorph.org/) is open-source software that guides ecological researchers from raw field data to documented, checked and reusable data packages. This repository checks, from the outside, whether the [Engine](https://github.com/FAIRmorph/fairmorph-engine) turns a real, published dataset into what its authors published, and whether every step can be traced.

> **Proof of concept** for an application to Germany's Prototype Fund ([application and six-month plan, German](https://www.fairmorph.org/guide/prototype-fund/)). Passing this test is not a scientific approval and does not make FAIRmorph production software.

## Result

The test with the public **CS-PHOC** Antarctic seal census **passes**. The authors' two published CSV files and their documented answers go in; the Engine's Darwin Core Archive comes out and equals the authors' published archive, record by record, in 30 of its 31 terms; the remaining term, `dynamicProperties`, is not compared because the published value is not valid JSON. The original files stay unchanged, and every RUN verifies against its recorded inputs and checksums. The whole test runs in [GitHub Actions](https://github.com/FAIRmorph/fairmorph-validations/actions) from pinned sources.

## How the test works

1. **The input is the authors' data.** The two CSV files of the CS-PHOC dataset are used as published, byte for byte.
2. **Everything that shapes the result is a visible decision.** A rule file holds the field definitions, the processing steps and the Darwin Core mapping, each taken from the authors' documentation. One field, `pup_count`, is left open and answered the way a person answers it in the [Workbench](https://github.com/FAIRmorph/fairmorph-workbench). Everything else is confirmed as a whole.
3. **The test code transforms nothing.** It drives the Engine through its command line, recounts the original files independently, and compares.
4. **The reference is the authors' publication.** Expected values come from the published Darwin Core Archive (version 2.4) and the original files, never from FAIRmorph's own output.
5. **Differences are reported, not fixed.** The comparison is strict: no tolerances, no translation of identifiers. Any difference that is not explained fails the test.

A second answer for `pup_count`, empty cells read as "no pups present", shows the other side: the result then differs from the publication in exactly the cells that answer concerns, and the audit lists each of them.

## Start here

- **[Results](cs-phoc/validation/README.md)**: what is compared, the figures and their limits
- **[Reproduce the test](docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md)**: pinned revisions, the command and what each check means
- [The CS-PHOC case](cs-phoc/README.md) and [the example kit](cs-phoc/example/README.md) that the Workbench demonstrator uses
- [Installation](INSTALL.md) and [original data and licences](THIRD-PARTY-NOTICES.md)

## AI use and licences

The English descriptions of 22 fields in the rule file were drafted with AI assistance, are labelled **"AI Description — added by FAIRmorph"** and are stored with origin `ai_assistance`; their data types, limits, missing values and the meaning of zero follow the authors' data README. The FAIRmorph maintainer reviewed them against that README, and each basis says so. The answer for `pup_count` quotes the README directly. The test confirms all decisions under an automated identity, which is not a scientific approval. The CS-PHOC authors did not write, review or endorse these descriptions. The Engine and Workbench do not use AI to interpret data. How AI assistance is used in developing FAIRmorph is set out in the [AI policy](https://github.com/FAIRmorph/.github/blob/main/AI_POLICY.md).

Validation code and documentation: [Apache 2.0](LICENSE). The CS-PHOC data, including the copies in this repository, keep their [CC0 1.0](THIRD-PARTY-NOTICES.md) designation; please cite the original dataset and publication.

Contributions and questions are welcome; see the [contribution guide](https://github.com/FAIRmorph/.github/blob/main/CONTRIBUTING.md).
