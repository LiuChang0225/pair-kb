# 三大知识引擎与统一知识模型

## 1. 一份来源，三种知识表达

```mermaid
flowchart TD
    S[Raw document + version] --> P[Parser: Markdown or structured content]
    P --> C[Chunk + evidence locator]
    C --> R[FTS / Embedding / Hybrid RAG]
    C --> W[Wiki compiler]
    C --> G[Entity / relation extractor]
    W --> I[Wiki pages / index / folders / backlinks]
    G --> N[Neo4j: mentions / relationships]
    I --> M[Unified mappings]
    N --> M
    R --> M
    M --> E[Source-backed knowledge]
```

第一次 Markdown 转换是文档解析的中间表达（具体格式取决于解析器）；第二次是 Wiki 知识编译，把跨文档内容整理成主题/实体页面。RAG、Wiki、GraphRAG 是并行配置的知识策略，不要求先 Wiki 再抽取 Graph。

## 2. RAG Engine（KB-004）

复用全文 FTS、语义向量、Hybrid/RRF、Rerank、父子分块、元数据过滤、上下文补全、可选图片检索。RAG 返回结构化结果给 PAIR Agent，而不是在 KB 内调用聊天 Agent 再生成答案。

父子分块是检索上下文机制，不代表系统工程需求父子关系。原始分数只在相应检索体系中解释，不能跨引擎当作统一准确率。

标准结果须包含 KB ID、Document ID、Version ID、Chunk ID、Locator、Content、Method、Retrieval/Rerank Score（如有）、Truncated、Citation Handle。检索上下文补全须保留证据来源，支持读取原文完整章节及限制返回长度。

## 3. LLM Wiki（KB-005）

### 编译管线

复用上游 Wiki ingest/finalize 机制，候选处理步骤如下（顺序、模型调用和参数由固定版本源码验证）：

1. Candidate Extraction（Pass 0）：识别主题、实体、概念、别名和候选 slug。
2. Citation Mapping（Pass 1）：将相关文档 Chunk 与候选知识页面关联。
3. Taxonomy Planning：生成或调整分类目录。
4. Deduplication：比对现有页面，处理同义词与可能重复知识。
5. Reduce / Compilation：按主题合并已有页面和新原文证据，生成 Markdown 正文、摘要、引用及链接。
6. Finalize：维护全局 Index、目录、正反向链接和失效引用；模型调用及重建策略以实测为准。

自动生成或 Manual Only。抽取粒度 Focused / Standard / Exhaustive，具体数量和定义以上游配置为准；建议 Standard 默认。不要一次性读取整个知识库重新生成所有 Wiki。

### 页面体系与存储

| 类型 | 用途 |
|---|---|
| index | 全局知识导航 |
| summary | 原始文档摘要 |
| entity | 产品、零件、系统等实体知识 |
| concept | 原理、专业术语与技术概念 |
| synthesis | 跨资料综合分析，PAIR Agent 可创建 |
| comparison | 对比研究，PAIR Agent 可创建 |

页面模型：ID、slug、title、type、summary、Markdown content、folder、tags/aliases、InLinks、OutLinks、SourceRefs、ChunkRefs、revision。PAIR 增加 Linked Entities、Review Status、变更提案及确认保护。

上游以数据库中的 Markdown 内容、Wiki Page、Folder、Revision 和链接字段组织知识，不假设已保存为真实 `.md` 文件；目录及 `/wiki/index` 结构化接口须核验。支持目录树、全局 Index、原始文档摘要索引、实体/概念/标签导航、全文与语义搜索、WikiLink/Backlinks、编辑、Diff、回滚、Lint。Wiki Fixer Agent 不作为独立 Runtime 引入；PAIR Agent 通过知识工具修复。

### Git-backed Markdown Vault（v0.4 新增）

导出 `index.md`、`sources/`、`entities/`、`concepts/`、`synthesis/`、`comparisons/`、`assets/`、`manifest.json`。保留 WikiLink、目录、属性、来源、实体 ID、版本、图片附件。SQLite 为运行权威存储；每个 Wiki-enabled KB 默认使用本地 Git 保存一致性 Vault 快照（受安全策略约束）。自动提交按逻辑知识批次，支持整个 Wiki 的历史/Diff、标签、知识分支与审阅；外部 Markdown/Git 修改作为受控导入提案，不能直接覆盖 SQLite。回滚通过新修订及受影响派生数据协调执行，Git 快照不是整库备份。远程同步默认关闭，历史权限与保留策略必须执行。详见 [Git-backed Wiki 规格](14-git-backed-wiki.md)。

## 4. Wiki Graph ≠ Knowledge Graph（KB-006/007）

| | Wiki Graph | Entity Graph |
|---|---|---|
| 节点 | Wiki 页面 | 实体/概念 |
| 边 | 页面引用、链接 | 语义关系及方向 |
| 主要目的 | 阅读、知识导航 | 关系探索、关联召回 |
| 存储 | Wiki 页面/链接数据库 | Neo4j |
| 使用者 | 人和 Agent | 人、Agent 和检索引擎 |

Neo4j 是图数据库，Knowledge Graph 是实体与关系结构，GraphRAG 是利用图谱增强检索的机制。Wiki Graph 类似 Obsidian Graph View，不依赖 Neo4j。统一界面允许切换，不混淆语义。

### 图谱入库与查询

