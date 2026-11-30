"""Validate resolution and source-review records against a proposed Wiki build."""

import json


def read_report(path):
    report = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(report, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return report


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_resolution(report, notes, issues):
    if not has_text(report.get("summary")) or not isinstance(report.get("gaps"), list):
        raise ValueError("resolution.json: include a search summary and a gaps list")

    seen = set()
    for gap in report["gaps"]:
        if not isinstance(gap, dict):
            raise ValueError("resolution.json: each gap must be an object")
        gap_id = gap.get("id")
        if not has_text(gap_id) or gap_id in seen:
            raise ValueError("resolution.json: each gap needs a unique ID")
        seen.add(gap_id)
        if not all(has_text(gap.get(field)) for field in ("question", "finding")):
            raise ValueError(f"{gap_id}: record the question and finding")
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
    for field in ("manifest_sha256", "resolution_sha256"):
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
