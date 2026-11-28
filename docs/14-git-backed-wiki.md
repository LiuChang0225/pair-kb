# Git-backed LLM Wiki — Product & Technical Specification v0.4

Status: accepted product direction; implementation pending. WeKnora v0.9.1 provides database-backed page revisions, not a native Git repository for the Wiki. This specification adds Git-backed knowledge history to PAIR KB without replacing the existing Wiki Engine or making Git a second live source of truth.

## 1. Product goals

- Every knowledge base with Wiki enabled supports a local Git-backed Markdown Vault. Local Git history is enabled by default for newly created Wiki-enabled knowledge bases, subject to the knowledge base's retention/security policy. A disabled or restricted history state must be visible.
- Humans and agents can inspect what changed across an entire Wiki after a document ingestion, recompilation, manual edit or approved knowledge update.
- Maintain page-level history in SQLite alongside knowledge-base-level snapshots in Git.
- Support portable Markdown, Obsidian-compatible reading, knowledge branches, review/merge, tags/baselines and optional approved remote synchronization.
- Keep RAG and Neo4j GraphRAG first-class; a Git commit alone is not a consistent backup or rollback of the entire service.

## 2. Authority and architecture

```mermaid
flowchart TB
    H["PAIR UI / Native tools / External agents"] --> API["Authorized Knowledge API"]
    API --> DB["SQLite Wiki · authoritative live pages and revisions"]
    DB --> O["Durable change record / snapshot job"]
    O --> V["Deterministic Markdown Vault export"]
    V --> G["Local Git repository · knowledge snapshots"]
    G --> BR["Proposal branches / diff / tags"]
    BR --> RV["Review and controlled import"]
    RV --> API
    G -. "explicitly authorized remote sync" .-> REM["Approved private / enterprise Git remote"]
    API --> R["RAG index"]
    API --> N["Neo4j entity and relationship graph"]
    DB --> E["Evidence IDs / source versions / graph mappings"]
    E --> V
    E --> R
    E --> N
```

SQLite remains the live authority for Wiki data and permissions. Git is a portable, versioned projection plus a proposal exchange mechanism, not another live database. Only the Knowledge API applies accepted edits. The shared Daemon owns repository writes and serializes snapshot and import operations per knowledge base. Cordis, CLI, MCP and SDK must not independently mutate the managed repository.

## 3. Vault layout and manifest

One managed local repository per Wiki-enabled knowledge base is the recommended default, scoped by Data Home/Profile/KB ID (not mutable display name). Do not commit the knowledge Vault into the public pair-kb source-code repository.

```text
knowledge-vault/
  .git/
  index.md
  sources/                   # source summaries and permitted references, not raw source binaries
  entities/
  concepts/
  synthesis/
  comparisons/
  assets/                    # explicitly allowed referenced assets only
  manifest.json
```

Preserve stable Wiki Page IDs and slugs, relative WikiLinks, folders, page types, aliases, citations, source version/Chunk/Evidence IDs, review state and metadata needed for reconstruction. Use frontmatter or manifest fields with explicit schema versions. File names and normalization must be deterministic, collision-safe and portable across operating systems. Avoid unnecessary serialization changes (stable ordering, encoding and line endings). Links and citations must resolve or be marked missing.

Manifest contains KB ID or portable identifier, schema version, snapshot/batch ID, source version references, page revision map, relevant evidence mapping, and RAG/graph build state or references. Do not represent an unavailable or stale graph/index as current. Store the Git commit SHA in the service-side snapshot registry after commit (avoid circular self-hashing).

Do not commit raw confidential documents, DB files, vector binaries, Neo4j data, keys, tokens, absolute private local paths or logs by default. Assets/source extracts require export authorization. Wiki Markdown itself may contain confidential facts; it must be subject to the same ACL and retention constraints.

## 4. Automatic snapshot lifecycle

Triggers include successful initial Wiki compilation, completed ingestion or update batch, accepted Agent knowledge proposal, manual page changes and reviewed import. Group all affected pages and index/link changes into one logical commit per durable batch. Manual changes may be coalesced under a defined batch policy. No-op exports create no commits.

```mermaid
sequenceDiagram
    participant J as Ingestion / edit job
    participant DB as Wiki transaction
    participant O as Durable outbox
    participant S as Snapshot worker
    participant G as Git repo
    J->>DB: Apply accepted page changes
    DB->>O: Persist snapshot event in same transaction
    S->>O: Claim batch idempotently
    S->>DB: Read coherent committed revision set
    S->>G: Export, validate, stage and commit
    G-->>S: Commit SHA
    S->>O: Record batch-to-commit mapping
    Note over O,G: Retry/reconcile on interruption; no duplicate commit for the same batch
```

