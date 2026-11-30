"""Validate resolution and source-review records against a proposed Wiki build."""

import hashlib
import json


def read_report(path):
    contents = path.read_bytes()
    report = json.loads(contents.decode("utf-8"))
    if not isinstance(report, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return report, hashlib.sha256(contents).hexdigest()


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def gap_records(report, name):
    gaps = report.get("gaps")
    if not isinstance(gaps, list):
        raise ValueError(f"{name}: expected a gaps list")
    records = {}
    for gap in gaps:
        if not isinstance(gap, dict) or not has_text(gap.get("id")):
            raise ValueError(f"{name}: each gap needs an ID and a question")
        gap_id = gap["id"]
        if gap_id in records or not has_text(gap.get("question")):
            raise ValueError(f"{name}: each gap needs a unique ID and a question")
        records[gap_id] = gap
    return records


def validate_resolution(extraction, report, notes, issues):
    raised = gap_records(extraction, "extraction.json")
    resolved = gap_records(report, "resolution.json")
    if not has_text(report.get("summary")):
        raise ValueError("resolution.json: include a nonempty search summary")
    for gap_id, gap in raised.items():
        if gap_id not in resolved:
            raise ValueError(f"{gap_id}: extracted gap has no Resolver outcome")
        if gap["question"].strip() != resolved[gap_id]["question"].strip():
            raise ValueError(f"{gap_id}: keep the question from the extraction record")

    for gap_id, gap in resolved.items():
        if not has_text(gap.get("finding")):
            raise ValueError(f"{gap_id}: record the finding")
        status = gap.get("status")
        checked = gap.get("checked_sources")
        if not isinstance(checked, list) or not all(
            isinstance(note, str) and note in notes for note in checked
        ):
            raise ValueError(f"{gap_id}: list known source notes checked")
        evidence = gap.get("evidence")
        if not isinstance(evidence, list) or not all(isinstance(ref, str) for ref in evidence):
            raise ValueError(f"{gap_id}: expected a list of evidence references")
        for ref in evidence:
            note, _, anchor = ref.partition("#")
            if note not in checked or anchor not in notes[note]:
                raise ValueError(f"{gap_id}: unknown evidence from checked sources: {ref}")

        issue_entry = f"`{gap_id}`"
        if status == "resolved" and evidence:
            continue
        if status == "conflict" and len(set(evidence)) >= 2:
            if issue_entry not in issues:
                raise ValueError(f"{gap_id}: record the conflict in issues.md")
        elif status == "unresolvable" and has_text(gap.get("needed_source")):
            if issue_entry not in issues:
                raise ValueError(f"{gap_id}: record the missing evidence in issues.md")
        else:
            raise ValueError(f"{gap_id}: finish with sourced resolution, conflict or missing evidence")


def validate_analysis(plan, report):
    for field in ("manifest_sha256", "extraction_sha256", "resolution_sha256", "issues_sha256"):
        if report.get(field) != plan[field]:
            raise ValueError(f"analysis.json: stale or missing {field}")

    for category, records_name in (("sources", "anchors"), ("pages", "claims")):
        expected = plan[category]
        actual = report.get(category)
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            raise ValueError(f"analysis.json: {category} coverage does not match the review plan")
        for path, item in expected.items():
            reviewed = actual[path]
            if not isinstance(reviewed, dict) or reviewed.get("sha256") != item["sha256"]:
                raise ValueError(f"analysis.json: stale or missing review of {path}")
            records = reviewed.get(records_name)
            if not isinstance(records, dict) or records.keys() != set(item[records_name]):
                raise ValueError(f"analysis.json: incomplete {records_name} coverage in {path}")
            for key, record in records.items():
                if category == "sources":
                    valid = has_text(record)
                else:
                    valid = (
                        isinstance(record, dict)
                        and has_text(record.get("finding"))
                        and isinstance(record.get("evidence"), list)
                        and all(isinstance(ref, str) for ref in record["evidence"])
                        and set(record["evidence"]) == set(item["claims"][key])
                    )
                if not valid:
                    raise ValueError(f"analysis.json: incomplete source finding for {path}#{key}")
