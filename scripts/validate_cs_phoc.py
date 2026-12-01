#!/usr/bin/env python3
"""CS-PHOC real-data validation of the FAIRmorph Engine.

The question: when the authors' published input files run through the FAIRmorph
Engine with the authors' documented answers, does the result equal what the
authors published?

Inputs, all pinned in ``cs-phoc/source.json``:

- the example kit: the two published CS-PHOC CSV files and the prepared rule
  file with ``pup_count`` left open (``cs-phoc/example/``);
- two answers for ``pup_count`` (``cs-phoc/answers/``) and the dataset
  description taken from the authors' EML (``cs-phoc/dataset-metadata.json``);
- the authors' published Darwin Core Archive, version 2.4
  (``cs-phoc/reference/ipt-v2.4/dwca.zip``).

This script transforms no data. It drives the Engine through its command line,
recounts the original CSV files with the standard ``csv`` module, and compares
the Engine's archive with the published one term by term. Every confirmation is
given by an automated test identity; it is not a scientific approval.
"""
import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "cs-phoc"
DWC = "http://rs.tdwg.org/dwc/terms/"
DWC_TEXT = {"d": "http://rs.tdwg.org/dwc/text/"}
TEST_IDENTITY = "fairmorph-validations (automated test confirmation, not a scientific approval)"
PUP = "counts/pup_count"
# Published term left out of the rule file's mapping, with the reason.
NOT_MAPPED = {
    "Event": {
        "dynamicProperties": "The published value is not valid JSON (doubled quotes in a field without "
        "enclosing quotes); FAIRmorph does not reproduce it.",
    },
    "Occurrence": {},
}
KEY_TERM = {"Event": "eventID", "Occurrence": "occurrenceID"}


class EngineError(RuntimeError):
    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


def engine(*args):
    """Run one Engine command and return the data of its result event."""
    process = subprocess.run(
        [sys.executable, "-m", "fairmorph_engine.cli", *map(str, args)],
        capture_output=True, text=True, check=False,
    )
    events = [json.loads(line) for line in process.stdout.splitlines() if line.startswith("{")]
    result = next((e for e in reversed(events) if e.get("event") == "result"), None)
    if result is None:
        raise RuntimeError(f"Engine {args[0]} gave no result: {process.stderr.strip()}")
    if result.get("status") != "success":
        raise EngineError(result.get("message", ""), result.get("code"))
    return result.get("data")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_sources(source, upstream):
    """The example files are the published files; the reference archive is the pinned version."""
    pins = source["upstream"]
    result = {}
    for role, pin in pins["inputs"].items():
        original = upstream / pin["path"]
        copy = CASE / pin["example_copy"]
        blob = subprocess.check_output(["git", "hash-object", str(original)], text=True).strip()
        result[role] = (
            blob == pin["git_blob_sha1"]
            and original.read_bytes() == copy.read_bytes()
            and sha256(copy) == pin["sha256"]
        )
    for name, pin in pins["authors_darwin_core_tables"].items():
        blob = subprocess.check_output(["git", "hash-object", str(upstream / pin["path"])], text=True).strip()
        result[f"authors_{name}_table"] = blob == pin["git_blob_sha1"]
    result["published_archive"] = sha256(CASE / source["published_archive"]["path"]) == source["published_archive"]["sha256"]
    return result


def recount(events_csv, counts_csv, inserted):
    """Count cells of the original files without the Engine."""
    with events_csv.open(encoding="utf-8", newline="") as stream:
        events = list(csv.DictReader(stream))
    with counts_csv.open(encoding="utf-8", newline="") as stream:
        counts = list(csv.DictReader(stream))
    columns = [c for c in counts[0] if c.endswith("_count") and c != "total_count"]
    cells = [row[c] for row in counts for c in columns]
    values = [int(v) for v in cells if v != ""]
    dates = {e["event_id"] for e in events if e["census_date_start"] in inserted["dates"]}
    # Line numbers in file terms: the header is line 1, the first record line 2.
    return {
        "events": len(events),
        "count_records": len(counts),
        "count_columns": len(columns),
        "cells": len(cells),
        "empty_cells": cells.count(""),
        "recorded_cells": len(values),
        "zero_cells": values.count(0),
        "positive_cells": sum(v > 0 for v in values),
        "count_sum": sum(values),
        "total_count_matches_components": all(
            sum(int(row[c]) for c in columns if row[c] != "") == int(row["total_count"]) for row in counts
        ),
        "pup_empty_lines": [i + 2 for i, row in enumerate(counts) if row["pup_count"] == ""],
        "pup_zero_cells": sum(row["pup_count"] == "0" for row in counts),
        "pup_empty_count_ids": [row["count_id"] for row in counts if row["pup_count"] == ""],
        "inserted_zero_lines": [
            i + 2 for i, row in enumerate(counts)
            if row["event_id"] in dates and row["location"] == inserted["location"]
        ],
        "inserted_zero_pup_values": sorted({
            row["pup_count"] for row in counts if row["event_id"] in dates and row["location"] == inserted["location"]
        }),
    }