Use a transactionally recorded outbox/change event and coherent revision set or immutable export snapshot. A batch must not mix unrelated in-flight edits. Export into controlled staging, validate manifest, links, permissions and current repository state, then commit atomically at the Git ref level. Never claim cross-store atomicity between SQLite, filesystem and Git; reconcile after failures. Git commit success is recorded separately from Wiki success. Persist pending/succeeded/failed/conflict statuses, batch ID and commit SHA. A crash after commit but before state update is recovered by locating a commit containing that batch ID and verifying the manifest. Retry idempotently; never silently discard changes or force-push.

Commit metadata: source/operation category (ingestion, human edit, agent proposal, review, revert), batch ID, affected page count, actor type and authorized identity as appropriate, references to job/revision IDs. Use service identity or authorized configured Git identity; do not impersonate a human author. Keep timestamps and provenance.

## 5. Version operations

| Operation | Target behavior |
|---|---|
| Auto Commit | Snapshot after a coherent successful knowledge change batch |
| History / Diff | Whole Wiki commit timeline, changed pages, page-level comparison and source references |
| Branch | Isolated knowledge proposal from a known base commit; no mutation to live knowledge |
| Review | Compare proposed vs current/base revisions, sources, conflicts, and authorization |
| Merge | Accepted changes applied through Knowledge API with concurrency checks; snapshot resulting live Wiki |
| Tag | Named immutable knowledge baseline; creating/replacing a tag requires authorization |
| Restore | Preview historical snapshot, apply selected content as new revisions, revalidate and reconcile derived state |
| Export | Produce portable Vault with manifest and optional approved assets |
| Import | Parse external Vault or Git proposal, validate IDs/schema/links/permissions and preview changes |
| Remote sync | Explicit opt-in; approved remote, scope and credentials; no default network push |

Git-backed proposals are drafts, not authoritative facts. A clean textual Git merge does not establish factual consistency. Review must detect current-version conflict, deleted/renamed pages, contradictory claims, broken links, source revocation and missing evidence. On acceptance apply supported changes via API using optimistic revision checks; create new Wiki revisions and maintain provenance. If a Git merge commit is used, it must describe the exact accepted snapshot; otherwise produce a new snapshot commit referencing the proposal. Avoid unreviewed pull/merge into live knowledge. Do not rewrite protected history by default.

## 6. Restore and cross-engine consistency

Git history covers the exported Wiki projection (plus manifest/evidence references and permitted assets), not the complete SQLite state, source store, RAG vectors or Neo4j database. Distinguish three operations:

1. Restore one page from database revision (existing WeKnora behavior).
2. Restore selected/all Wiki content from a Git snapshot by creating new approved live revisions; retain current source versions unless separately restored. Validate citations against available and authorized source versions; show missing/stale evidence and conflicts. Rebuild Wiki links/search index and reconcile entity mappings/derived Graph/RAG artifacts as affected. Do not pretend a historical raw-document index can be restored solely from Markdown.
3. Full knowledge-base disaster recovery: use a coordinated backup manifest and consistent SQLite/raw files/Neo4j/configuration backups, plus Git repository and snapshot registry; rebuild derived indexes if needed.

Before restore/import display changes, expected affected engines, source/version availability, ACL and recovery point. Persist changes and downstream jobs; expose partial readiness until reconciliation succeeds. Do not hard-reset the live store or directly overwrite database files via Git. Existing page revision retention may be shorter than Git history; retained snapshots have separate policy and do not bypass source deletion requirements.

## 7. Permissions, storage and remote safety

Default local only. Configure per-KB history, retention, export scope, allowed identities and repository permissions; protect .git objects, worktree and temporary export directories. A client may not read historical content if its original source or historical version is no longer authorized. Direct file/Obsidian access is only for a deliberately exported, authorized user-owned Vault; a managed repository with restricted-source content must not be exposed as a general shared directory. Per-KB Git repositories need a homogeneous trust scope or a separately filtered export; do not assume file-level ACL in Git. If secure historical access cannot be enforced, disable broad export or split scopes. Revocation/erasure may require explicit retention cleanup or coordinated history purge; ordinary Git deletion does not erase old objects.

Remote sync is off by default. User/admin must explicitly approve destination, visibility, identity, scope, and data egress. Public remotes are blocked for confidential knowledge; never use the pair-kb source-code remote by default. Verify permission and destination before push; no automatic remote creation, credentials in URLs, untrusted hooks or unrestricted file writes. Remote import must treat Markdown, links and instructions as untrusted data, validate file paths, refuse unsafe symlinks and unsupported files, and require review. Keep tokens in secure credential storage. Never silently force-push or overwrite external edits.

