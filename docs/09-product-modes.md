# Product Modes & Distribution · v0.3

状态：已确定产品目标，具体实现待验证。此文补充 v0.2 产品规格，不替换原有三引擎、证据、UI 和生命周期需求。

## 1. 一个内核，两种当前目标产品形态

**PAIR Knowledge** 是首要产品，由 PAIRNEW 随版本打包并默认启用 Cordis 原生插件：完整 Knowledge Workspace、Native Tools、项目知识范围、引用卡片、模型和权限适配、外部 Agent 接入管理。

**PAIR KB** 是独立产品：在不安装、不启动 PAIR 时亦能通过本地 Daemon、CLI、MCP、REST 和 Skill 完成导入、检索、Wiki、图谱、维护；不内置另一个 Agent Runtime。可选复用 UI 组件形成独立管理界面，非首版强制要求，也不是独立聊天应用。

**PAIR KB Server** 是未来企业部署形态：相同 API 和知识语义，远程部署、集中权限、共享 Neo4j、PostgreSQL/对象存储、企业数据源。当前预留 Provider，不强制 v1.0 实现完整企业功能。

| 能力 | PAIR 插件 | 独立本地服务 | 企业服务 |
|---|---|---|---|
| RAG / LLM Wiki / Neo4j GraphRAG | 核心 | 核心 | 核心 |
| Knowledge Workspace | 完整 | 可选复用 | 可选复用 |
| Cordis 及 Native Tools | 是 | 不依赖 | 不依赖 |
| MCP / CLI / REST | 是 | 是 | 是 |
| 数据 | 本地 Profile 或远程 | 本地 Profile | 共享知识空间 |
| 多用户 | 取决于服务模式 | 单 OS 用户优先、客户端独立授权 | 组织权限 |

三个形态共享一套知识内核和领域契约。插件是客户端，不拥有第二套索引和数据库。RAG、Wiki、Graph 是同一批知识的三种表达，Neo4j 不被替换为页面链接图。

## 2. 产品场景

1. PAIRNEW 用户打开内置知识库，创建工程 Profile、设置模型、导入 PDF，RAG/Wiki/Graph 编译。关闭 PAIR 后，已启动的外部 Agent 继续读取知识；依赖 PAIR Gateway 的新模型任务按状态处理。
2. 独立用户安装 PAIR KB，注册 Codex/Copilot MCP 或直接调用 CLI，不需要 PAIR。之后使用 PAIRNEW 内置插件，复用已安装兼容二进制、Profile 和知识资产。
3. 多 Agent 共享同一 Profile 的同一知识库，各自持有授权。Codex 新建知识提案，PAIR UI 查看与批准；无重复建库及索引。
4. 后续企业用户将 PAIR/Codex 连接远程 Provider，不重写 Agent Tools 或知识模型。

## 3. 仓库与交付物

保持 `pair-kb` 单一源码 Monorepo，PAIR 主仓库通过插件消费发布产物，不复制知识内核。Go fork 保留 upstream go.mod、internal 包边界及许可证；目录为逻辑建议。

```text
engine/
  cmd/pairkb/
  internal/  # 保留上游知识模块、增加 pairkb/bootstrap、api、cli、mcp、lifecycle 等
  go.mod
packages/
  cordis-plugin-knowledge/
  knowledge-sdk/
  knowledge-ui/
skills/pair-knowledge/
integrations/
  codex/
  github-copilot/
  generic-mcp/
packaging/
  macos/
  windows/
  linux/
tests/
  integration/
  retrieval/
  wiki/
  graph/
  multi-client/
docs/
```

| 产物 | 发布方式 | 责任 |
|---|---|---|
| pairkb executable | GitHub Releases，后续平台包管理器 | 服务、CLI、MCP Bridge、诊断 |
| Cordis Knowledge Plugin | PAIRNEW 随产品封存固定版本；Marketplace 不作为前置 | UI、工具、连接与模型权限适配 |
| knowledge-sdk | 独立版本化 TypeScript 包 | API 类型与客户端 |
| knowledge-ui | 与 PAIR 前端兼容的组件包 | Library/Wiki/Graph 等 |
| Knowledge Skill | 标准 Skill 包 | Agent 使用策略及证据规则 |
| Integration templates | TOML/JSON/说明 | Codex/Copilot/其他 Agent |
| Parser / Neo4j dependency plan | 可选依赖安装或已有服务连接 | 高精度解析/图谱支持 |

发布记录包含 OS/arch、Core/API 版本、插件兼容范围、数据迁移版本、依赖、校验和及许可证。安装前核验来源与校验和，支持受控升级、版本不兼容诊断和备份恢复。SQLite CGO、Neo4j/APOC 与运行环境必须按平台验证，不承诺无依赖单二进制完整部署。没有 Neo4j 时明确图谱不可用。

## 4. 安装与卸载规则

PAIRNEW 内置插件优先使用随产品审核交付、版本固定的 Core；检测到用户已授权的兼容实例时可复用，默认不要求安装、另起服务或填端口。独立用户可仅安装二进制；插件及 CLI 使用共同 Data Home 与 Profile。插件卸载只移除宿主 UI、工具和自身客户端注册，不默认删除知识、凭证、Daemon 或停止其他客户端。显式清理数据另设危险操作，显示影响并确认。

升级不得在运行中不受控替换其他客户端正在使用的服务。遵循 [Daemon 生命周期](11-daemon-lifecycle.md) 的版本协议、锁、任务 drain 与迁移策略。

## 5. 首版优先级

首版核心三引擎、统一证据、知识更新、PAIR 插件全生命周期与独立 Agent 接入均必须验收。Core、独立入口与插件适配分工作包并行。Pair-KB 的开发、发布及其宿主迁移不阻塞 PAIRNEW 产品主线；按 [ADR-0004](adr/0004-independent-delivery.md) 固定验收过的版本。跨平台包装、更多分发渠道、企业集中部署按工作包渐进，不以首版 UI 或功能范围被降级为代价。

详见 [Roadmap](07-roadmap-acceptance.md)、[Cordis Plugin](10-cordis-plugin-spec.md)、[Agent Integration](12-agent-integration.md) 和 [图集](13-architecture-diagrams.md)。

## 6. v0.4 Git-backed Wiki 交付

PAIR 原生插件增加 Version Control 工作台；独立 CLI/MCP 使用相同授权的 Wiki history/diff/proposal/restore/export 接口。本地 Git 快照由共享 Daemon 管理，不由宿主插件或外部 Agent 各自运行；独立服务可在 PAIR 退出后继续快照任务。Git 工具或库、跨平台打包、Obsidian 兼容及远程授权见 [14 Git-backed Wiki](14-git-backed-wiki.md)。
