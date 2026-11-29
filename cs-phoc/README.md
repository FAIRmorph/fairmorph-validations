# CS-PHOC: real-data validation case

This is the **dataset-specific test fixture** for the FAIRmorph Engine proof of concept. Start with the [validation results](validation/README.md), then consult the [reproduction guide](../docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md) for the complete data flow, exact commands and scientific caveats. The [repository overview](../README.md) explains the distinct roles of the original research, the Engine, this validation code and the Workbench.

The original [US AMLR / CS-PHOC](https://github.com/us-amlr/cs-phoc/tree/64f0b77e631c711c681306bbb56a7636ae91a471) CSVs are **not** included here. The test checks them out at an immutable commit and imports them unchanged. See [source attribution and licensing](../THIRD-PARTY-NOTICES.md).

## What is in this directory?

| Path | Purpose |
| --- | --- |
| `configurations/drafts/rules-technical.json` | Engine rule file: the technical steps and 23 field definitions – English AI-assisted descriptions with limitations; data types, missing values and the meaning of zero from the CS-PHOC data README. Confirmed only by the test runner's automated identity, **not** by a person. Resource IDs are placeholders until assigned by actual import. |
| `configurations/drafts/dataset-metadata.json` | Unapproved dataset metadata draft. |
| [Test export specification](validation/TEST-EXPORTS.md) | CS-PHOC-specific Event/Occurrence, TSV and GeoJSON transformation rules and technical limitations. |
| `validation/source-baseline.json` | Source-derived expected row counts and Git blob identities; **not an Engine RUN result**. |
| [Validation results](validation/README.md) | Checked outcomes, export specifications, independent audit and interpretation limits. |

## At a glance

- **Real input:** 322 survey-window records, 2,144 count records; 16,940 nonblank category values, 4,500 blanks, 11,599 explicit zeros, sum 79,232.
- **Engine actually demonstrated:** Unchanged source import, pinned and verifiable RUN/2 using generic unpivot/filter/join operators, refusal of the RUN until the rule file is confirmed, and typed reading of all 23 fields with a field audit (no rejected or out-of-limit values; 4,500 empty category cells kept as missing, not zero).
- **This repository's test transformation:** 536 site-specific Events, 16,940 category Occurrences, 16,940 PANGAEA-preparation TSV rows and 536 representative GeoJSON site-event points.
- **Independent audit:** All source-recorded cells versus exported tabular files, seven targeted samples, Event references and spatial values, ZIP integrity and TDWG `meta.xml` XSD.
- **Not demonstrated:** Complete Workbench UI flow, generic Engine publication export, formally approved scientific field/mapping decisions or a publication-ready package.

The AI-assisted descriptions are labelled **“AI Description — added by FAIRmorph”** and were not written, reviewed, approved or endorsed by the CS-PHOC authors/owners. FAIRmorph Engine and Workbench do not depend on AI.

To reproduce, follow **[the reviewer guide](../docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md#4-reproduce-the-full-outcome)**. Generated source objects, projects and export files must remain outside the repository history.
