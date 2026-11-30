# Resolve gaps and check original sources

Use a unique lowercase build ID such as `review-drive-a-02`. Put the three JSON records in `.pairkb/reviews/<build-id>/`. Keep them local. Include publishable conflict and coverage summaries in `issues.md`. Reuse the saved records to resume an interrupted build after checking that their input still applies.

## Extraction handoff

Write `extraction.json` before running the Resolver. Include each material gap from extraction or an affected prior issue. Preserve the ID and wording through resolution. Use an empty list if extraction found no material gaps.

```json
{
  "gaps": [
    {
      "id": "gap-operating-temperature",
      "question": "Does the 23 °C air-gap limit apply at the elevated test temperature?"
    }
  ]
}
```

For an in-progress batch from an earlier version, reconstruct its extraction record from the input and any unresolved issues, recheck the Resolver outcomes, then regenerate the plan and finalize the analysis. Published vaults remain readable.

## Resolver

Read the proposed source notes and affected issues before writing a final topic page. For each material gap, start with the existing Wiki, then check relevant sources, alternate terminology, revisions, and primary records. An extraction conflict may reflect two parameters, different units, a different test condition, or a superseding approved revision. Record the reasoning and the evidence for deciding which case applies.

Write `resolution.json` with a nonempty `summary` of the search and a `gaps` list. Include all extracted gap IDs and questions, and add any new gaps found in this pass. Use full relative paths and hashes in real records.

```json
{
  "summary": "Compared the approved Sensor A specification and test report for REQ-17.",
  "gaps": [
    {
      "id": "gap-operating-temperature",
      "question": "Does the 23 °C air-gap limit apply at the elevated test temperature?",
      "status": "unresolvable",
      "checked_sources": ["sources/sensor-a-spec/HASH.md"],
      "finding": "REQ-17 gives limits at 23 °C. The temperature applicability table was not supplied.",
      "evidence": ["sources/sensor-a-spec/HASH.md#ev-air-gap"],
      "needed_source": "Approved operating-temperature applicability table for Sensor A"
    }
  ]
}
```

Use `resolved` with at least one evidence reference, `conflict` with at least two distinct evidence references, or `unresolvable` with a concrete needed source or approval. Link evidence from the versioned notes you checked. If there are no relevant readable notes, describe the inventory/search and the missing source in the finding. In `issues.md`, keep conflicts and unresolvable gaps with their IDs in backticks, scope, and outstanding evidence. Carry forward unrelated open issues.

## Analyzer

Do this pass after the Resolver. Reopen each changed source snapshot independently of the initial extraction. Verify all affected anchors, and check the originals cited by proposed claims. Treat the evidence note as a lead. For each finding, record the observed native locator, what the source supports under which conditions, and any correction made. When reviewing a synthesis or conflict, open all cited originals. For an inference, confirm that its premises are sourced and that the conclusion is explicitly labeled as inference.

After organizing the verified Wiki, recheck any changed meaning, scope, value, or citation. Generate the final review plan from the proposed files, including the manifests and notes in the current Git worktree.

```text
python3 <skill-dir>/scripts/pairkb.py review-plan <vault> --build <build-id>
python3 <skill-dir>/scripts/pairkb.py lint <vault> --build <build-id>
python3 <skill-dir>/scripts/pairkb.py publish <vault> --build <build-id>
```

The plan lists changed or activated source notes, Resolver citations, and claims on modified pages or pages that cite changed notes. It reports the expected hashes and the snapshot path for each source. Use it to finalize `analysis.json`. Fill the findings from the actual review. Replace the placeholders, preserve the exact hashes and keys, and use relative evidence references from the plan.

```json
{
  "manifest_sha256": "MANIFEST_HASH",
  "issues_sha256": "ISSUES_HASH",
  "extraction_sha256": "EXTRACTION_HASH",
  "resolution_sha256": "RESOLUTION_HASH",
  "sources": {
    "sources/sensor-a-spec/HASH.md": {
      "sha256": "NOTE_HASH",
      "anchors": {
        "ev-air-gap": "PDF physical page 4, Table 2, REQ-17. Checked 0.60–0.90 mm and restriction to operation at 23 °C."
      }
    }
  },
  "pages": {
    "concepts/operating-gap.md": {
      "sha256": "PAGE_HASH",
      "claims": {
        "3": {
          "evidence": ["sources/sensor-a-spec/HASH.md#ev-air-gap"],
          "finding": "The claim retains both limits, the mm unit, the operating condition, and the 23 °C scope."
        }
      }
    }
  }
}
```

Run `lint --build` after final edits. Stage the managed files and use `publish` for the final check and commit. You can also run `lint --build <build-id> --staged` to diagnose staged changes. The gate checks structural integrity, review coverage, evidence references, and superseded review records. The recorded original-source verification provides the factual check. If the manifest, issues, source notes, claim pages, or extraction and resolution records change, rerun the plan and check the affected records. Keep separate source limitations and missing inputs visible in the final Wiki.