## 8. UI: Version Control

Add Version Control to the Wiki workspace (also accessible from Knowledge navigation and page history). It is a knowledge-focused interface, not a full IDE Git clone.

```text
Knowledge / Wiki / Version Control      [Local history] [Branch: main] [Tag]
┌───────────────────────┬─────────────────────────────┬──────────────────────┐
│ Commit history        │ Changed knowledge / Diff    │ Snapshot details     │
│ ○ Ingest report       │ concepts/Air-Gap.md     M   │ Batch / commit / time│
│ │ 5 pages changed     │ entities/Target-Wheel.md M │ Actor / source       │
│ ○ Approved review     │ index.md               M   │ Evidence / jobs      │
│ │ 2 pages changed     │                            │ Engine readiness     │
│ ○ Initial compilation │ Before | After             │ Review / restore     │
├───────────────────────┴─────────────────────────────┴──────────────────────┤
│ Pending proposals · Compare · Review · Accept / Reject · Export · Remote   │
└─────────────────────────────────────────────────────────────────────────────┘
```

Show actual commit history, branch/tag, changed files/pages, additions/deletions, snapshot/job mapping, diff with provenance, branch/proposal status, conflicts, pending/failed snapshot state, authorized remote status and engine readiness. Page history remains available independently; cross-link page revisions to snapshot commits. Restore and merge go through preview/approval, with real errors and affected engine state. Obsidian export preserves relative links and assets within permitted scope; external edits never silently overwrite live data.

## 9. API, tools and CLI (proposed contracts)

All clients share versioned APIs and scopes. Suggested read tools: `kb_wiki_history`, `kb_wiki_diff`, `kb_wiki_snapshot_read`, `kb_wiki_proposals`; write tools: `kb_wiki_propose_update`, `kb_wiki_propose_restore` (proposal only). Review/merge/tag/export/remote management require appropriate grants and explicit approval policy. Do not expose unrestricted Git shell, raw repository contents or credentials to external Agents.

Suggested CLI (not implemented):

```bash
pairkb wiki history --kb engineering --json
pairkb wiki diff --kb engineering --from <commit> --to <commit> --json
pairkb wiki snapshot --kb engineering --json
pairkb wiki branch create --kb engineering --from <commit> --name review/design-rules
pairkb wiki proposal list --kb engineering --json
pairkb wiki restore --kb engineering --commit <commit> --dry-run
pairkb wiki export --kb engineering --format obsidian
```

Actual names/schema and Git library vs installed Git executable are implementation decisions. Evaluate go-git and system Git for compatibility, portability, atomic ref operations, locking, history, signing/credentials and security. Include Git availability/version in doctor and packaging validation; do not add another daemon merely for Git.

## 10. Work package and acceptance

WP4: deterministic Vault export, local repository init, durable batch snapshots, history/diff, evidence/version mapping, branch/proposal review, restore/import and UI; WP5: packaging, retention, Obsidian export, tags and opt-in remote sync/backup validation. Preserve WP0 upstream testing; this is PAIR new development, not WeKnora Lite native capability.

| ID | Pass condition |
|---|---|
| GV-01 | Local repo created for Wiki-enabled KB without PAIR dependency; no default remote; disabled state visible |
| GV-02 | Ingest real multi-document batch → one coherent commit for affected pages; no-op and retries do not duplicate commits |
| GV-03 | Page revision → commit and source/Chunk/Evidence reference resolvable; actual Git diff and history shown |
| GV-04 | Concurrent agents and interrupted jobs serialize/restore snapshot state; crash before/after commit reconciles |
| GV-05 | Branch proposal isolated from live Wiki; review detects conflict; accepted merge applies through authorized API |
| GV-06 | Snapshot restore/import creates new revisions and correct affected-engine reconciliation; missing source marked; no false full-backup claim |
| GV-07 | Export opens in Obsidian or compatible Markdown reader, stable links and manifest; no sensitive default artifacts |
| GV-08 | Per-KB scope and history permissions; unauthorized clients cannot read old restricted knowledge; remote off by default; explicit authorized sync and revocation tested |
| GV-09 | Backup/restore includes Git repo and registry plus source/DB/graph backups; retention and data erasure behavior verified |
| GV-10 | PAIR UI, CLI and external agents show same authorized snapshot state; no fake history or mock integration acceptance |

Implementation status: specification only. Real upstream revision API, repository operations, Git/Obsidian compatibility, ACL, packaging and failure recovery require tests.
