#!/usr/bin/env python3
"""External CS-PHOC validation runner; never placed inside a FAIRmorph project.

Requires the pinned FAIRmorph Engine and Polars. The rule file defines 23
fields: descriptions are AI-assisted, data types, missing values and the
meaning of zero follow the CS-PHOC data README. The runner checks that the
Engine refuses the RUN until the fields are confirmed, then confirms the rule
file as a whole under an automated test identity. This is a test confirmation,
not a scientific approval: it lets the Engine apply the field definitions to the
real data so that typed reading and the field audit are checked.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path

import polars as pl
from fairmorph_engine.core.project import initialize_project, import_resource, register_package
from fairmorph_engine.core.pipeline_run import register_pipeline
from fairmorph_engine.core.project_execution import select_project_rules, execute_project_run
from fairmorph_engine.core.rules import ApprovalRequired, approval_status, confirm
from fairmorph_engine.core.export import verify_project

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "cs-phoc"
# An automated test identity, not a person: the confirmation is not a scientific approval.
CATEGORIES = [
    "ad_female_count", "ad_male_count", "ad_unk_count", "juv_female_count", "juv_male_count",
    "juv_unk_count", "pup_count", "unk_female_count", "unk_male_count", "unk_unk_count",
]
CONFIRMED_BY = "fairmorph-validations (automated test confirmation, not a scientific approval)"


def main():
    parser = argparse.ArgumentParser(description="Validate pinned CS-PHOC sources with FAIRmorph Engine")
    parser.add_argument("--upstream", type=Path, required=True, help="Pinned us-amlr/cs-phoc checkout")
    parser.add_argument("--project", type=Path, required=True, help="Nonexistent FAIRmorph project directory")
    args = parser.parse_args()
    project = args.project.resolve()
    if project.exists() or project.is_symlink():
        parser.error(f"Project already exists, refusing to overwrite: {project}")

    baseline = json.loads((REFERENCE / "validation/source-baseline.json").read_text(encoding="utf-8"))
    source_files = {
        "events": "data/manuscript/cs-phoc-events.csv",
        "counts": "data/manuscript/cs-phoc-counts.csv",
    }
    expected_blobs = {item["path"]: item["git_blob_sha1"] for item in baseline["source_files"]}
    sources = {}
    for role, relative in source_files.items():
        source = args.upstream.resolve() / relative
        if not source.is_file() or source.is_symlink():
            parser.error(f"Missing regular upstream source: {source}")
        actual = subprocess.check_output(["git", "hash-object", str(source)], text=True).strip()
        if actual != expected_blobs[relative]:
            raise ValueError(f"Upstream source identity mismatch: {relative} ({actual})")
        sources[role] = source

    initialize_project(project, "CS-PHOC reference")
    imported = {role: import_resource(project, source, role) for role, source in sources.items()}
    virtual = register_package(project, "cs-phoc-manuscript-sources", imported)

    drafts = project / "configurations/drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    template = json.loads(
        (REFERENCE / "configurations/drafts/rules-technical.json").read_text(encoding="utf-8")
    )
    for role, item in imported.items():
        template["resources"][role]["resource_id"] = item["resource_id"]
    (drafts / "rules-technical.json").write_text(
        json.dumps(template, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    shutil.copyfile(REFERENCE / "configurations/drafts/dataset-metadata.json", drafts / "dataset-metadata.json")
    sha = register_pipeline(project, template)["rules_sha256"]
    suggested = [f for f in template["fields"] if f["fairmorph"].get("suggestion", {}).get("origin") == "ai_assistance"]
    assert len(template["fields"]) == len(suggested) == 23, "Expected 23 AI-assisted field definitions"
    assert all(f["fairmorph"]["status"] == "defined" for f in suggested), "Expected 23 defined fields"
    select_project_rules(project, sha)
    # Nothing runs before a confirmation (spec 5.3 (4)).
    try:
        execute_project_run(project)
    except ApprovalRequired as refused:
        assert "rule set" in str(refused) and "counts/pup_count" in str(refused), refused
    else:
        raise AssertionError("The Engine ran an unconfirmed rule file")
    assert not (project / "runs").exists() or not any(
        p for p in (project / "runs").iterdir() if not p.name.startswith(".")
    ), "A refused RUN must not publish anything"
    approval = confirm(project, sha, CONFIRMED_BY)
    assert approval["rule_set"]["confirmation"]["confirmed_by"] == CONFIRMED_BY, approval["rule_set"]
    assert all(f["confirmation"]["confirmed_by"] == CONFIRMED_BY for f in approval["fields"])
    run = execute_project_run(project)
    verification = verify_project(project)

    output = project / "runs" / run["run_id"] / "outputs/counts_with_events.parquet"
    table = pl.read_parquet(output)
    # The confirmed integer fields are read as integers by the Engine.
    assert table["count_value"].dtype == pl.Int64, table["count_value"].dtype
    count_values = table["count_value"]
    checks = baseline["checks"]
    observed = {
        "long_rows": table.height,
        "explicit_zero_values": int((count_values == 0).sum()),
        "count_sum": int(count_values.sum()),
        "unique_count_ids": table["count_id"].n_unique(),
        "unique_joined_event_ids": table["event_id"].n_unique(),
        "null_count_values": count_values.null_count(),
    }
    assert observed["long_rows"] == checks["nonempty_count_cells"], observed
    assert observed["explicit_zero_values"] == checks["explicit_zero_count_cells"], observed
    assert observed["count_sum"] == checks["source_total_count_sum"], observed
    assert observed["unique_count_ids"] == baseline["source_files"][1]["unique_count_ids"], observed
    assert observed["unique_joined_event_ids"] <= baseline["source_files"][0]["unique_event_ids"], observed
    assert observed["null_count_values"] == 0, observed
    assert verification["status"] == "verified", verification
    assert verification["completed_runs"] == 1, verification
    assert verification["source_objects"] == 2, verification
    assert len(virtual["resources"]) == 2
    summary = json.loads((project / "runs" / run["run_id"] / "audit/summary.json").read_text(encoding="utf-8"))
    fields = {f["key"]: f for f in summary["fields"]}
    assert len(fields) == 23 and all(f["confirmed"] for f in fields.values()), summary["fields"]
    assert approval_status(project, sha)["fields"] == approval["fields"]
    # Every original cell matches its documented type; nothing is changed, rejected or out of limits.
    assert summary["counts"] == {"changed": 0, "rejected": 0, "finding": 0}, summary["counts"]
    assert all(f["read"] == f["missing"] + f["valid"] for f in fields.values())
    category_missing = sum(fields[f"counts/{c}"]["missing"] for c in CATEGORIES)
    assert category_missing == checks["empty_count_cells"], category_missing
    assert fields["counts/pup_count"]["missing"] == 200, fields["counts/pup_count"]
    assert fields["counts/total_count"]["missing"] == 0, fields["counts/total_count"]

    evidence = {
        "phase": "A",
        "status": "passed",
        "scientific_approval": False,
        "upstream_commit": baseline["upstream_commit"],
        "source_sha256": {role: item["sha256"] for role, item in imported.items()},
        "source_resource_ids": {role: item["resource_id"] for role, item in imported.items()},
        "package_id": virtual["package_id"],
        "rules_sha256": sha,
        "defined_fields": len(suggested),
        "test_confirmed_fields": len(approval["fields"]),
        "field_confirmation": CONFIRMED_BY,
        "audit_counts": summary["counts"],
        "missing_category_cells": category_missing,
        "run_id": run["run_id"],
        **observed,
        "verified": verification["status"],
    }
    (project / "validation").mkdir()
    shutil.copyfile(REFERENCE / "validation/source-baseline.json", project / "validation/source-baseline.json")
    (project / "validation/phase-a-result.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    evidence_dir = ROOT / "artifacts"
    evidence_dir.mkdir(exist_ok=True)
    (evidence_dir / "phase-a-result.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
