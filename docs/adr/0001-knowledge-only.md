# ADR-0001: Knowledge-only WeKnora Core with Three First-class Engines

日期：2026-11-28；状态：产品方向已确定，技术可行性待 WP0 验证。

## Context

PAIR 已承担通用 Agent Runtime。完整 WeKnora 运行服务过于庞杂，但其文档处理、RAG、LLM Wiki、Neo4j/GraphRAG 是必要知识能力。Wiki Graph 与 Neo4j Entity Graph 不是同一个东西。用户明确要求同时保留三种知识引擎。

## Decision

- 使用 WeKnora Lite 作为验证基线，渐进建立独立 Knowledge-only Go Core；PAIR Native UI 和 Provider 直接访问知识服务。
- 本地优先 SQLite/FTS5/sqlite-vec/文件，Neo4j 是核心图谱存储，复杂解析按需 Worker；不默认运行 Redis、PostgreSQL、独立 WeKnora UI 或通用 Agent。
- RAG、Wiki、GraphRAG 三引擎共享原始来源及证据标识。Wiki 页面链接和实体关系保持语义区分。
- 新增跨文档 Canonical Entity、关系直接证据、Wiki/Entity/Evidence 视图联动和 Agent 写回；支持人工确认与知识生命周期。
- 本地、远程共享部署使用稳定 Provider。沿用 PAIR 的 Agent、模型、身份、权限和插件体系，不引入 DSH Runtime。

## Alternatives

A. 完整 WeKnora + API 封装：最快验证，但不能作为最终方案解决重复服务。
B. Lite → Knowledge-only Fork：优先选定，复用成熟知识引擎并逐步去耦。
C. 完全重写知识引擎：自由度高，但重复实现成本及风险高，暂不选择。

## Consequences

必须先验证 Lite 三引擎真实兼容性、SQLite migrations、APOC、任务恢复、模型接口与依赖图。新增跨数据库一致性、权限及 UI 工作。若 Lite 组合受限，保留产品目标并调整实现方式，不能静默裁掉 GraphRAG 或伪造已实现。

## v0.3 extension

[ADR-0002](0002-shared-daemon.md) extends this decision: PAIR Knowledge is the primary Cordis plugin, while the Core must be independently runnable and shared by authorized external agents. The model gateway is optional; the standalone Core owns model capability/configuration and supports independent providers. The three-engine requirements of this ADR are unchanged.

## v0.4 extension

[ADR-0003](0003-git-backed-wiki.md) adds local Git-backed Wiki snapshots and proposal history while preserving the SQLite live Wiki and three-engine architecture.
