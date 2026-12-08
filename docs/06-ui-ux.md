# PAIR Knowledge — UI / UX 规格

目标：融入 PAIR 原生工作台，参考 Cursor 的克制专业感和 Obsidian 的知识探索体验，不嵌入完整 WeKnora UI，不做传统后台大屏。所有线框、示例资料及节点均为设计示意，非已实现页面。

## 1. 信息架构与视觉规范

沿用 PAIR 现有 Activity Bar、图标、主题、字号和布局；Knowledge 为一级导航。深/浅主题一致，使用细边框、清晰层级、克制强调色；避免无意义的大统计卡片。可折叠、可拖动的知识 Sidebar（建议 240–280px）和 Inspector（300–360px），主区自适应。实际 PAIR 导航及组件需检查仓库后对齐。

```text
PAIR Activity Bar | Knowledge Sidebar | Main Workspace          | Inspector
Agent             | Select KB         | Overview Library Wiki  | Properties
Projects          | Project/Personal  | Graph Search           | Relations
Knowledge ●       | Tree / Filters    | Sources Jobs Settings  | Evidence
Skills / Plugins  |                    |                        | History
Models / Settings |                    |                        | Review
```

主导航：Overview、Library、Wiki、Graph、Search；Sources、Jobs、Integrations、Settings 为次级入口。初始进入 Knowledge Hub，选择 KB 后进入 Knowledge Workspace。顶部全局搜索、KB 切换、导入、新建、服务状态；底部可显示 KB Core/SQLite/Neo4j 实际健康状态。键盘、焦点、可访问性、响应式折叠侧栏与分屏作为 UI 基本要求。

## 2. Knowledge Hub / Overview

按 Personal / Projects / Domain / Shared 分类展示知识库；每行名称、简介、文档/Wiki/实体数量、更新时间、RAG/Wiki/Graph 状态。快速操作新建、导入、选择本地或远程。显示不可用原因，不将缺失数据视为 0。选中 KB 进入对应工作台（而不是所有卡片跳转固定示例库）。

### New KB Wizard

1. Basic Info：名称、简介、领域、范围。
2. Data Sources：文件、目录、企业数据源、稍后导入。
3. Engines：分别启用 RAG、LLM Wiki、Knowledge Graph；完整 KB 默认三引擎，允许仅 RAG 的轻量实例。
4. Models & Parsing：推荐配置及高级设置；分别选择 Embedding、Rerank、Wiki、Graph、VLM 和 Parser。
5. Build：说明处理范围、模型调用、服务可用性、数据外发；仅在实际可估算时显示时间或成本。创建后进入真实 Jobs。

## 3. Library — 原始资料工作台

```text
+ Upload  | Filters | Reparse | Reindex | Rebuild Wiki | Rebuild Graph
┌───────────────┬───────────────────────────────────┬───────────────────┐
│ Documents     │ Original | Parsed | Chunks        │ Document details  │
│ ▸ Design      │ Related Knowledge | History       │ Source / version  │
│   Spec.pdf    │                                   │ Parser            │
│   Guide.docx  │ PDF / file preview; locate source │ RAG / Wiki / Graph│
│ ▸ Validation  │                                   │ Related pages     │
│   DFMEA.xlsx  │                                   │ Entities / links  │
└───────────────┴───────────────────────────────────┴───────────────────┘
```

左栏：目录、标签、类型及数据源过滤。主区文档列表、原文/解析结果对照、Chunks、派生知识、版本历史。右栏属性、来源、Parser、版本、三引擎状态、Wiki/实体关联。支持指定文档及指定引擎重建，失败定位、版本比较、文件原文跳转。具体 PDF bbox 能力按解析器实测，不能虚构精确坐标。

## 4. Wiki — 知识编译与浏览核心页

```text
IRPS Engineering / Design / Air Gap                        [Read | Edit | Diff]
┌──────────────────┬────────────────────────────────┬───────────────────┐
│ WIKI EXPLORER    │ Air Gap                         │ Related | Entities│
│ Index            │ Concept · revision / review    │ Sources | History │
│ Document Summary │                                │ Review            │
│ ▸ Architecture   │ Definition                     │                   │
│ ▸ Principles     │ Markdown text and figures      │ Backlinks         │
│ ▾ Design         │ Design considerations          │ → Target Wheel    │
│   Target Wheel   │ [[Target Wheel]] [[Tolerance]] │ → Tolerance       │
│   Air Gap ●      │                                │                   │
│ ▸ Validation     │ Sources [1] [2]                 │ [Open original]   │
└──────────────────┴────────────────────────────────┴───────────────────┘
```

左侧全局 Index、Document Summaries、自动分类、自定义目录、最近访问、搜索和标签；优先使用上游 Folder Tree / Wiki Index。中央为 Markdown reader/editor，支持正文、公式、表格、图片、WikiLink、引用编号、分屏预览、Diff、revision、Markdown 导出；保证合理阅读宽度。

