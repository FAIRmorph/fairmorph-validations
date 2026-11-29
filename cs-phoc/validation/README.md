# CS-PHOC validation: results

**Result: passed.** When the two published CS-PHOC files run through the FAIRmorph Engine with the authors' documented answers, the Engine's Darwin Core Archive equals the archive the authors published as [version 2.4](https://doi.org/10.48361/gklk1u): the same 536 events and 16,940 occurrences, with every compared term identical. Nothing was changed on the way, and the audit says so.

> **Proof of concept.** All decisions are confirmed by an automated test identity, not by a person; this is no scientific approval. FAIRmorph did not collect or publish the CS-PHOC observations.

## What is compared

The authors turn their two published CSV files into a Darwin Core Archive with an R script ([`R/data_to_dwca.R`](https://github.com/us-amlr/cs-phoc/blob/64f0b77e631c711c681306bbb56a7636ae91a471/R/data_to_dwca.R)) and publish it through the OBIS IPT. The test does the same step with FAIRmorph: the [example kit](../example/README.md) (the same two files and a rule file) goes into the Engine, the documented answer for `pup_count` is given, and the Engine's archive is compared with the published one, record by record and term by term. The published archive itself holds the same records as the authors' tables at the pinned commit; the test checks this as well.

## Figures

| | Value | Source of the expected value |
| --- | ---: | --- |
| Survey records / count records | **322 / 2,144** | Original files |
| Count cells (10 count columns) | **21,440** | Original files |
| Cells with a count / empty cells | **16,940 / 4,500** | Original files |
| Zeros / positive counts | **11,599 / 5,341** | Original files |
| Sum of all counts | **79,232** | Original files; equals the sum of `total_count` |
| Events (322 at the core census locations, 214 at Punta San Telmo) | **536** | Published archive 2.4 |
| Occurrences | **16,940** | Published archive 2.4 |
| `occurrenceStatus` absent / present | **11,599 / 5,341** | Published archive 2.4 |
| Audit of the RUN: changed / rejected / out of limits | **0 / 0 / 0** | — |
| Empty count cells kept as missing, never zero | **4,500** (200 of them `pup_count`) | Original files |
| Published terms compared and identical | **30 of 31** | Published archive 2.4 |

The one term not compared is `dynamicProperties`: the published value, for example `{""research_program"": ""INACH""}`, is not valid JSON (doubled quotes in a field without enclosing quotes), so the rule file does not map it.

The sum of 79,232 is an arithmetic check, not a population estimate. Some zeros were added by the authors while harmonising the data (see below), so a zero is a documented count of none, not necessarily a zero written in the field.

## The other answer

The same project is then given a second answer for `pup_count`: an empty cell means "no pups present" and is read as `0`. This contradicts the authors' documentation on purpose.

- The new RUN records exactly **200 changed values**, one per empty `pup_count` cell, each with file, row and column (the first is row 1446 of the counts file), empty before and `0` after.
- The archive then has **17,140 occurrences**: all 16,940 published records unchanged, plus 200 new pup records with count `0` and status `absent`.
- The first RUN is unchanged and still verifies; the list of RUNs shows both with their answer revisions.

So the published result follows from the authors' answer, and a different answer changes only what it concerns, visibly.

## The authors' statements the result is checked against

These statements are not FAIRmorph rules and the Engine does not read them; they are assumptions this test checks FAIRmorph's result against ([`assumptions.json`](../assumptions.json)).

| Statement by the authors | Source | Checked by |
| --- | --- | --- |
| "each record has a numeric value if and only if a count of that species/count type was conducted, and a blank (i.e., NA) if no data were recorded" | [data README](https://github.com/us-amlr/cs-phoc/blob/64f0b77e631c711c681306bbb56a7636ae91a471/data/manuscript/README.md#L27) | Empty cells stay missing; archive equals the publication |
| Blank versus zero entries were checked for consistency | EML 2.4, quality control | Zeros kept as zero |
| `pup_count`: "Aggregate count of pups (young of the year, less than one year old) of any sex" | [data README](https://github.com/us-amlr/cs-phoc/blob/64f0b77e631c711c681306bbb56a7636ae91a471/data/manuscript/README.md#L53) | The documented answer; no value changed |
| Empty cells are dropped; a count of `0` is `absent`, above `0` `present` | [`data_to_dwca.R`](https://github.com/us-amlr/cs-phoc/blob/64f0b77e631c711c681306bbb56a7636ae91a471/R/data_to_dwca.R#L110-L111) | `occurrenceStatus` set by the Engine from the confirmed meaning of zero |
| Count columns stand for life stage and sex; one event per survey and census location | [`data_to_dwca.R`](https://github.com/us-amlr/cs-phoc/blob/64f0b77e631c711c681306bbb56a7636ae91a471/R/data_to_dwca.R#L26-L43) | Archive equals the publication |
| Zero rows were inserted for two Punta San Telmo surveys without phocid records (2009-11-01, 2009-11-08) | [`manuscript_data.R`](https://github.com/us-amlr/cs-phoc/blob/64f0b77e631c711c681306bbb56a7636ae91a471/R/manuscript_data.R#L101-L102) | Their 8 rows hold `pup_count = 0`; the other answer touches none of them |

## Where each value comes from

- **From the data cells:** identifiers, dates, survey days, species names, counts. In the RUN's column origins every count goes back to its source column; with the documented answer the audit records no change.
- **From decisions in the rule file:** what each count column stands for (life stage, sex), the coordinates and names of the two census locations, the WoRMS identifiers of the four species, and fixed values such as `basisOfRecord`, the sampling protocol and the geography. The authors set these in their script; the WoRMS identifiers come from their online lookup. In FAIRmorph each one is a written, confirmed decision in the rule file, and the step that sets it is named with its purpose in the EML `methods`.

## Limits

- **Values built by a step are traced through the rule file, not cell by cell.** The audit records every value read, changed or rejected; identifiers and fixed values that a step builds are documented by the step and its purpose but get no entry of their own. Status: *Partial*.
- **The scope is the step from the published CSV files to the Darwin Core Archive.** How the authors built the CSV files from their raw records, and the WoRMS lookup, are outside the test.
- **EML is not compared.** The dataset description (title, creators, abstract, licence, contact) is entered from the authors' EML; comparing it would be circular. FAIRmorph's EML `methods` describe FAIRmorph's processing, not the field methods.
- **No scientific approval** of any field meaning, and no endorsement by the CS-PHOC authors.

How to rerun the test and read its report: [reproduction guide](../../docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md). Original data and citation: [third-party notices](../../THIRD-PARTY-NOTICES.md).
