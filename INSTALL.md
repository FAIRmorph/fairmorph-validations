# Installation

> **Proof of concept** for Germany's [Prototype Fund](https://prototypefund.de/). This repository holds a dataset-specific validation, not end-user software.

## Requirements

- Python 3.11 or later, Git and `pip`
- Network access to clone the FAIRmorph Engine and the CS-PHOC repository at their pinned revisions

## Set up

From the root of a clone of this repository:

```bash
python -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1

git clone https://github.com/FAIRmorph/fairmorph-engine.git dependencies/fairmorph-engine
git -C dependencies/fairmorph-engine checkout ecb739128d5196760eef848c2f73f67859de9bbb
git clone https://github.com/us-amlr/cs-phoc.git dependencies/cs-phoc
git -C dependencies/cs-phoc checkout 64f0b77e631c711c681306bbb56a7636ae91a471
python -m pip install --require-hashes --only-binary=:all: -r dependencies/fairmorph-engine/requirements/runtime.txt
python -m pip install --no-deps -e dependencies/fairmorph-engine
```

The Engine revision is the one named in [`ENGINE_REVISION`](ENGINE_REVISION); the workflow reads the same file. The Engine's dependencies are installed from its hashed lock `requirements/runtime.txt`, so the pinned Engine commit also pins every package and file the validation runs with; `--require-hashes` refuses any file whose checksum differs and `--only-binary=:all:` never builds a package from source.

## Run

```bash
python scripts/validate_cs_phoc.py --upstream dependencies/cs-phoc --output validation-output
```

The [reproduction guide](docs/CS-PHOC-REPRODUCTION-AND-RESULTS.md) explains each check and the report. Generated projects and reports stay in `validation-output/`, which is not committed.
