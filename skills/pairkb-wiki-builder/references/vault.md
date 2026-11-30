# Local vault contract

## Commands and files

Use Python 3.9+ and Git. Run the script from the skill directory by absolute path, substituting the vault path and original.

```text
python3 <skill-dir>/scripts/pairkb.py --version
python3 <skill-dir>/scripts/pairkb.py init <vault>
python3 <skill-dir>/scripts/pairkb.py register <vault> <original> --source-id sensor-a-spec --title "Sensor A specification" --revision B
python3 <skill-dir>/scripts/pairkb.py lint <vault>
python3 <skill-dir>/scripts/pairkb.py publish <vault> --build <build-id>
```

| Path | Purpose |
|---|---|
| `manifest.json` | Logical sources, immutable versions, readiness and current version |
| `index.md` | Navigation and links to every current source note and published topic |
| `sources/<source-id>/<sha256>.md` | Version-specific evidence with headings and excerpts |
| `entities/`, `concepts/`, `synthesis/`, `comparisons/` | Knowledge pages with stable lowercase hyphenated slugs |
| `issues.md` | Incomplete inputs, unresolved conflicts, ambiguous aliases and reviewed-page proposals |
| `.pairkb/raw/<source-id>/<sha256>/original<ext>` | Managed original snapshots, ignored by Git |
| `.pairkb/reviews/<build-id>/` | Local extraction, resolution and analysis records described in [review.md](review.md), ignored by Git |
| `.pairkb/` | Local working files and build lock, ignored by Git |

Use one writer per vault. After init, acquire a lock by creating the directory `.pairkb/build.lock` exclusively. Before using an existing unlocked vault, inspect the Git status. If a prior batch was interrupted, verify and resume it, or leave unrelated edits for their owner. Release the lock that you acquired on exit. Keep unpublished work visible in Git status.

## Source manifest

Registration records original name, path, revision and status `pending`, and returns its full hash. While assigning IDs, check the existing manifest for duplicate copies of the same document. Dates in revision labels are permitted when they come from the source. Preserve the user-visible revision label alongside the precise hash. Never rewrite an existing snapshot or version note. Append verified evidence starting at a new anchor heading. Preserve the content, identity, and locators of published original versions and their evidence notes. For completed processing, edit the version record:

- Set `status` to `ready` when the evidence note is usable. Set `current_version` to its hash when confirmed to be the applicable revision. Keep historical versions and their notes.
- For a usable subset, set `status` to `ready` and add an `issue` string describing gaps. Add the same coverage limitation to `issues.md`. Limit claims to inspected material.
- For an unusable version, set `status` to `blocked` with an `issue` and list it in `issues.md`. Keep the prior ready current revision, or use `null` if none is ready. Avoid promoting an older source as current if no readiness or precedence can be established. Disclose any newer blocked revision.
- A duplicate register operation returns the previous record unchanged. If the only input change is a byte-identical repeated import, report it without creating another snapshot, note, or Git revision.

## Evidence note and claims

Include an original link in the evidence note. Use one stable heading per evidence item. Use a Markdown-safe link relative to the note. A PDF link may append `#page=N`; write the physical page in the locator too. Distinguish it from printed page labels when useful.

```markdown
# Sensor A specification, revision B

[Original](../../.pairkb/raw/sensor-a-spec/HASH/original.pdf#page=4)

### ev-air-gap

- Locator: PDF physical page 4, §3.2, Table 2, operating air gap
- Excerpt: Air gap 0.60–0.90 mm at 23 °C for Sensor A.
```

Use actual text in place of the example and the full hash in place of `HASH`. Use a quote when appropriate or a faithful short paraphrase with a `Paraphrase` label. Format locators such as `PDF physical pages 4–5, Table 2, rows A–B`, `Sheet “Limits”, cells B3:D5`, `§4.2, REQ-017`, or `lines 42–46`. Never manufacture a locator. Cite relevant image/diagram content only after inspecting it.

In topic pages and `index.md`, keep each substantive claim in a single bullet with one of these exact prefixes and add inline links to evidence headings:

```markdown
- [事实] Sensor A allows 0.60–0.90 mm at 23 °C. [Spec B, Table 2](../sources/sensor-a-spec/HASH.md#ev-air-gap)
- [推断] Recheck mounting stack-up when the tolerance approaches the air gap limit. [Spec B, §3.2](../sources/sensor-a-spec/HASH.md#ev-air-gap)
```

Use `[历史]` for assertions scoped to an earlier version, with the version and applicability in the text. Use `[冲突]` with separate links to at least two evidence items and describe disagreement and applicability. For unresolved gaps, add a question or action to `issues.md`. Use navigation links in the index, and cross-link related topic pages where helpful. Add `<!-- pairkb:reviewed -->` to human-approved pages and record the rationale for proposed changes in `issues.md`.

## Finish and recover

- Use plain lint for structural diagnosis. To publish a build, run lint with its build ID. It also checks that current Resolver and Analyzer records cover the proposed changes. Verify meaning, exact locators, parse coverage and applicability by reading the originals during the separate Analyzer pass.
- Leave a build in progress if a blocking error remains. After lint and source checks pass, stage the managed Wiki files, `manifest.json` and `.gitignore`. Run `publish` with the build ID. It checks the review records and staged file contents, then commits that exact tree to the local branch. It uses the configured Git identity or `PairKB <pairkb@localhost>` when no identity is configured. It records the build ID in the commit. Re-running a just-completed build with unchanged managed files returns its existing commit. Keep the previous commit and source snapshots available for audit. Inspect a historical commit via `git show`. If the user requests changing current content to a prior version, restore it as a new change after checking references, without rewriting history.
- For a vault backup, preserve the versioned Wiki, private raw snapshots, and any review records needed for audit together. Keep access scoped to approved readers. Restore both inputs before validating citations on another host.
