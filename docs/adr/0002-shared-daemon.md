# ADR-0002: Independent Shared Knowledge Daemon and Cordis-first Product

Date: 2026-11-28. Status: product direction accepted; implementation and compatibility unverified.

## Context

PAIR Knowledge is the primary product and must ship as a native Cordis plugin. The same knowledge service must be usable locally by Codex, GitHub Copilot and other agents without PAIR running or installed. Existing three-engine and evidence requirements remain unchanged.

## Decision

- PAIR KB Core is an independent Go daemon with a stable versioned API, CLI and MCP bridge. One daemon per OS user, normalized Data Home and Profile; clients share existing assets.
- Cordis plugin is the primary host integration: full UI, native tools, project scope, citations, optional model gateway, service discovery and client grants.
- SDK/CLI/MCP all delegate to the same domain services, no duplicated databases or agent runtimes.
- Standalone provider configuration enables independent ingestion, search, Wiki and Graph. PAIR Gateway is optional, not a hard dependency.
- Keep one monorepo, release executable + plugin + SDK/UI + skill/integration templates. Independent enterprise deployment is a future compatible mode.
- Client shutdown releases leases; does not automatically terminate the daemon or other clients' jobs. Explicit administrative stop/upgrade is coordinated.
- Separate Profile and client authorization; no implicit cross-client full access.

## Alternatives rejected

- Embed core entirely in PAIR plugin: blocks independent use and ties data to host lifecycle.
- Launch a separate backend for each MCP client: duplicates indexes, models and jobs, risks storage conflict.
- Implement different knowledge engines per product: inconsistent behavior and maintenance overhead.

## Consequences

Needs secure discovery/handshake, platform process lifecycle, model capability routing, Profile and graph isolation, client grants, shared upgrades, real multi-client tests and compatibility protocol. PAIR UI design may proceed in parallel, but Core is independent from inception. This ADR extends [ADR-0001](0001-knowledge-only.md), which continues to govern knowledge engine reuse and required Neo4j capability.

## v0.4 extension

[ADR-0003](0003-git-backed-wiki.md) assigns Git snapshot and repository writes to the shared daemon, with one managed Vault per authorized Wiki-enabled KB, preserving client/host independence and Profile boundaries.
