# PAIR Knowledge (pairkb)

> One Knowledge Space for Humans and Agents.

PAIR Harness 的原生知识基础设施。基于 WeKnora Lite 的知识处理能力，融合 RAG、LLM Wiki、Neo4j Knowledge Graph / GraphRAG，为人类与 PAIR Agent 提供统一、可追溯、持续成长的知识空间。

**状态：产品与技术需求基线 v0.2（2026-11-28），尚未实现或完成部署测试。**

## 产品目标

- 一次摄入原始资料，生成三种知识表达：原文检索索引、跨文档 Wiki、实体关系图谱。
- 保留 WeKnora 的知识引擎，去除重复的通用 Agent Runtime、Chat、Session、Skill、Sandbox、浏览器及独立应用界面。
- PAIR Agent 直接调用知识工具；PAIR 原生 UI 支持 Library、Wiki、Graph、Search、Sources、Jobs、Settings。
- 统一文档版本、Chunk、Wiki 页面、实体、关系与证据，支持跨视图跳转、增量更新和 Agent 知识写回。
- 默认轻量、本地优先；Neo4j 属于核心能力，企业部署后续扩展。

```mermaid
flowchart TD
    UI[PAIR Native Knowledge Workspace] --> API[Knowledge Provider]
    A[PAIR Agent / Tools] --> API
    API --> R[RAG]
    API --> W[LLM Wiki]
    API --> G[Neo4j / GraphRAG]
    R --> E[Unified Knowledge & Evidence]
    W --> E
    G --> E
    E --> I[Parser / Chunking / Ingestion / Jobs]
    I --> S[Raw Sources]
```

## 文档导航

| 文档 | 内容 |
|---|---|
| [产品规格](docs/01-product-spec.md) | 目标、边界、核心功能、知识生命周期、用户场景 |
| [WeKnora 继承与改造矩阵](docs/02-upstream-capability-matrix.md) | Lite 原生、上游已有、适配、新开发、移除及验证计划 |
| [技术架构与实施方案](docs/03-architecture.md) | Knowledge-only build、源码地图、模型、任务、部署、数据库与一致性 |
| [统一知识模型与三引擎](docs/04-knowledge-engines.md) | RAG、Wiki 编译、Neo4j、Canonical Entity、Ontology、Evidence |
| [PAIR 接口与 Agent 集成](docs/05-provider-api.md) | Provider、API、工具、原文引用及写回 |
| [UI/UX 规格](docs/06-ui-ux.md) | 信息架构、逐页设计、布局线框、交互与状态 |
| [开发路线图与验收](docs/07-roadmap-acceptance.md) | WP0–WP6、版本验收、回归、真实测试要求 |
| [上游参考与待验证清单](docs/08-references.md) | 版本固定、源码/API/文档依据及未验证风险 |
| [架构决策 ADR](docs/adr/0001-knowledge-only.md) | 关键产品与架构决策 |
| [AGENTS.md](AGENTS.md) | 未来开发 Agent 的工作规则与验收约束 |

## 当前阶段

仅建立产品目标和需求。不包含可运行代码、已验证功能、伪造截图或真实工程数据。

下一里程碑：WP0，实际验证 WeKnora Lite + Wiki + Neo4j 的组合能力，固定真实 commit、编译参数、API 契约和回归样本，然后启动 Knowledge-only Core 实施。

上游参考：[Tencent/WeKnora](https://github.com/Tencent/WeKnora)。本项目许可证尚未选定；后续复用上游代码时必须保留其适用许可证和版权声明。
