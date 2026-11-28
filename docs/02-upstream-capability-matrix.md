# WeKnora Lite 能力基线与改造矩阵

依据本次产品方案中讨论的 WeKnora v0.9.1；未实际部署或逐项执行。**A 不代表已通过 PAIR 测试；B 不代表 Lite 已支持。** 实施前以 WP0 证据修正分类。上游版本与短 SHA 参考 [08-references.md](08-references.md)。

A — Lite 文档明确支持；B — 上游已有但 Lite 兼容性/额外依赖需验证；C — 适配改造；D — PAIR 新增；X — 目标运行时移除。组合状态表示复用后仍需适配/验证。

## 基础设施

| 功能 | 状态 | 实施 |
|---|---|---|
| Go Core、SQLite、本地文件 | A | 保留 |
| FTS5、sqlite-vec | A | 保留；实测检索及迁移 |
| Lite 进程内任务执行 | A | 保留；验证持久化与恢复 |
| Redis / PostgreSQL | X | 本地版不依赖；企业版可选 |
| Neo4j + APOC | B | 核心保留，默认关闭与 Lite 组合需验证 |
| 高精度解析 Worker | B | 按需配置，避免默认常驻 |
| 独立 Web UI / Nginx | X | 不进入目标运行时 |
| Knowledge-only 入口、Sidecar 管理 | D | PAIR 管理启停、健康、迁移和配置 |
| WeKnora 登录/租户 | C | 身份映射，不关闭服务端鉴权 |

Lite 是轻量运行模式，不是已完成 Knowledge-only 的 SDK。通常使用 SQLite + FTS5 + sqlite-vec，进程内任务，本地文件，简单 Parser 为基础，单空间能力为主。完整平台服务未必自动消失。Standard 使用 PostgreSQL、Redis/Asynq 等；Lite 对 Wiki、Neo4j、复杂 Parser 的组合不能仅依据 Standard 文档认定可用。

## Library、数据来源及解析

| 功能 | 状态 | 实施 |
|---|---|---|
| 知识库 CRUD、文件上传 | A | 复用 API |
| 批量导入、目录、标签 | B | 验证 Lite |
| 原文、解析、Chunks 查看 | B/C | 对接 PAIR UI 和 locator |
| 重新解析与 Chunk 修改历史 | B | 复用并验证 |
| 原始文档不可变版本 | C/D | 补充版本模型及引用 |
| Project 绑定、派生知识关联视图 | D | 新建 |
| Simple Parser | A | 默认基础能力 |
| Parser Registry、anydoc | B | 核查构建及注册 |
| MarkItDown、MinerU、OpenDataLoader、Docling 后端 | B | 复用接口或按需 Worker，不保证 Lite 内置 |
| OCR、VLM 图片描述、ASR | B/C | 解析器与模型适配 |
| 自适应路由、质量评估 | C/D | 文件类型、质量及工程用例 |
| 页码/原文定位 | B/C | 复用并验收 |
| 精确 bbox/跨页证据 | C/D | 按解析器能力增强 |
| URL、Confluence、Notion、GitLab、飞书、RSS | B | 复用并测试 Lite 同步 |
| 本地目录持续同步 | C/D | PAIR Project 文件系统集成 |
| SharePoint、Polarion、RV&S | D | 新增，先核实实际 API |
| 来源 ACL、统一 Connector 管理 | C/D | 对接 PAIR、限制派生知识访问 |

## RAG

| 功能 | 状态 | 实施 |
|---|---|---|
| 全文、向量 | A | Lite 存储与检索 |
| Hybrid | A/B | 验证 SQLite 检索管线 |
| RRF、父子分块、上下文补全 | B | 保留 |
| Rerank | B/C | 模型能力适配 |
| Query Rewrite、跨库 | B/C | 从检索逻辑抽取或由 PAIR Agent 执行 |
| 多模态/以图搜图 | B | 核查模型与 Lite 存储 |
| knowledge-search | B | 首期外部 Agent 接口 |
| Retrieval Lab、领域评测 | C/D | 原生 UI、新增测试集 |

## LLM Wiki

| 功能 | 状态 | 实施 |
|---|---|---|
| Map-Reduce 知识编译 | B | 复用 Wiki ingest/finalize |
| 候选抽取、摘要、Chunk 引用 | B | 保留 |
| 目录、分类、去重、合并 | B | 保留 |
| Markdown、Index、双向链接、Backlinks、Wiki Graph | B | 原生 API |
| 自动增量、版本历史、回滚 | B | 验证 Lite 迁移及恢复 |
| Wiki Lint | B | 复用 |
| 编辑器 | B/C | PAIR 原生组件 |
| Fixer Agent、编译提示词耦合 | C | 提取共享提示词；由 PAIR 执行修复 |
| Markdown Vault、知识确认/锁定 | D | 新增 |
| Wiki 与 Neo4j 实体映射 | D | 新增 |

