# ADR-0003: Git-backed Wiki with SQLite as Live Authority

Date: 2026-11-28. Status: product direction accepted; implementation pending.

## Context

WeKnora Wiki provides database page revisions and rollback, not Git-backed knowledge-space versioning. PAIR KB needs persistent, portable Markdown knowledge snapshots, multi-page change review and agent proposals in addition to page revisions.

## Decision

- Keep SQLite Wiki pages and revisions as authoritative live knowledge. Add deterministic Markdown Vault projection, one managed local Git repository per Wiki-enabled KB by default (subject to security/retention policy).
- Snapshot coherent change batches through durable outbox, single-writer shared daemon, idempotent recovery and commit-to-revision/evidence mapping.
- Git history, diff, branches/proposals, review/merge, tags and controlled restore/import are product features. Proposal branches never directly mutate live knowledge. API acceptance creates new revisions and updates affected derived data.
- Git is not the backup or source of truth for raw documents, RAG, Neo4j or all runtime state. Full recovery requires coordinated backups and reconciliation.
- Remote sync is explicitly opt-in, authorized and scoped. Managed repository, historical objects and exports require security/retention policies; Git is not a file-level ACL system. Never publish knowledge to this project's public source repository by default.
- Use standard Git-compatible formats and test Obsidian compatibility; select Git library/tool and platform packaging after evaluation.

## Alternatives

A. Database-only revisions: simpler, but lacks whole-Wiki commits, portable history and knowledge review branches.
B. Git files as sole live authority: attractive for portable tools, but requires major rewrite of WeKnora database, concurrent operations, ACL and index lifecycle.
C. SQLite live authority + Git-backed projection and controlled import: selected. Maintains mature engine while adding workspace-level knowledge versioning.

## Consequences

Needs snapshot worker, stable export schema, history permissions, conflict handling, review/import, explicit consistency and backup rules, CLI/API/UI and real Git multi-client tests. Git commits are not cross-database transactions. See [Git-backed Wiki specification](../14-git-backed-wiki.md), [ADR-0001](0001-knowledge-only.md), [ADR-0002](0002-shared-daemon.md).
