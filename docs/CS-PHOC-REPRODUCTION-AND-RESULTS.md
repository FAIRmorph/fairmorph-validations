# Reproduce the CS-PHOC validation

This guide reruns the [CS-PHOC validation](../cs-phoc/validation/README.md) and explains its report. One command builds a new FAIRmorph project, runs the Engine with both answers for `pup_count` and compares the result with the authors' published Darwin Core Archive.

> **Proof of concept.** The test confirms decisions under an automated identity; this is not a scientific approval.

## Pinned inputs

| Input | Revision |
| --- | --- |
| FAIRmorph Engine | the commit in [`ENGINE_REVISION`](../ENGINE_REVISION) – every CI run on `main` validates exactly that commit and names it in its job summary; its dependencies from its hashed lock `requirements/runtime.txt` |
| CS-PHOC repository | [`us-amlr/cs-phoc@64f0b77`](https://github.com/us-amlr/cs-phoc/tree/64f0b77e631c711c681306bbb56a7636ae91a471): the two input files and the authors' Darwin Core tables |
| Published archive | CS-PHOC version 2.4, [10.48361/gklk1u](https://doi.org/10.48361/gklk1u), stored in `cs-phoc/reference/ipt-v2.4/dwca.zip` |

All checksums are in [`cs-phoc/source.json`](../cs-phoc/source.json). The two CSV files in the [example kit](../cs-phoc/example/README.md) are byte-identical copies of the upstream files; the test checks this against the upstream Git objects.

## Run

Requires Python 3.11 or later and Git. From the root of a clone of this repository:

```bash
python -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1

git clone https://github.com/FAIRmorph/fairmorph-engine.git dependencies/fairmorph-engine
git -C dependencies/fairmorph-engine checkout "$(cat ENGINE_REVISION)"
git clone https://github.com/us-amlr/cs-phoc.git dependencies/cs-phoc
git -C dependencies/cs-phoc checkout 64f0b77e631c711c681306bbb56a7636ae91a471
python -m pip install --require-hashes --only-binary=:all: -r dependencies/fairmorph-engine/requirements/runtime.txt
python -m pip install --no-deps -e dependencies/fairmorph-engine

python scripts/validate_cs_phoc.py --upstream dependencies/cs-phoc --output validation-output
```

The output folder must not exist yet. It receives the FAIRmorph project `cs-phoc.fairmorph` and `validation-report.json`. The command prints every check and exits with an error if one fails. The same run happens on every push in [GitHub Actions](https://github.com/FAIRmorph/fairmorph-validations/actions), which keeps the report for 14 days.

## What the script does

The script calls only the Engine's command line, in the order the Workbench uses:

1. `init-project`, `import-resource` for both files, `register-rules` and `select-rules` with the example rule file.
2. `run` must be refused with `approval_required` for `counts/pup_count`, and no RUN may exist.
3. `revise-field` with the documented answer ([`answers/pup_count-documented.json`](../cs-phoc/answers/pup_count-documented.json)), `confirm-rules` for the whole rule file, the dataset description from the authors' EML ([`dataset-metadata.json`](../cs-phoc/dataset-metadata.json)) staged and approved, then `run`, `show-run` and `export-dwca`.
4. `revise-field` with the other answer ([`answers/pup_count-empty-as-zero.json`](../cs-phoc/answers/pup_count-empty-as-zero.json)), `confirm-rules` for that field only, then `run`, `show-run` and `export-dwca` again.
5. `show-run` of the first RUN and `list-runs`.

Next to these calls it recounts the original CSV files with Python's `csv` module and reads both archives as their `meta.xml` declares them. It never changes a value.

## The checks

| Check | Passes when |
| --- | --- |
| `example_files_are_the_published_files` | Both example files equal the upstream files, and the stored archive has the pinned checksum |
| `published_archive_equals_upstream_tables` | Every term of the published archive 2.4 equals the authors' tables at the pinned commit |
| `refused_without_answer` | The Engine refuses to run while `pup_count` is open |
| `documented_answer_no_changes` | The audit of the first RUN records 0 changed, 0 rejected and 0 out-of-limit values |
| `documented_answer_keeps_empty_cells_missing` | 4,500 empty count cells (200 in `pup_count`) are missing, and the archive holds one occurrence per recorded cell |
| `zeros_kept_as_zero` | The archive holds as many counts of `0` as the original files |
| `occurrence_status_from_zero_meaning` | The Engine sets `absent` for every zero and `present` for every positive count, as published |
| `archive_equals_published` | Same events and occurrences as the published archive; every mapped term identical |
| `eml_names_run_and_answer` | The archive's EML names the RUN and the `pup_count` answer revision |
| `other_answer_converts_exactly_the_empty_pup_cells` | The second RUN records 200 changed values, empty before and `0` after, exactly at the empty `pup_count` cells |
| `inserted_zero_rows_untouched` | The 8 rows the authors inserted hold `pup_count = 0`, and the second answer changes none of them |
| `other_archive_differs_only_by_the_converted_cells` | The second archive holds every published record unchanged plus one `absent` pup record per converted cell |
| `first_run_unchanged` | The first RUN still verifies with its own answer, and both RUNs are listed |

The report lists, for each of the authors' statements in [`assumptions.json`](../cs-phoc/assumptions.json), the checks that test it, and for each published term the number of differences.

## Reading the comparison

Records are matched by `eventID` and `occurrenceID`, both built by the rule file in the authors' form (`185-1`, `1-1-344008-1-1`). Values are compared as written, as text. `dynamicProperties` is not compared because the published value is not valid JSON; the report states this reason next to the term.

To see that the comparison can fail: change one value in `cs-phoc/example/rules.json`, for example the life stage `"pup"` to `"pups"`. The run then reports 1,944 differences in `lifeStage` and fails.