已讨论的上游代码有无 Redis 任务、进程内锁、pending operations 等机制。先验证现有实现，勿直接重写任务队列。

## Knowledge Graph

| 功能 | 状态 | 实施 |
|---|---|---|
| 生产实体/关系抽取、Neo4j Repository、APOC | B | 保留并验证 Lite |
| 文档级实体标识、关联 Chunk | B | 保留上游标识 |
| 关系直接证据 | B/C | 增强，区分两端来源合集与直接支持关系的证据 |
| graph-search 一跳查询 | B | 复用独立 API |
| GraphRAG 召回 | B/C | 从 Chat Pipeline 中提取 |
| Entity Graph UI | D | 原生前端 |
| Canonical Entity | D | 统一实体、合并拆分、别名、证据 |
| 多跳/路径、Ontology、人工确认 | D | 受控查询与领域 Schema |
| Evidence Graph 及跨图谱联动 | D | 新增统一映射与跳转 |

上游公开图谱查询在本轮方案中描述为单库、按名称匹配及一跳邻居；须读取固定版本契约确认。不能假设上游具备任意多跳、跨文档同名实体合并或严格工程 Ontology。不要将 Wiki 页面链接当作 Neo4j 实体关系。

## PAIR 集成及移除清单

| 功能 | 状态 | 实施 |
|---|---|---|
| Knowledge Provider、Tool 注册、Project 绑定 | D | PAIR 稳定接口 |
| Model Gateway、Identity | C | 适配上游能力与权限 |
| 原文引用卡片、写回 | C/D | 统一引用及审阅 |
| MCP Server | B/C | 可选对外发布知识工具 |
| Agent、Chat、Session、Memory | X | PAIR 自身负责 |
| Skill、Sandbox、Browser、MCP Client | X | PAIR 自身负责 |
| Assistant、Multi-Agent、Agent Automation、IM、Bot、Widget | X | 不构建；保留知识后台任务 |
| WeKnora 前端 | X | 仅参考功能与交互 |

每项 WP0 应记录：固定版本、构建命令、实际 API、数据库迁移、真实测试样本、结果、依赖/资源及失败原因。验证后更新状态，不能以 mock 结果替代。

## v0.3 产品形态与服务化增量

| 功能 | 状态 | 实施 |
|---|---|---|
| 独立 Knowledge-only API / Core | C/D | 复用知识 Service，移除通用 Agent，独立于 PAIR |
| 共享 Daemon、启动锁、Profile、租约 | D | 新增生命周期及安全发现 |
| Cordis 原生插件 / UI / Native Tools | D | PAIR 宿主真实契约适配 |
| CLI / MCP STDIO Bridge | B/C/D | 核查上游 CLI/MCP 实现，适配共享 Daemon 与统一 API |
| Streamable HTTP MCP | B/C | 参考上游发布机制，认证与 scope |
| Standalone 模型 Provider | B/C | 复用上游模型能力与凭证机制，支持脱离宿主 |
| 可选 PAIR Gateway | C | 能力路由与授权，宿主关闭时明确降级 |
| SDK / Knowledge Skill / 客户端 grant | D | 统一协议、策略、授权与诊断 |
| Integrations 管理页 | D | Agent 配置、真实连接测试、权限与调用记录 |
| 多客户端并发与安装/升级 | D | 一实例/一 Profile、兼容握手、跨平台真实测试 |

上述新能力是 v0.3 目标，现有 WeKnora 实现、Lite 兼容及 PAIR host API 均应在 WP0/WP1 核实，不因命令示例存在而认为功能已实现。

## v0.4 Wiki 版本管理与 Git 增量

| 功能 | 状态 | 实施 |
|---|---|---|
| 页面历史、Diff、回滚 | B | 复用 WeKnora `wiki_page_revisions` 及 API，验证 Lite |
| 页面版本保留 | B | 上游默认 50 个历史版本后清理可裁剪快照，硬上限 200；实际部署核查 |
| Markdown Vault 投影 | D | 确定性导出、稳定 ID、来源及 manifest |
| 本地 Git、批次 Auto Commit、快照/历史/Diff/Tag | D | Daemon 管理，持久化批次、幂等和恢复 |
| Knowledge Branch、Review/Merge、受控 Restore/Import | D | 受权限控制，通过 API 写入新修订 |
| Obsidian 兼容导出与可选远程 Git 同步 | D | 真实兼容性验证、授权及远程默认关闭 |
| 历史 ACL、保留/清除、跨引擎一致性 | D | 保护历史 Git 对象及来源引用；Git 不替代完整备份 |

上游 Wiki 数据模型和官方文档描述的是数据库快照，并非 Git commit/branch/push/pull。以上 Git 能力属于 PAIR 新增需求。详见 [14 Git-backed Wiki](14-git-backed-wiki.md)。