右侧 Related（OutLinks/Backlinks）、Entities（局部图谱）、Sources（文档及 Chunk）、History、Review。点击 WikiLink 打开对应页面；点击来源打开分屏原文定位；点击实体进入 Graph 并聚焦。自动更新与人工确认状态可区分；冲突显示提案及差异，而非覆盖页面。

## 5. Graph — Unified Knowledge Explorer

```text
[Wiki Graph] [Entity Graph ●] [Evidence Graph]   Search entity / Filters
┌───────────────────────────────────────────┬──────────────────────────┐
│              (Target Wheel)               │ Entity: Air Gap          │
│                  │ affects?               │ Type / aliases           │
│ (Thermal) ───── (Air Gap) ─── (Accuracy)   │ Description              │
│                  │                         │ Related Wiki             │
│              (PCB)                         │ Neighbor entities        │
│                                           │ Source evidence          │
│ [+] [-] [Fit] [Layout] [Expand] [Path]     │ [Open Wiki] [View source]│
└───────────────────────────────────────────┴──────────────────────────┘
```

- **Wiki Graph**：节点是文章，边是页面链接；复用原生 Wiki Graph API。支持 Global / Ego Graph、页面类型/目录过滤、搜索、链接高亮、打开页面，体验参考 Obsidian。
- **Entity Graph**：节点实体、边语义关系及方向；初期使用 Neo4j graph-search，一跳按需展开；增加类型/关系/证据筛选、邻居扩展/折叠、布局、受控路径；待后端扩展后才开放多跳。区分文档实体与 Canonical Entity。
- **Evidence Graph**：节点含 Wiki Page、Entity、Relationship、Document、Chunk；边含 cites、supports、extracted_from、describes 等；追溯原文与反向查询派生对象。新增能力。

Inspector：实体名、别名、类型、描述、Wiki、邻居、来源、证据、Review；选中边展示端点、关系类型、描述、直接证据及原文陈述/模型推断/人工确认。不能只有装饰性力导向图。图谱以按需加载和节点上限为默认，避免大型库全部渲染。评估 Cytoscape.js、Sigma.js + Graphology，以真实节点规模、布局时间、WebGL、交互性能选型。

## 6. Search / Retrieval Lab

默认统一搜索，结果按 Documents / Passages / Wiki Pages / Entities 分组，显示匹配内容、KB、来源及关联知识；可打开原文、Wiki、图谱，加入 Agent Context。

Advanced / Retrieval Lab：横向对比 Keyword、Vector、Hybrid、Rerank、Wiki、GraphRAG；Top-K、过滤、阈值、模型、召回及重排结果、耗时、截断、引用；保存测试 Case 及预期证据。支持 Recall@K、MRR、nDCG（基于真实标注），不把不同方法原始分数当统一准确率。

## 7. Sources / Jobs / Settings

**Sources**：Connector 类型、状态、同步范围、上次同步、数量和新增/修改/删除、权限与错误；支持手动同步、周期、暂停恢复。目录监测处理重命名、移动、删除及重复文件。

**Jobs**：文档、阶段、Parser、真实模型调用、分块/页面/实体数、错误、重试、最近更新。单文档各引擎状态独立，支持 Partial Ready；展示真实已知计数与进度，未知使用阶段/indeterminate，不能捏造百分比。支持可取消任务、暂停后续任务、重试与恢复；说明不可撤回的外部请求。

**Settings**：普通/高级分层。默认 Parser、知识引擎、各模型、Wiki 自动更新、图谱配置；高级 Chunk Size/Overlap、Parent-child、Top-K/阈值、Wiki Granularity、Ontology Schema、并发、存储目录、Neo4j、数据外发。权限和凭证复用 PAIR。危险操作如重建索引、删除、导出提示影响范围。

## 8. Agent 联动

输入框 `@Knowledge` 选择 KB、文档、Wiki、实体；Context Chip 可查看/移除范围。对话引用卡片点击定位对应内容。Agent 工具调用按实际检索引擎展示，返回可用、不可用、无结果、部分完成等明确状态。Agent 写回在 Review 工作台接受、修改接受或拒绝，查看引用及 Diff。

## 9. UI 验收

真实服务驱动各页：新建→导入→查看阶段→原文→Wiki→Entity→Evidence→原文；搜索三引擎并对比真实结果；Neo4j 停机时 Graph 不可用而 RAG/Wiki 正常；更新来源后展示新版本及变化；审阅写回；权限拒绝；空/错误/加载状态。交互按钮必须真实工作，不将低保真原型、虚构图谱或静态图当交付。

## 10. Integrations — 外部 Agent 接入管理（v0.3）