def read_archive(path):
    """Read every core and extension table of a Darwin Core Archive as declared in its meta.xml."""
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("meta.xml"))
        tables = {}
        for element in root.findall("d:core", DWC_TEXT) + root.findall("d:extension", DWC_TEXT):
            row_type = element.get("rowType").rsplit("/", 1)[1]
            delimiter = element.get("fieldsTerminatedBy").replace("\\t", "\t")
            enclosed = element.get("fieldsEnclosedBy", "")
            skip = int(element.get("ignoreHeaderLines", "0"))
            terms = {
                int(f.get("index")): f.get("term").removeprefix(DWC)
                for f in element.findall("d:field", DWC_TEXT)
            }
            text = archive.read(element.find("d:files/d:location", DWC_TEXT).text).decode("utf-8")
            reader = (
                csv.reader(io.StringIO(text), delimiter=delimiter, quotechar=enclosed)
                if enclosed else csv.reader(io.StringIO(text), delimiter=delimiter, quoting=csv.QUOTE_NONE)
            )
            rows = list(reader)[skip:]
            key = KEY_TERM[row_type]
            records = {}
            for row in rows:
                record = {term: row[index] for index, term in terms.items()}
                if record[key] in records:
                    raise ValueError(f"Repeated {key} in {path.name}: {record[key]}")
                records[record[key]] = record
            tables[row_type] = {"terms": sorted(set(terms.values())), "records": records}
        has_eml = "eml.xml" in archive.namelist()
    return tables, has_eml


def compare(reference, produced, additional_ids=None, not_mapped=NOT_MAPPED):
    """Compare every published term of every record; return differences per table and term."""
    report = {}
    for row_type, table in reference.items():
        ours = produced[row_type]
        ids, our_ids = set(table["records"]), set(ours["records"])
        terms = {}
        for term in table["terms"]:
            if term == KEY_TERM[row_type]:
                continue
            if term in not_mapped[row_type]:
                terms[term] = {"compared": False, "reason": not_mapped[row_type][term]}
                continue
            if term not in ours["terms"]:
                terms[term] = {"compared": True, "differences": len(ids), "reason": "term missing"}
                continue
            differ = [i for i in sorted(ids & our_ids) if table["records"][i][term] != ours["records"][i][term]]
            terms[term] = {"compared": True, "differences": len(differ), "first": differ[:3]}
        report[row_type] = {
            "published_records": len(ids),
            "produced_records": len(our_ids),
            "missing_records": sorted(ids - our_ids)[:10],
            "missing_record_count": len(ids - our_ids),
            "additional_record_count": len(our_ids - ids),
            "additional_records_expected": our_ids - ids == (additional_ids or {}).get(row_type, set()),
            "additional_terms": sorted(set(ours["terms"]) - set(table["terms"])),
            "terms": terms,
        }
    return report


def identical(report):
    return all(
        table["missing_record_count"] == 0
        and table["additional_records_expected"]
        and not table["additional_terms"]
        and all(t["differences"] == 0 for t in table["terms"].values() if t["compared"])
        for table in report.values()
    )


