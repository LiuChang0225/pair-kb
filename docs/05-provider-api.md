# PAIR Knowledge Provider & Agent Integration

## 1. 原则

统一 Provider 让 PAIR 不直接耦合 WeKnora 全部 API。Provider 负责读写知识、结构化证据和能力发现；PAIR Agent 决定何时、怎样搜索和推理。Local / Enterprise 使用相同协议。无独立 KB Chat Agent，不依赖 DSH Runtime。

## 2. 上游 API 参考（候选契约，WP0 核验方法、路径、参数、鉴权）

| 方法/路径 | 用途 |
|---|---|
| `POST /api/v1/knowledge-search` | 外部 Agent 知识检索优先接口 |
| `POST /api/v1/knowledge-bases/{id}/hybrid-search` | 底层召回及评测 |
| `GET /api/v1/knowledge/search` | 文档搜索 |
| `GET /api/v1/knowledge/{id}` | 文档信息 |
| `GET /api/v1/chunks/{knowledge_id}` | 文档分块 |
| `POST /api/v1/knowledge-bases/{id}/graph-search` | 实体、关系、来源、截断信息 |

Wiki 路径候选 `/api/v1/knowledgebase/:kb_id/wiki`：`GET /pages`, `/pages/*slug`, `/folders`, `/index`, `/graph`, `/stats`, `/search`, `/lint`, `/issues`, `/revisions/*slug`; 页面维护 POST/PUT/DELETE、`POST /rebuild-links`、`POST /revert`。必须实查路由，不能把本表当已测试契约。文档链接见 [08-references.md](08-references.md)。

避免普通检索走 `knowledge-chat`/`agent-chat`。WeKnora `packages/dsh-weknora` 是外部 Agent 参考：知识库发现、文档标题+正文搜索、分页阅读、限制输出长度、引用与 API Key 范围。参考直接知识访问方式，不继承 `weknora_ask` 或 DSH Runtime。

## 3. Native Tools

| Tool | 用途 | 来源 |
|---|---|---|
| kb_list | 发现授权知识库 | KB API |
| kb_search | 原文混合检索 | knowledge-search |
| kb_list_documents | 浏览文档 | Knowledge API |
| kb_read_document | 分页阅读原文/章节 | Knowledge + Chunks |
| kb_read_source | 读取引用证据 | Chunk + Locator |
| kb_wiki_index | 获取知识概览 | Wiki Index |
| kb_wiki_search | Wiki 搜索 | Wiki Search |
| kb_wiki_read | 读取页面 | Wiki Page |
| kb_wiki_neighbors | 相关知识 | Wiki Graph |
| kb_entity_search | 实体查找 | graph-search |
| kb_graph_neighbors | 邻居 | graph-search |
| kb_graph_path | 受限多跳路径 | 新增 |
| kb_graph_search | 图谱增强检索 | 上游改造 |
| kb_ingest | 新资料摄入 | Knowledge API |
| kb_wiki_update | Wiki 更新提案 | Wiki + Review |
| kb_graph_update | 实体关系提案 | 新增 |

按知识范围及能力动态加载工具，避免一次性全部注入模型。只读工具与写入工具采用不同权限。读取分页、响应长度、截断、来源引用、错误和不可用能力有明确协议。

## 4. Provider 结果示例（设计，不是上游 API 实际响应）

```json
{
  "schemaVersion": "0.1",
  "knowledgeBaseId": "kb-id",
  "engine": "hybrid",
  "status": "ready",
  "items": [{
    "documentId": "doc-id",
    "documentVersionId": "ver-id",
    "chunkId": "chunk-id",
    "sourceLocator": {"page": 12},
    "content": "Illustrative content only",
    "retrievalMethod": "hybrid",
    "citationHandle": "evidence-id",
    "truncated": false
  }],
  "nextCursor": null
}
```

能力清单 Manifest 包括 KB ID、范围、授权、描述、可用引擎与工具、数据新鲜度、处理状态、索引版本等。Agent 不需要每次加载整个 Wiki 和文件目录。错误必须区分 no results / unavailable / unauthorized / partial / retryable。模型评分不能未经校准解释为准确率。

## 5. PAIR 原生交互

对话输入框 `@Knowledge` 选择知识库、文档、Wiki 页面或实体，显示 Context Chip；Project 自动绑定默认知识范围。Agent 简单事实先 RAG，领域理解先 Wiki Index，再按需 GraphRAG 与原文；复杂工程任务配合 Skill 交付。

引用卡片包含 KB、来源名称、版本、页码或 locator；点击进入 Library 原文、Wiki 或 Graph。引用应对应实际有效来源，严禁假造定位。

## 6. Knowledge Writeback

Agent 可以提交分析、报告、经验、设计规则、综合页、对比页及实体关系的更新提案。区分原文、AI 推断、人工确认。支持 Accept / Edit & Accept / Reject，检查当前版本和权限后提交；保护人工确认知识。源文件保持不可变，写入新版本或派生知识，不覆盖来源。记录提交者、证据、变更、审批与版本。

## 7. 访问控制

服务端检查用户/服务主体、KB 和源 ACL；对 Wiki/Graph 派生内容执行权限过滤。受控 API Token，不关闭鉴权。输出结构与权限必须对 Local 和 Enterprise 一致。MCP Server 可作为对外发布同一知识能力的适配层，不是第二个 Agent。

## 8. v0.3 统一多客户端协议

Provider 是所有接入的稳定业务协议，不仅用于 PAIR：Cordis SDK、CLI、MCP STDIO Bridge、Streamable HTTP 和远程 REST 使用同一 API / schema / 服务端授权。每客户端先进行版本及 capability 握手；知识结果、分页、引用、错误与写入提案语义一致。客户端关闭释放租约，不终止其他客户端。详情及目标命令见 [Agent Integration](12-agent-integration.md)，服务生命周期见 [Daemon Lifecycle](11-daemon-lifecycle.md)。

## 9. v0.4 Wiki Version Control

增加版本化 History/Diff/Snapshot/Proposal/Review/Restore/Export/Remote 管理接口。建议 read-only tools `kb_wiki_history`, `kb_wiki_diff`, `kb_wiki_snapshot_read`, `kb_wiki_proposals`；写工具 `kb_wiki_propose_update`, `kb_wiki_propose_restore` 仅提交提案，审批合并/标签/导出/同步需要对应授权。返回 commit、batch、page revision、证据 ID、截断及真实 snapshot 状态。历史读、导出和远程操作必须执行来源 ACL 及独立 grant；不提供无限制 Git shell。所有接口由共享 Daemon 实施，具体 schema 与命令待开发。详见 [Git-backed Wiki](14-git-backed-wiki.md)。
