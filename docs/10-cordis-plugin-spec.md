# PAIR Knowledge · Cordis Native Plugin Specification

状态：目标接口与验收规范；完整插件未交付。包名和接口名仍待联调确认。默认内置、独立发布及依赖方向见 [ADR-0004](adr/0004-independent-delivery.md)。

## 1. 插件定位

建议包名 `@pair/plugin-knowledge`。PAIR 原生插件为首要产品入口：它消费独立 PAIR KB Core，不将 Core 编译进 Cordis Runtime，不复写知识算法。通过 Cordis 服务注入及生命周期机制提供统一 Knowledge Service 给 PAIR Agent 及其他插件。

```mermaid
flowchart TB
    H["PAIR host · Cordis"]
    H --> P["Knowledge plugin"]
    subgraph PL["Plugin responsibilities"]
        U["Native UI extension"]
        T["Native tools"]
        M["Model adapter"]
        A["Identity / permission adapter"]
        C["Project context and citations"]
        S["Service / install / settings manager"]
        K["Knowledge service facade"]
        U --> K
        T --> K
        C --> K
        S --> K
        A --> K
    end
    P --> U
    P --> T
    P --> S
    K --> SDK["Versioned SDK"]
    SDK --> KB["Independent pairkb daemon"]
    KB -. optional model calls .-> M
    M --> PG["PAIR Model Gateway"]
```

## 2. 宿主集成职责

| 组件 | 职责 |
|---|---|
| UI Extension | 注册 Knowledge 一级入口、路由、Library/Wiki/Graph/Search、Sources/Jobs/Settings/Integrations |
| Service Manager | 检查/安装受信任二进制、发现/启动指定 Profile、健康检查、兼容性诊断 |
| Native Tools | 动态注册已有知识工具及 capability，作用域绑定 |
| Model Adapter | 经授权复用 PAIR Model Gateway，声明 Embedding/Rerank/LLM/VLM 能力 |
| Identity / Permission | 宿主身份映射到服务端客户端授权；写入提案与审批 |
| Project Integration | 绑定 Knowledge Base 范围，提供 Context Selector / Context Chip |
| Citation Renderer | 原文、Wiki、Entity、Relation evidence 引用与跳转 |
| Plugin Settings | Core 安装版本、Profile、Remote Provider、模型、Neo4j、外部 Agent 授权 |

在实际开发中先核对 PAIR/Cordis 的 manifest、依赖声明、注入、生命周期、Tool registration、前端 slot/route、设置及权限 API。按 host 契约实现而非硬编码假想 API。插件可在 host 支持的前提下通过建议 `ctx.knowledge` facade 为其他插件（例如统计分析、Creo、ReqPilotX）提供服务。

```ts
// Design contract, not an existing host API.
interface KnowledgeService {
  capabilities(): Promise<KnowledgeCapabilities>
  listKnowledgeBases(): Promise<KnowledgeBase[]>
  search(input: SearchQuery): Promise<SearchResult>
  readDocument(input: DocumentRef): Promise<DocumentContent>
  readWikiPage(input: WikiRef): Promise<WikiPage>
  queryGraph(input: GraphQuery): Promise<GraphResult>
  ingest(input: IngestInput): Promise<Job>
  proposeUpdate(input: KnowledgeUpdate): Promise<Proposal>
}
```

对象类型由稳定 API schema 生成或定义；不得让 SDK 直接操作 SQLite/Neo4j 或绕过授权。

## 3. 生命周期契约

| 阶段 | 要求 |
|---|---|
| Built-in delivery | 随 PAIRNEW 封存已验收插件和固定 Core；验证完整性、API 与 schema；默认启用，不需要另行下载或手工启动；不重建已有 Profile |
| Enable | 检查 host 依赖；调用 ensureRunning(profile)；握手 API version、capabilities、grant；注册 UI 与工具 |
| Running | 共享 API；重连及健康监控；按引擎状态动态开放工具；Project scope、引用与提案 |
| Degraded | Core 不可用、Neo4j 或模型失联、版本不兼容分别显示；不要把不可用显示为空知识 |
| Disable | 注销本插件 UI、工具、模型适配、监听器及连接租约；不停止其他 Agent 的服务或任务 |
| Update | 检查插件/Core/API/schema 兼容，必要时走独立升级、备份及 drain；失败保留可恢复数据 |
| Uninstall | 清理插件自身配置/授权（按明确操作），不默认删除知识资产或卸载共享二进制 |

模型 Gateway 可能只在 PAIR 运行期间可用。插件关闭后需保留后台 Job 状态；只能使用预先获授权的独立 Provider，禁止静默切换。读取已编译页面与图谱可在对应存储可用时继续；向量查询及新编译可能需要模型。

## 4. UI 与外部 Agent

原生 Knowledge Workspace 详见 [UI/UX](06-ui-ux.md)。增加 Integrations 页：展示实际 Core、Profile、API/MCP、各引擎状态；管理 Codex/Copilot/Generic MCP 客户端 grant、KB scope、只读或读+提案、连接测试、复制实际配置与 Skill 安装指引。不能让界面选择权限却不在服务端执行。客户端连接状态通过实际握手/调用记录展示，不把复制配置当作已连接。

## 5. 验收

- 首次打开 PAIRNEW 即见内置 Knowledge，走真实三引擎；原生 Tools 和 UI 同一插件身份注册，不要求用户另行安装 Core。
- 退出 PAIR 或停用插件时外部 Agent 仍能访问共享知识（按已授权能力）。
- 重启插件发现同一 Profile，不产生第二套索引和 daemon；断线可重连。
- Project 授权、引用定位、写回提案、版本冲突及审批真实执行。
- 配置模型时区别 standalone 与 gateway，关闭 PAIR 后无未经许可的 provider fallback。
- 与 PAIR 实际 Cordis host 的 manifest、UI 入口、依赖、生命周期、权限及工具 API 对齐；不以 mock host 或静态 UI 作为完成依据。

## 6. v0.4 Wiki Version Control 集成

插件注册知识库级 Version Control UI、页面 revision/commit 交叉导航、Git history/diff、proposal branch、review/merge、tag、restore preview 及 Vault export。调用 SDK/Daemon，不直接在宿主执行 Git 写入或覆盖 live SQLite。权限、Profile、snapshot 状态、历史 ACL、远程授权和冲突由服务端执行，停用插件不影响后台快照和其他客户端。详见 [14 Git-backed Wiki](14-git-backed-wiki.md)。
