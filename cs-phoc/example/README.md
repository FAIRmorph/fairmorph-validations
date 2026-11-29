# CS-PHOC example kit

The example for the FAIRmorph demonstrator: real seal census data with a prepared rule file in which one question is left open. The [Workbench](https://github.com/FAIRmorph/fairmorph-workbench) ships this folder; *Start with the example* fills in its three files when a new project is created.

| File | Contents |
| --- | --- |
| `cs-phoc-events.csv` | 322 surveys: dates, number of survey days, whether Punta San Telmo was surveyed |
| `cs-phoc-counts.csv` | 2,144 count records: species and location per survey, ten count columns by life stage and sex |
| `rules.json` | The prepared rule file: 23 field definitions, the processing steps and the Darwin Core mapping |
| `LICENSE-CC0-1.0` | The licence of the data |

**The data** are the two files of the published CS-PHOC dataset, byte for byte as in [`us-amlr/cs-phoc@64f0b77`](https://github.com/us-amlr/cs-phoc/tree/64f0b77e631c711c681306bbb56a7636ae91a471/data/manuscript). Please cite the original work:

> Woodman S M, Borras-Chavez R, Goebel M E, Torres D, Aguayo A, Krause D J (2026). CS-PHOC: weekly census counts of Southern Ocean phocids at Cape Shirreff, Livingston Island. Version 2.4. SCAR - AntOBIS. https://doi.org/10.48361/gklk1u

**The rule file** was prepared once for this example; it is not a FAIRmorph default. Field `pup_count` is left open: in the demonstrator, the person answers what is counted, what `0` and an empty cell mean, and which values are valid. Everything else is prepared from the authors' documentation and approved as a whole. For the dataset description before the export, title and creators are in the citation above; abstract, licence and contact are in the authors' metadata behind the DOI.

With the authors' documented answer for `pup_count`, the Engine's Darwin Core Archive equals the published one; the [validation](../validation/README.md) checks this on every change.