从原文 Chunk 抽取实体、关系描述、类型（上游有何属性以实测为准）、权重及来源。采用生产抽取 Service 和 Neo4j Repository，不从 Wiki 链接伪造语义边。配置候选：`NEO4J_ENABLE=true`、`NEO4J_URI=bolt://127.0.0.1:7687`、`NEO4J_USERNAME`、`NEO4J_PASSWORD`；同时核对知识库级索引策略及 ExtractConfig、APOC 版本。避免将旧 `ENABLE_GRAPH_RAG` 作为当然有效开关。

首期复用 `graph-search` 一跳查询并返回相关原文；结合 RAG 召回。后续新增受控多跳、路径、关系类型过滤、统一实体、Wiki 联动。限制深度、节点、边、执行时间、知识范围及权限。不允许向 Agent 暴露任意 Cypher 执行。GraphRAG 发现的路径可能是假设，不能直接作为经过证实的因果机制。

### Canonical Entity（新增）

保留上游文档级实体实例（MentionEntity），增加知识库范围的 CanonicalEntity。诸如 Air Gap、气隙、Sensing Gap 仅是候选同义词；不同产品、参数或安装气隙与内部气隙可能不同。结合实体类型、别名、上下文、产品/项目、业务编号、单位、参数定义、关系和证据判断。支持合并候选、人工确认、撤销与拆分；不破坏原始抽取记录。

### Engineering Ontology（新增）

允许通用开放抽取，同时支持领域 Schema：实体类型 Product、Component、Parameter、Requirement、Test、FailureMode、Standard、Material、Process、PhysicalPrinciple；关系 CONTAINS、CONSTRAINS、AFFECTS、VERIFIES、IMPLEMENTS、DERIVED_FROM、CAUSED_BY 等。定义实体属性、关系方向/约束、来源要求、Schema Version。上述类型是目标设计，不代表上游具备。

### Relationship Evidence（新增）

每条关系维护独立的直接证据记录：Relation ID、source/target entity、type、description、Document Version ID、Chunk ID、locator、extraction method、review status。区分 Source-stated / Model-inferred / Human-verified。上游两端实体的来源合集不等于每个分块都直接支撑关系。不得将同文档共现误认为已证实关系。

## 5. Unified Knowledge Model

| 对象 | ID/主要字段 |
|---|---|
| KnowledgeBase | KB ID, scope, ACL, engine config |
| DataSource | Source ID, connector, external ID, sync state |
| Document | Document ID, logical source, current version |
| DocumentVersion | Version ID, hash, immutable original, ACL |
| ParsedContent | Parse ID, parser version, config, structure |
| Chunk | Chunk ID, Version ID, locator, content, embedding version |
| WikiPage | Page ID, markdown, links, citations, revision |
| MentionEntity | Mention ID, source version/chunk, name, type |
| CanonicalEntity | Entity ID, aliases, domain scope, review status |
| Relationship | Relation ID, endpoints, type, evidence, status |
| Evidence | Evidence ID, source version/chunk, locator, review |
| ProcessingJob | Job ID, version, stage, retries, state, error |

```mermaid
erDiagram
    KNOWLEDGE_BASE ||--o{ DOCUMENT : contains
    DATA_SOURCE ||--o{ DOCUMENT : supplies
    DOCUMENT ||--o{ DOCUMENT_VERSION : versions
    DOCUMENT_VERSION ||--o{ PARSED_CONTENT : produces
    PARSED_CONTENT ||--o{ CHUNK : contains
    WIKI_PAGE }o--o{ CHUNK : cites
    CHUNK ||--o{ MENTION_ENTITY : extracts
    CANONICAL_ENTITY ||--o{ MENTION_ENTITY : resolves
    WIKI_PAGE }o--o{ CANONICAL_ENTITY : describes
    CANONICAL_ENTITY ||--o{ RELATIONSHIP : participates
    RELATIONSHIP }o--o{ EVIDENCE : supported_by
    CHUNK ||--o{ EVIDENCE : anchors
    DOCUMENT_VERSION ||--o{ PROCESSING_JOB : processed_by
```

此图为逻辑模型，非数据库迁移定义。优先复用上游模型，新增独立映射/证据层。所有派生对象都应可回溯到文档版本，知识删除、更新及跨库权限一致性见架构文档。

## 6. Unified Explorer

Wiki Graph（页面链接）/ Entity Graph（语义关系）/ Evidence Graph（页面、实体、关系、文档、Chunk 与证据）的三个观察视角。点击 Wiki Page 可打开关联实体、查看原文；选中实体/关系可浏览 Wiki 及证据；源文档可反查派生知识。Evidence Graph 及跨视图联动属于 PAIR 新开发，详见 UI 规格。

## 7. 多客户端共享（v0.3）

同一 Profile 中的 RAG/Wiki/Graph、Evidence、索引及知识任务由共享 Daemon 管理；任何客户端均不直接打开 SQLite/Neo4j 数据。不同客户端的读/写提案/管理授权、KB 范围与来源 ACL 独立执行。独立模型与可选 PAIR Gateway 共享能力接口及模型/索引版本；跨客户端访问不允许未经授权的 Provider 切换。详见 [Daemon Lifecycle](11-daemon-lifecycle.md)。

## 8. Git 与页面级版本的区别

WeKnora 上游 Wiki 的 `wiki_pages` 存储当前版本，`wiki_page_revisions` 保存旧快照；官方文档说明可比较历史、按新版本回滚，默认软/硬保留阈值 50/200。PAIR 复用此机制并增加知识库级 Git 快照、批次追踪及审阅流程，不依赖将 Wiki 页面改为纯文件系统存储。
