# 技术架构与 Knowledge-only 改造方案

## 1. 目标架构

v0.3：下图保留核心知识架构；PAIR 插件是主要宿主集成层，不是 daemon 或模型的硬依赖。完整多客户端架构图见 [图集](13-architecture-diagrams.md)。

```mermaid
flowchart TB
    subgraph PAIR[PAIR Harness]
        UI[Native Knowledge UI]
        AG[Agent Runtime / Tools / Skills]
        MG[Model Gateway]
        ID[Identity & Permissions]
    end
    UI --> P[Knowledge Provider Interface]
    AG --> P
    ID --> P
    subgraph CORE[PAIR KB Core / Go Sidecar]
        P --> K[Knowledge API]
        K --> R[RAG Engine]
        K --> W[Wiki Compiler]
        K --> G[Graph Engine]
        R --> D[Knowledge & Evidence Management]
        W --> D
        G --> D
        D --> J[Ingestion / Tasks / Sync / Recovery]
    end
    MG --> R
    MG --> W
    MG --> G
    J --> PAR[Optional Parser Worker]
    J --> SRC[Connectors]
    D --> SQL[SQLite + FTS5 + sqlite-vec]
    D --> N[Neo4j + APOC]
    D --> F[Raw Files]
```

六层：Interaction、Access、Knowledge Engines、Knowledge Management、Ingestion、Storage。Go Core 作为独立进程，不为统一技术栈而重写。PAIR Cordis 插件负责宿主内 UI/Tools/身份和可选模型适配；独立共享 Daemon 自身负责服务生命周期、认证、知识任务和 Standalone 模型配置。CLI/MCP 同样可发现和启动服务。默认 Loopback 监听、有身份映射和服务授权，不能简单关闭鉴权。SQLite 不需要独立服务；Neo4j 独立本机或远程实例，复杂解析按需 Worker。

## 2. 部署模式

| 本地 | 企业 |
|---|---|
| Go Sidecar、SQLite/FTS5/sqlite-vec、Neo4j、本地文件 | 共享 Knowledge Server、PostgreSQL/检索后端、共享 Neo4j、对象存储 |
| Lite 任务执行及必要持久化 | 集中执行器/队列及 ACL |
| 本地文件/项目资料、按需解析 | 企业 Connector、集中审计与权限 |

共享 Provider 协议。默认不启动 Redis、PostgreSQL、Nginx、WeKnora Web UI、Agent 或 Sandbox。Neo4j 不可用时 RAG/Wiki 可以使用，但 Graph 必须报告 unavailable 而非空结果；图谱是 v1.0 核心能力，不是可省略交付项。

## 3. 上游改造策略

API-first、Extraction-second：

1. 固定 WeKnora 版本、先以完整 Lite 建真实功能回归基线。
2. PAIR Provider 直接连接已有 knowledge/Wiki/Graph API，跑通 Agent 工具及证据引用。
3. 新增 `cmd/pairkb` 构建目标，精简容器和路由，逐步解除通用 Agent 依赖。
4. 添加 Canonical Entity、Evidence、UI 等独有能力。
5. 持续吸收上游知识能力，明确 fork 变更边界并遵守许可证。

## 4. 源码映射（候选，固定版本核验后使用）

| 上游路径 | 改造 |
|---|---|
| `cmd/server/`, `cmd/desktop/` | 参考启动流程 |
| `internal/container/container.go` | 重建精简装配 |
| `internal/router/routes_knowledge.go` | 知识路由复用 |
| `internal/router/task.go`, `internal/router/sync_task.go` | 选择性注册知识任务 |
| `internal/application/service/knowledge*.go` | 知识 CRUD 和入库保留 |
| `internal/application/service/knowledge_post_process.go` | 分块后增强任务保留 |
| `internal/infrastructure/docparser/`, `docreader/` | Parser 接口、按需 Worker |
| `internal/application/repository/retriever/` | 检索存储抽象保留 |
| `internal/application/service/wiki_ingest*.go` | Wiki 编译保留 |
| `internal/application/service/wiki_page.go`, `wiki_linkify.go`, `wiki_lint.go` | 页面、链接、质量检查保留 |
| `internal/types/wiki_page.go`, `internal/handler/wiki_page.go` | 数据模型/API |
| `internal/agent/prompts_wiki.go` | 提取编译提示词而非继承 Agent |
| `internal/container/recover_pending_wiki_tasks.go` | 任务恢复参考 |
| `internal/application/service/extract.go` | 生产图谱抽取 |
| `internal/application/repository/retriever/neo4j/` | Neo4j 数据层 |
| `internal/application/service/chat_pipeline/` | 提取知识检索，不继承 Chat |
| `internal/agent/tools/wiki_*.go`, `query_knowledge_graph.go` | 仅参考知识工具设计 |
| `internal/models/` | Model Gateway 适配 |
| `migrations/sqlite/` | 迁移验证及扩展 |
| `frontend/src/views/knowledge/wiki/WikiBrowser.vue` | UI 交互参考 |
| `frontend/src/api/wiki/`, `frontend/src/api/knowledge-base/` | 前端 API 参考 |
| `packages/dsh-weknora/` | 外部 Agent 直接访问知识方式 |

不要将 `service/graph.go` 内存 GraphBuilder/Mermaid 逻辑直接当作生产 Neo4j 构建入口。生产路径候选：`knowledge_post_process.go` → `selectGraphChunks` → `NewChunkExtractTask` → `ChunkExtractService` → `Neo4jRepository.AddGraph`。以实际源码及装配为准。

建议新建：

```text
weknora-fork/
  cmd/pairkb/main.go
  internal/pairkb/
    bootstrap/
    router/
    identity/
    modelgateway/
    graph/
    evidence/
    provider/
    lifecycle/
  migrations/
  docreader/
```

