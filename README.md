# PAIR KB · PAIR Knowledge

> **Build knowledge once. Use it with any agent.**  
> One Knowledge Space for Humans and Agents.

PAIR Knowledge 是 PAIR Harness 的原生知识工作台，以 **Cordis 原生插件** 作为首要产品形态。PAIR KB 是独立、可在本地启动的知识服务，为 PAIR、Codex、GitHub Copilot 及其他兼容 Agent 提供同一份可持续维护的知识资产。

基于 [Tencent WeKnora](https://github.com/Tencent/WeKnora) 的成熟知识技术，保留 RAG、LLM Wiki、Neo4j Knowledge Graph / GraphRAG，去除重复的通用 Agent Runtime、Chat、Session、Skill 管理、Sandbox 和独立应用平台。

**项目状态：双入口与独立交付规划 v0.5 · 2026-12-04。本地 Wiki 建库 Skill 已发布 v1.0；本仓库的独立服务与完整 Cordis 插件尚未交付。**

本仓库维护知识核心和两个入口，独立开发与发版；PAIRNEW 固定引用验收通过的插件和运行时版本，不等待本仓库重构。详见 [ADR-0004](docs/adr/0004-independent-delivery.md)。

## 产品形态

| 形态 | 面向用户 | 交付 |
|---|---|---|
| **PAIR Knowledge**（首要产品） | PAIR 用户 | Cordis Plugin、原生 Library / Wiki / Graph / Search / Integrations、Agent Tools |
| **PAIR KB**（独立本地服务） | Codex、GitHub Copilot、其他 Agent | 本地 Daemon、CLI、MCP、Skill、REST API |
| PAIR KB Server（后续） | 企业与团队 | 远程共享知识库、Connector、ACL、集中部署 |

一个知识内核，多种客户端；PAIR 插件并非知识内核的运行前提。同一 OS 用户、同一 Profile 下默认共用一个 Daemon 和同一数据空间，客户端仍需各自授权。

## 系统架构

```mermaid
flowchart TB
    subgraph HOST["PAIR · primary product"]
        UI["Knowledge Workspace"]
        AG["PAIR Agent / Skills"]
        CP["Cordis Knowledge Plugin"]
        UI --> CP
        AG --> CP
    end
    subgraph EXT["External agents"]
        CX["Codex"]
        CO["GitHub Copilot"]
        OT["Other MCP / CLI clients"]
    end
    CX --> MC["MCP Bridge"]
    CO --> MC
    OT --> MC
    OT --> CLI["CLI"]
    CP --> SDK["TypeScript SDK"]
    SDK --> API
    MC --> API
    CLI --> API
    subgraph KB["PAIR KB · shared local daemon"]
        API["Knowledge API v1 · Auth / Scope / Capability"]
        API --> R["RAG"]
        API --> W["LLM Wiki"]
        API --> G["Knowledge Graph / GraphRAG"]
        R --> E["Unified knowledge and evidence"]
        W --> E
        G --> E
        E --> IN["Ingestion · Version · Jobs · Recovery"]
        R --> MODEL["Model capability adapter"]
        W --> MODEL
        G --> MODEL
        E --> SQ["SQLite · FTS5 · sqlite-vec"]
        E --> N["Neo4j"]
        IN --> F["Raw files / connectors / parser"]
    end
    MODEL --> MP["Standalone providers"]
    MODEL --> PG["Optional PAIR Gateway"]
    classDef pair fill:#dbe4ff,stroke:#6178c4,color:#172554
    classDef engine fill:#dbeafe,stroke:#4782c5,color:#17365b
    classDef storage fill:#e5f2eb,stroke:#669a83,color:#184134
    class UI,AG,CP,SDK pair
    class API,R,W,G,E,IN,MODEL engine
    class SQ,N,F storage
```

[查看完整架构图集：产品形态、共享 Daemon、Cordis 插件、模型路由、知识摄入、Profile、分发与多客户端](docs/13-architecture-diagrams.md)。

## 三大核心知识引擎

| RAG · Find | LLM Wiki · Understand | GraphRAG · Connect |
|---|---|---|
| 全文、语义、混合检索、重排、原文证据 | 跨文档知识编译、Markdown、目录、Index、WikiLink、Backlinks、版本 | Neo4j 实体关系、图谱检索、证据关联、Canonical Entity、受控关系探索 |

三引擎共享原始资料、版本、Chunk 和证据；Wiki Graph 是页面链接图，不等于 Neo4j Entity Graph。PAIR 在二者之外新增 Evidence Graph，实现来源、知识页面和实体关系的双向联动。

```mermaid
flowchart LR
    S["Raw sources"] --> P["Parse once / chunk / version"]
    P --> R["RAG index"]
    P --> W["Wiki pages + links"]
    P --> G["Neo4j entities + relations"]
    R --> E["Shared evidence IDs"]
    W --> E
    G --> E
    E --> X["Human & Agent workspace"]
```

## Git-backed LLM Wiki

在 WeKnora 原有数据库页面历史之上，PAIR KB 新增本地 Git-backed Markdown Vault。一次知识编译、人工修改或审核通过的 Agent 更新形成可追踪的多页面快照，支持历史、Diff、知识分支、Review/Merge、Tag、受控恢复及 Obsidian 导出。

```mermaid
flowchart LR
    DB["SQLite · live Wiki and revisions"] --> O["Snapshot job"]
    O --> V["Markdown Vault"]
    V --> G["Local Git · commits / tags"]
    G --> P["Branch / review / controlled import"]
    P --> DB
    G -. authorized opt-in .-> R["Approved Git remote"]
```

本地 Git 默认开启（受知识安全/保留策略约束），远程同步默认关闭。SQLite 仍是运行时权威数据源；Git 快照不是 RAG、Neo4j 和原始资料的完整备份。详细设计见 [Git-backed Wiki](docs/14-git-backed-wiki.md)。

## 本地 Wiki 建库

[PairKB Wiki Builder v1.0](skills/pairkb-wiki-builder/SKILL.md) 将本地资料编成带原文引用的 Markdown Wiki，支持增量导入和来源版本保留。发布前先逐项补查缺口，再回读原文核验。`publish` 检查复核记录和 Git 暂存内容，并提交已核验的内容。加载该 Skill 后，在支持 Agent Skills 的客户端调用 `$pairkb-wiki-builder`。本地建库脚本依赖 Python 3.9 或更新版本及 Git。

> 用 `$pairkb-wiki-builder` 把这个目录里的规格书、DFMEA 和试验报告建成知识库，保留原文版本并校验关键引用。

回归测试使用合成资料和临时 Git 仓库。在仓库根目录运行 `python -m unittest discover -s tests -v`。用例覆盖首次发布、增量修订、旧版引用、漏审缺口、过期复核、暂存差异、换行转换和失败重试。

## 计划中的使用方式

**PAIRNEW 用户**：Knowledge 插件随产品打包、默认启用，不另行安装、起服务或填本地端口。进入知识库后选择或初始化 Profile，配置所需模型并导入资料；随后浏览 Wiki、图谱、原文证据，或在会话中引用。兼容的已有服务和知识资产通过正式授权复用。

**外部 Agent 用户**：独立安装 PAIR KB 后，通过 CLI 初始化、启动、诊断及管理知识，再注册 MCP 或加载 Knowledge Skill。以下是规划命令，当前尚不可执行：

```bash
pairkb init
pairkb doctor
pairkb start
pairkb kb list --json
pairkb ingest ./design-spec.pdf --kb engineering --json
pairkb search "Air Gap" --kb engineering --json
pairkb wiki index --kb engineering --json
pairkb graph neighbors "Air Gap" --kb engineering --json
pairkb mcp stdio --profile default
```

Codex 目标接入示例（安装二进制并完成客户端授权后）：

```bash
codex mcp add pairkb -- pairkb mcp stdio
```

Copilot 和其他 Agent 通过对应版本的 MCP 配置注册同一 stdio server，或使用 Streamable HTTP / CLI；详细说明及授权边界见 [Agent Integration](docs/12-agent-integration.md)。知识服务的模型凭证独立配置或经授权复用 PAIR Gateway，不默认继承 Codex/Copilot 订阅额度。

## 目标代码组织

```text
pair-kb/
  engine/                         # WeKnora-derived Go Core / daemon / API / CLI / MCP
  packages/
    cordis-plugin-knowledge/      # PAIR 原生插件
    knowledge-sdk/                # TypeScript API client
    knowledge-ui/                 # 原生工作台组件
  skills/
    pairkb-wiki-builder/          # 本地 Markdown Wiki 建库 Skill
    pair-knowledge/               # 计划中的知识服务使用策略
  integrations/                   # Codex / Copilot / generic MCP
  packaging/                      # macOS / Windows / Linux
  tests/                          # 真实三引擎、多客户端及回归测试
  docs/
  AGENTS.md
```

以上是目标布局；现有 Go 上游包结构及 internal 访问边界应保留，不为实现此树强行重写源码。

## 产品与开发文档

| 文档 | 内容 |
|---|---|
| [01 Product Specification](docs/01-product-spec.md) | 产品目标与需求编号 |
| [02 Upstream Capability Matrix](docs/02-upstream-capability-matrix.md) | WeKnora Lite 能力、复用与改造范围 |
| [03 Architecture](docs/03-architecture.md) | Knowledge-only 内核、部署及数据一致性 |
| [04 Knowledge Engines](docs/04-knowledge-engines.md) | RAG、Wiki、Neo4j、统一实体及证据 |
| [05 Provider API](docs/05-provider-api.md) | API、工具及 PAIR 接入 |
| [06 UI / UX](docs/06-ui-ux.md) | 原生界面、线框及交互 |
| [07 Roadmap & Acceptance](docs/07-roadmap-acceptance.md) | WP0–WP6、验收与真实回归 |
| [08 References](docs/08-references.md) | 上游版本、源码、API 及待验证 |
| [09 Product Modes](docs/09-product-modes.md) | 双产品形态、Monorepo、安装与分发 |
| [10 Cordis Plugin](docs/10-cordis-plugin-spec.md) | 宿主集成、生命周期、UI、模型、工具 |
| [11 Daemon Lifecycle](docs/11-daemon-lifecycle.md) | 本地共享服务、Profile、并发、恢复、凭证 |
| [12 Agent Integration](docs/12-agent-integration.md) | MCP、CLI、REST、SDK 与 Skill |
| [13 Architecture Diagrams](docs/13-architecture-diagrams.md) | 全套 Mermaid 架构图及序列图 |
| [14 Git-backed Wiki](docs/14-git-backed-wiki.md) | 本地 Git、Vault、快照、分支、审阅、恢复及远程安全 |
| [ADR 0001](docs/adr/0001-knowledge-only.md) / [ADR 0002](docs/adr/0002-shared-daemon.md) / [ADR 0003](docs/adr/0003-git-backed-wiki.md) | 内核、共享服务与 Git-backed Wiki 决策 |
| [AGENTS.md](AGENTS.md) | 开发 Agent 约束 |

## Roadmap

| 工作包 | 验收目标 |
|---|---|
| WP0 | 实测 WeKnora Lite + SQLite + Wiki + Neo4j，锁定版本与 API |
| WP1 | Standalone Core：API、CLI、Daemon、Profile、独立模型 |
| WP2 | Universal Agent：MCP STDIO、HTTP、Skill、真实 Codex/Copilot 验收 |
| WP3 | PAIR Native：Cordis 插件、完整工作台、Project 与权限 |
| WP4 | Unified Multi-client Knowledge：三引擎联动、实体、证据、增量、写回与 Git 知识快照/审阅 |
| WP5 | Packaging & Release：跨平台安装、版本兼容、升级、恢复、Git Vault 导出与可选远程同步 |
| WP6 | Enterprise：远程共享服务、企业 Connector、工程知识 |

WP0 是复用上游模块的验收门槛，不是 PAIRNEW 产品开发的前置。独立 Core / API 与 Cordis 适配可基于同一合同并行开发；两条线分别发布，只有组合验收通过的固定版本才能进入 PAIRNEW。

## 工程原则与状态

- 单一知识业务内核，单一通用 Agent Runtime（PAIR 自身；独立 KB 不含 Agent Runtime）。
- Neo4j 是核心图谱能力；不是 Wiki Graph 的可视化依赖。不可因 Lite 兼容性尚未验证而静默裁掉。
- 原始文档及版本不可变，所有派生知识应可追溯；图谱推断与原文陈述、人工确认区分。
- 真实部署、模型、检索、Wiki、Neo4j 和多客户端测试优先；禁止将 mock 或 UI 示例视为已交付。

当前已提供本地 Wiki 建库 Skill。知识服务和 Cordis 插件仍处于设计阶段。WeKnora Lite 的组合兼容性、现有 PAIR Cordis 宿主 API、外部 Agent 具体版本的注册方式及平台打包均待验证。上游许可证须保留；本项目许可证尚未选定。