def read_archive_tables_from_upstream(upstream, source):
    """The authors' Darwin Core tables at the pinned commit, read like an archive without meta.xml."""
    tables = {}
    for row_type, name in (("Event", "event"), ("Occurrence", "occurrence")):
        path = upstream / source["upstream"]["authors_darwin_core_tables"][name]["path"]
        rows = list(csv.reader(path.open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
        header, body = rows[0], rows[1:]
        records = {}
        for row in body:
            record = dict(zip(header, row, strict=True))
            records[record[KEY_TERM[row_type]]] = record
        tables[row_type] = {"terms": header, "records": records}
    return tables


def identical_without_exclusions(report):
    """Every published term equals the authors' table; their extra working columns are ignored."""
    return all(
        table["missing_record_count"] == 0 and table["additional_record_count"] == 0
        and all(t.get("differences", 0) == 0 for t in table["terms"].values())
        for table in report.values()
    )


def field(run, key):
    return next(f for f in run["fields"] if f["key"] == key)


def run_and_export(project, sha):
    engine("select-rules", "--project", project, "--rules-sha256", sha)
    run_id = engine("run", "--project", project)["run_id"]
    shown = engine("show-run", "--project", project, "--run-id", run_id, "--limit", 1000)
    exported = engine("export-dwca", "--project", project, "--run-id", run_id)
    return run_id, shown, exported


def validations_revision():
    """The commit of this repository the case files come from, or None outside a Git checkout."""
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--upstream", type=Path, required=True, help="Checkout of us-amlr/cs-phoc at the pinned commit")
    parser.add_argument("--output", type=Path, required=True, help="New directory for the project and the report")
    parser.add_argument(
        "--engine-revision",
        help="Commit of the installed Engine, recorded in the report; default: the commit in ENGINE_REVISION",
    )
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error(f"Output already exists, refusing to overwrite: {output}")
    upstream = args.upstream.resolve()
    source = load(CASE / "source.json")
    assumptions = load(CASE / "assumptions.json")["assumptions"]
    inserted = next(a for a in assumptions if a["id"] == "inserted-zero-rows")
    kit = CASE / "example"
    checks = {}

    sources = check_sources(source, upstream)
    checks["example_files_are_the_published_files"] = all(sources.values())
    counted = recount(kit / "cs-phoc-events.csv", kit / "cs-phoc-counts.csv", inserted)
    published, _ = read_archive(CASE / source["published_archive"]["path"])
    upstream_tables = read_archive_tables_from_upstream(upstream, source)
    authors = compare(published, upstream_tables, not_mapped={"Event": {}, "Occurrence": {}})
    checks["published_archive_equals_upstream_tables"] = identical_without_exclusions(authors)

    # The project: the same steps the Workbench takes for "New project".
    project = output / "cs-phoc.fairmorph"
    engine("init-project", "--project", project, "--name", "CS-PHOC validation")
    rules = load(kit / "rules.json")
    for role in rules["resources"]:
        imported = engine("import-resource", "--project", project, "--source", kit / f"cs-phoc-{role}.csv", "--role", role)
        rules["resources"][role]["resource_id"] = imported["resource_id"]
    drafts = project / "configurations" / "drafts"
    write_json(drafts / "rules.json", rules)
    prepared = engine("register-rules", "--project", project, "--definition", drafts / "rules.json")["rules_sha256"]
    engine("select-rules", "--project", project, "--rules-sha256", prepared)

    # 1. Refused: nothing runs while pup_count is unanswered.
    try:
        engine("run", "--project", project)
        refused = None
    except EngineError as error:
        refused = {"code": error.code, "message": str(error)}
    checks["refused_without_answer"] = (
        refused is not None and refused["code"] == "approval_required" and PUP in refused["message"]
        and engine("list-runs", "--project", project)["runs"] == []
    )

    # 2. The documented answer.
    documented = engine(
        "revise-field", "--project", project, "--rules-sha256", prepared,
        "--definition", CASE / "answers/pup_count-documented.json",
    )["rules_sha256"]
    engine("confirm-rules", "--project", project, "--rules-sha256", documented, "--confirmed-by", TEST_IDENTITY)
    metadata = load(CASE / "dataset-metadata.json")
    write_json(drafts / "dataset-metadata.json", metadata)
    staged = engine("stage-dataset-metadata", "--project", project)["revision_sha256"]
    write_json(drafts / "dataset-metadata-approval.json", {
        "schema_version": "fairmorph.dataset-metadata-approval/1", "decision": "approve",
        "revision_sha256": staged, "confirmed_by": TEST_IDENTITY,
    })
    engine("approve-dataset-metadata", "--project", project)
    run_a, shown_a, export_a = run_and_export(project, documented)
    archive_a, eml_a = read_archive(Path(export_a["archive_path"]))
    comparison_a = compare(published, archive_a)
    category_missing = sum(
        f["missing"] for f in shown_a["fields"]
        if f["key"].startswith("counts/") and f["key"].endswith("_count") and f["key"] != "counts/total_count"
    )
    occurrences_a = archive_a["Occurrence"]["records"].values()
    status_a = next(d for d in export_a["derived_terms"] if d["term"] == "occurrenceStatus")
    checks["documented_answer_no_changes"] = shown_a["counts"] == {"changed": 0, "rejected": 0, "finding": 0}
    checks["documented_answer_keeps_empty_cells_missing"] = (
        category_missing == counted["empty_cells"]
        and field(shown_a, PUP)["missing"] == len(counted["pup_empty_lines"])
        and len(archive_a["Occurrence"]["records"]) == counted["recorded_cells"]
    )
    checks["zeros_kept_as_zero"] = sum(r["individualCount"] == "0" for r in occurrences_a) == counted["zero_cells"]
    checks["occurrence_status_from_zero_meaning"] = (
        status_a["absent"] == counted["zero_cells"] and status_a["present"] == counted["positive_cells"]
        and status_a["not_set"] == 0 and comparison_a["Occurrence"]["terms"]["occurrenceStatus"]["differences"] == 0
    )
    checks["archive_equals_published"] = identical(comparison_a)
    eml_text = zipfile.ZipFile(export_a["archive_path"]).read("eml.xml").decode("utf-8") if eml_a else ""
    checks["eml_names_run_and_answer"] = run_a in eml_text and field(shown_a, PUP)["revision"][:12] in eml_text

    # 3. The other answer: empty pup cells read as 0.
    alternative = engine(
        "revise-field", "--project", project, "--rules-sha256", documented,
        "--definition", CASE / "answers/pup_count-empty-as-zero.json",
    )["rules_sha256"]
    engine("confirm-rules", "--project", project, "--rules-sha256", alternative, "--confirmed-by", TEST_IDENTITY, "--field", PUP)
    run_b, shown_b, export_b = run_and_export(project, alternative)
    archive_b, _ = read_archive(Path(export_b["archive_path"]))
    converted_ids = {f"{count_id}-3-3" for count_id in counted["pup_empty_count_ids"]}
    comparison_b = compare(published, archive_b, additional_ids={"Occurrence": converted_ids})
    entries = shown_b["entries"]
    lines = sorted(e["source_row"] for e in entries)
    checks["other_answer_converts_exactly_the_empty_pup_cells"] = (
        shown_b["counts"] == {"changed": len(counted["pup_empty_lines"]), "rejected": 0, "finding": 0}
        and shown_b["entries_total"] == len(entries)
        and all(e["kind"] == "changed" and e["source_column"] == "pup_count" and e["before"] == {"type": "string", "value": ""}
            and e["after"] == {"type": "integer", "value": 0} for e in entries)
        and lines == counted["pup_empty_lines"]
    )
    checks["inserted_zero_rows_untouched"] = (
        len(counted["inserted_zero_lines"]) == 8 and counted["inserted_zero_pup_values"] == ["0"]
        and not set(lines) & set(counted["inserted_zero_lines"])
    )
    added = [archive_b["Occurrence"]["records"][i] for i in converted_ids]
    checks["other_archive_differs_only_by_the_converted_cells"] = identical(comparison_b) and all(
        r["individualCount"] == "0" and r["occurrenceStatus"] == "absent" and r["lifeStage"] == "pup" and r["sex"] == "indeterminate"
        for r in added
    )
    again = engine("show-run", "--project", project, "--run-id", run_a, "--limit", 0)
    listed = engine("list-runs", "--project", project)["runs"]
    checks["first_run_unchanged"] = (
        again["verified"] and again["counts"] == shown_a["counts"] and again["rules_sha256"] == documented
        and sorted(r["run_id"] for r in listed) == sorted([run_a, run_b])
    )

    report = {
        "status": "passed" if all(checks.values()) else "failed",
        "scientific_approval": False,
        "confirmed_by": TEST_IDENTITY,
        "engine": engine("handshake")["engine_version"],
        "engine_revision": args.engine_revision or (ROOT / "ENGINE_REVISION").read_text(encoding="utf-8").strip(),
        "validations_revision": validations_revision(),
        "upstream_commit": source["upstream"]["commit"],
        "published_archive": {k: source["published_archive"][k] for k in ("doi", "version", "sha256")},
        "checks": checks,
        "assumptions": [
            {"id": a["id"], "source": a["source"], "checks": {c: checks[c] for c in a["checks"]}} for a in assumptions
        ],
        "sources": sources,
        "recount": {k: v for k, v in counted.items() if not k.endswith(("_lines", "_ids"))}
        | {"pup_empty_cells": len(counted["pup_empty_lines"]), "inserted_zero_rows": len(counted["inserted_zero_lines"])},
        "refused": refused,
        "documented_answer": {
            "rules_sha256": documented, "run_id": run_a, "audit": shown_a["counts"],
            "pup_count": {k: field(shown_a, PUP)[k] for k in ("revision", "read", "missing", "valid")},
            "category_cells_missing": category_missing,
            "archive": {"tables": export_a["tables"], "occurrence_status": status_a, "comparison": comparison_a},
        },
        "other_answer": {
            "rules_sha256": alternative, "run_id": run_b, "audit": shown_b["counts"],
            "first_changed": entries[0] if entries else None,
            "archive": {"tables": export_b["tables"], "comparison": comparison_b},
        },
        "published_archive_vs_upstream_tables": authors,
    }
    write_json(output / "validation-report.json", report)
    print(json.dumps({"status": report["status"], "checks": checks}, indent=2))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