```text
Knowledge / Integrations                    [Profile: default]
┌─────────────────────────────────────────────────────────────┐
│ Local Knowledge Service · endpoint / version / instance ID │
│ RAG: actual state | Wiki: actual state | Graph: actual state│
│ [Doctor] [Service settings] [View jobs]                     │
├─────────────────┬───────────────────────────────────────────┤
│ Clients         │ Client: Codex                             │
│ PAIR (native)   │ Profile / allowed knowledge bases        │
│ Codex           │ Access: Read | Read + Propose | Admin*   │
│ GitHub Copilot  │ MCP transport: stdio / remote HTTP       │
│ Other Agent     │ Setup command / configuration            │
│ + Register      │ [Copy config] [Test connection] [Revoke] │
│                 │ Skill installation / last actual activity│
└─────────────────┴───────────────────────────────────────────┘
* Admin is separately authorized and never the default.
```

服务状态：实际 Core/daemon、版本、Profile、API、MCP、RAG/Wiki/Neo4j、模型与 Parser 可用性，附错误及诊断。外部客户端：选择 Codex / GitHub Copilot / Generic MCP / CLI，登记、授权知识库及权限；生成实际匹配 Profile/grant 的配置（不展示明文长期密钥）、复制及测试。支持撤销、轮换、最近真实连接/调用记录与 Skill 指引。不能把复制命令或静态客户端图标当作连接成功，也不能让权限 UI 与后端实际授权不一致。

安装/启用插件时检查已有服务与数据目录；Core 版本不兼容时明确升级路径，显示其他连接与正在处理任务；停用插件不停止其他客户端。模型配置支持 Standalone / PAIR Gateway 两种来源，宿主关闭后明确能力变化，不静默切换。

附加验收：在无 PAIR 时启动外部 Agent 并导入；打开 PAIR 后显示同一知识库及真实服务实例；外部 Agent 提案在 UI 可审阅；关闭 PAIR 后外部 Agent 仍可访问；撤销 grant 后立即或按明确协议失效；独立模型、Neo4j 及 Profile 隔离验证。

## 11. Version Control — Git-backed Wiki（v0.4）

Wiki 工作台新增 Version Control，亦可从 Knowledge 导航或页面 History 进入。页面级 revision 保持原有编辑、Diff、回滚入口；知识库级 Git 历史展示一次入库/批准变更影响的所有页面。

```text
Wiki / Version Control          [Local history] [main] [Tag baseline]
┌──────────────────┬──────────────────────────────┬────────────────────┐
│ Commit history   │ Changed pages / Diff         │ Snapshot inspector │
│ ○ Ingest report  │ Air-Gap.md                M │ Commit / batch ID  │
│ │ 5 pages        │ Target-Wheel.md           M │ Author / source    │
│ ○ Review update  │ index.md                  M │ Evidence / jobs    │
│ ○ Initial Wiki   │ Before | After               │ Engine status      │
├──────────────────┴──────────────────────────────┴────────────────────┤
│ Proposals | Compare | Review | Accept / Reject | Restore | Export    │
└──────────────────────────────────────────────────────────────────────┘
```

以上是目标线框，非运行数据。左侧时间线按真实 commit/branch/tag，展示变更类别、提交者、时间、受影响页面数；中间查看实际文件及知识正文 Diff，支持定位来源；右侧展示 revision、batch、evidence、审阅与各引擎状态。支持 Knowledge Branch 提案、冲突与审批、基线 Tag、恢复预览、新版本提交、Obsidian Vault 导出。Settings / Integrations 提供本地 Git 状态、保留策略、远程地址/授权、同步/冲突/错误，默认不连接远程。历史访问与导出必须授权；无权访问的 Git 旧内容不得出现在 Diff、搜索、图谱或客户端响应中。不可把 Git commit 成功当作 RAG/Neo4j 恢复成功。详见 [14 Git-backed Wiki](14-git-backed-wiki.md)。

## 12. Wiki / Graph 精细度专项验收基线（2026-12-08）

参见 [源码级对标报告与独立 HTML 验收样板](acceptance/wiki-graph/README.md)。该基线使用合成工程知识数据，明确区分 GitHub 可见源码、本机待核查实现、历史验收及交互原型；不替代真实服务、正式签包及性能验收。实施时优先复用现有业务能力、WeKnora 算法与宿主共享组件，不重复建设。

## 13. 全量知识库 UI/UX 验收基线（2026-12-08）

[全量 Knowledge Workspace 交互验收样板与实施矩阵](acceptance/workspace/README.md) 将 Hub、Overview、Library、入库、Jobs、Wiki、Graph、Search / Retrieval Lab、Sources、History、Integrations 与 Settings 统一为一套工作台。保留 Wiki/Graph 专项样板和原有能力；合成资料、版本、证据和上下文共用稳定 ID。生产必须复用已有真实服务与宿主组件，在实际签包上执行 AC-01–20，不以离线 UI 测试代替真实功能验收。