PAIR 宿主侧新增 Knowledge Provider Client、Service Manager、Native Tools、Citation Renderer、Knowledge UI。路径基于 PAIR 实际仓库确定，不假定现有目录。

## 5. Build 与依赖解耦

新增 `make build-pairkb`（目标名称建议），基于 Lite SQLite 编译，核对 CGO 和 `sqlite_fts5` 标签及 Windows/macOS/Linux 打包能力。参考依赖检查：`go list -deps -tags sqlite_fts5 ./cmd/pairkb`，实际标签以锁定版本为准。不要仅以不显示 Chat UI 为完成。验证通用 Agent、Chat、Session、Sandbox、IM 不初始化、不注册、不运行；共享类型/提示词可以独立提取，不机械按包名判定。

依赖注入、模型服务、身份、Agent 共享类型、任务系统是主要解耦点。优先保持上游代码，增加适配层。

## 6. 模型能力

| 能力 | 用途 |
|---|---|
| Chat/Completion/Structured Output | Wiki 编译及实体关系抽取 |
| Embedding | 向量索引 |
| Rerank | 精排 |
| VLM | 图片与扫描件 |
| ASR | 音频（按需） |

Core 自身提供 Model Capability Registry 与 Standalone Provider，PAIR Model Gateway 作为可选适配器。不同能力配置独立模型。若 PAIR 现有 Provider 不支持 Embedding/Rerank，复用上游适配器，由 PAIR 管理凭证和配置。不得假定聊天模型具备其他能力。记录模型 ID、版本、维度、配置，模型切换建立新索引；同维度不代表向量可混用。

## 7. 摄入、状态与任务

Raw source → source identification / hash → immutable version → parser → structured parsed content → chunks / evidence → RAG index + Wiki compile + Graph extract → reconcile → ready。

各引擎共享解析/分块，避免重复解析。记录 Parser ID/版本/配置、文件 Hash、页码、失败页、可重试错误。支持 Fast、High Fidelity、Custom。

每个文档记录 Parse/RAG/Wiki/Graph 的 Pending、Running、Ready、Failed 状态；整体支持 Partial Ready。部分失败不能标记完整成功。只有实际进度可计算时才展示百分比。

优先检查上游 `TaskEnqueuer`, `SyncTaskExecutor`, `task_pending_ops`, `task_dead_letters` 与 Wiki recovery；在实测缺失处增强持久化及恢复。模型限流、Neo4j 不可用、程序退出、重复任务、更新与删除并发纳入故障注入。

## 8. 数据一致性、权限与备份

SQLite 与 Neo4j 无天然跨库原子事务：持久化变更日志、幂等写入、同步状态、reconciliation 和修复机制。更新索引须绑定原文版本。SQLite migrations 与 PostgreSQL migrations 对应性须测试：初始化、升级、Wiki folders/links/revisions、pending ops/dead letters、locator、graph config、重复启动。

派生知识不能泄露无权读取的来源。跨文档 Wiki、跨文档实体合并、图谱多跳、搜索、导出及引用均执行来源 ACL。无法确定授权时不返回。Agent 不直接获得任意 Cypher 执行权限。

本地存储并不代表模型处理在本地：远程模型、Parser、Connector 明确数据传输策略；凭证不放前端或 Git。备份 SQLite、原始文件、解析产物、Neo4j 数据、配置、迁移版本和安全密钥恢复；支持重建派生索引。

## 9. 关键未验证项

实际 Lite + Wiki + Neo4j 运行、完整知识模块传递依赖、SQLite migration、Parser 资源占用、目标平台二进制打包、PAIR 现有模型和身份接口、企业 ACL。必须通过 [WP0](07-roadmap-acceptance.md) 验证，不在本规格中宣称已经实现。

## 10. v0.3 独立产品与多客户端架构

一套独立 Core、三类访问入口（SDK/REST、CLI、MCP）；Cordis 插件通过 SDK 使用 API。PAIR、Codex、Copilot 可以访问同一 Profile，后台服务不属于某一客户端。服务启动锁、健康与版本握手、租约、客户端 grant、跨平台启动及升级见 [Daemon Lifecycle](11-daemon-lifecycle.md)。

Core 必须可在无 PAIR 时运行真实 RAG、Wiki、Neo4j；Standalone Provider 为一等能力，PAIR Gateway 只是可选。关闭 PAIR 后无权使用的模型调用应报告不可用或保留待处理任务，不静默切换。Neo4j 仍是核心依赖；按 Profile 隔离图数据。API/CLI/MCP/SDK 和 Skill 见 [Agent Integration](12-agent-integration.md)。

目标 Monorepo 与发布物见 [Product Modes](09-product-modes.md)。保留 Go 上游模块边界，不为目录结构而强行迁移包。

## 11. v0.4 Git-backed Wiki

SQLite 仍为 live Wiki authority；每个 Wiki-enabled KB 默认拥有独立的本地 managed Git Vault（受安全策略约束）。由共享 Daemon 的 snapshot worker 消费持久化变更批次，在一致性导出后提交 Git，保存 snapshot/batch ↔ commit ↔ page revision/evidence 映射。Git 不直接负责 SQLite/Neo4j/RAG 事务；部分失败通过幂等任务和 reconciliation 恢复。Git proposal、import、restore 都必须经授权 API，产生新知识修订并按影响范围协调索引和关系。远程默认关闭，Git 历史不能绕过来源 ACL；Git 不替代原文、SQLite、Neo4j 的协调备份。详见 [14 Git-backed Wiki](14-git-backed-wiki.md) 和 [ADR-0003](adr/0003-git-backed-wiki.md)。
