# 上游参考与证据边界

## 版本基线

产品讨论采用 WeKnora `v0.9.1`（讨论中记录发布日期 2026-11-24、短 SHA `71c32af`）。**此文档包继承上一轮规格的参考资料，未在创建文档包时重新执行链接、tag、SHA 或源码的验证。** WP0 应在 GitHub 获取 release/tag、完整 commit SHA 和实际源码；如与以下路径不一致，记录差异并更新规格。以下是实施参考，不是已证实的 Lite 运行结果。

| ID | 官方参考 | 用途 |
|---|---|---|
| R00 | [Release v0.9.1](https://github.com/Tencent/WeKnora/releases/tag/v0.9.1) | 锁定版本 |
| R01 | [Lite 差异](https://github.com/Tencent/WeKnora/blob/v0.9.1/docs/LITE.md) | Lite 与 Standard 边界 |
| R02 | [安装部署](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/01-getting-started/02-installation.md) | SQLite、内存执行、DocReader |
| R03 | [架构](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/02-architecture/01-overview.md) | 后端、解析、模块 |
| R04 | [API Overview](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/04-api/01-api-overview.md) | 检索、权限 |
| R05 | [Knowledge API](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/04-api/02-api-knowledge.md) | 文档、搜索、独立 graph-search |
| R06 | [Document Parsing](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/03-features/03-document-parsing.md) | Parser Registry、Worker |
| R07 | [Wiki Architecture](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/03-features/14-wiki.md) | 编译、目录、链接、数据模型 |
| R08 | [Wiki Ingest](https://github.com/Tencent/WeKnora/blob/v0.9.1/internal/application/service/wiki_ingest.go) | Wiki 任务、锁与更新 |
| R09 | [Async Tasks](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/02-architecture/05-async-tasks.md) | Lite 执行、恢复 |
| R10 | [Knowledge Graph](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/03-features/09-knowledge-graph.md) | Neo4j/APOC、抽取、GraphRAG |
| R11 | [Knowledge API — graph-search](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/04-api/02-api-knowledge.md) | 实体及关系边界、来源 |
| R12 | [External Agent Integration](https://github.com/Tencent/WeKnora/blob/v0.9.1/packages/dsh-weknora/README.md) | 直接知识访问；不引入 DSH |
| R13 | [Dependency Container](https://github.com/Tencent/WeKnora/blob/v0.9.1/internal/container/container.go) | 精简依赖装配 |
| R14 | [RAG Pipeline](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/02-architecture/04-rag-pipeline.md) | 混合检索与编排 |
| R15 | [源码仓库](https://github.com/Tencent/WeKnora) | 许可证、依赖、源码核验 |

关键源码候选及改造策略见 [03-architecture.md](03-architecture.md)，API 候选见 [05-provider-api.md](05-provider-api.md)。

## 验证记录模板

| 项目 | 证据链接/日志 | 实测结论 | 限制 | 状态 |
|---|---|---|---|---|
| v0.9.1 tag / SHA / license | 待填 | 待验证 | — | Pending |
| Lite SQLite 构建 | 待填 | 待验证 | — | Pending |
| RAG API | 待填 | 待验证 | — | Pending |
| Lite Wiki + recovery | 待填 | 待验证 | — | Pending |
| Lite Neo4j + APOC | 待填 | 待验证 | — | Pending |
| 三引擎组合 | 待填 | 待验证 | — | Pending |
| 复杂 Parser / locator | 待填 | 待验证 | — | Pending |
| Knowledge-only dependency graph | 待填 | 待验证 | — | Pending |
| PAIR 当前分支、Gateway 与 Identity | 待填 | 待验证 | — | Pending |
| ACL、迁移、资源与恢复 | 待填 | 待验证 | — | Pending |

所有新路径、Provider、UI、Canonical Entity、Evidence Graph、工程 Ontology、Markdown Vault、服务生命周期及工作包均是目标设计。尚未执行编译、部署、Neo4j 联调、Parser Benchmark 或完整依赖审计。若上游 API/路径改变，应基于固定 commit 的源码和实测更新，不得补造证据。

## v0.3 宿主与外部 Agent 参考

以下为官方入口及实施核验指引；本次 GitHub 文档更新未重新验证具体客户端版本、命令或 Cordis host API。

| ID | 参考 | 验证内容 |
|---|---|---|
| R16 | [Cordis project](https://github.com/cordiverse/cordis) | 插件生命周期及依赖注入；实际 PAIR host manifest/注册契约需读取用户项目源码 |
| R17 | [Codex MCP documentation](https://developers.openai.com/codex/mcp) | stdio/HTTP、客户端配置和实际命令 |
| R18 | [GitHub Copilot documentation](https://docs.github.com/en/copilot) | 对应 Copilot CLI/IDE 版本的 MCP 配置及注册 |
| R19 | [Model Context Protocol specification](https://modelcontextprotocol.io/specification) | STDIO、Streamable HTTP、tools、transport/auth |
| R20 | [Agent Skills specification](https://agentskills.io/specification) | SKILL.md 和资源组织；实际客户端加载方式需验证 |

补充验证记录：PAIR Cordis host API、平台服务进程/锁、MCP 客户端实际版本和握手、Standalone Model Provider、Profile/Neo4j 隔离、客户端授权、并发及退出、跨平台打包。所有 `pairkb` 命令、SDK/插件包名和 facade 均为设计接口，未实现。

## v0.4 Git-backed Wiki 参考与验证

| ID | 参考 | 验证内容 |
|---|---|---|
| R21 | [WeKnora v0.9.1 Wiki documentation](https://github.com/Tencent/WeKnora/blob/v0.9.1/website-docs/03-features/14-wiki.md) | 原生页面历史、编辑来源、回滚、软/硬保留阈值 50/200 |
| R22 | [WeKnora WikiPage model](https://github.com/Tencent/WeKnora/blob/v0.9.1/internal/types/wiki_page.go) | `WikiPageRevision`、`wiki_page_revisions`、版本/作者字段 |
| R23 | [Git documentation](https://git-scm.com/docs) | commit、branch、diff、merge、tag、revert、remote 和对象保留 |
| R24 | [Obsidian documentation](https://help.obsidian.md/) | Markdown Vault、内部链接及附件格式 |

R21/R22 已在前一轮对话读取固定版本源码/文档，确认上游数据库级修订历史；不代表已运行 Lite。R23/R24 为官方文档入口，具体实现及兼容性测试待 WP4/WP5。Git-backed Wiki 是 PAIR 新增功能，详见 [14](14-git-backed-wiki.md)。
