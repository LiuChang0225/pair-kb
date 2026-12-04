# PAIR Knowledge — Product Specification v0.4

日期：2026-11-28 | 状态：产品目标及需求，不代表已实现功能

v0.3 增加产品形态、Cordis 原生插件、共享本地 Daemon、独立 MCP/CLI/Skill/REST 及 Standalone Model Provider；此前三引擎和证据目标不变。

## 1. 背景与愿景

Agent 工作时反复阅读资料；企业知识散落在文件夹、Confluence、SharePoint 等平台。普通 RAG 的分块缺少系统性组织；跨文档实体关系和任务成果难以沉淀。PAIR Knowledge 让知识可查找、可理解、可关联、可积累、可追溯。面向个人、项目、领域及共享企业知识，提供同一套人机协作工作台。

**Knowledge that grows with every task.**

## 2. 产品边界与原则

| PAIR Harness | PAIR Knowledge |
|---|---|
| Agent Runtime、规划、执行、Session/Memory | 原始资料、知识生命周期、解析与分块 |
| Models、Skills、MCP Client、Plugins、Sandbox | RAG、LLM Wiki、Neo4j / GraphRAG |
| 身份、执行权限、任务交付 | 证据、版本、后台知识任务、知识接口 |

后台编译/抽取可以使用 LLM；不再运行独立通用 Agent。去除 WeKnora Chat/Session/Agent/Sandbox/Skills/Browser/Multi-Agent/IM/Widget 等重复平台功能；保留数据同步和知识任务。

Reuse First：先确认上游是否已有、Lite 是否可运行、依赖及改造成本。One Source, Multiple Representations：一次解析，共享原文、文档版本与 Chunk。Evidence-first：派生知识不可覆盖原始事实。Lightweight by Default：默认精简本地部署，Neo4j 为核心图谱基础设施。Human-Agent Collaboration：自动编译与专家审阅结合。

## 3. 产品需求

| ID | 模块 | 目标需求 |
|---|---|---|
| KB-001 | Library | 知识库 CRUD、归档、目录、标签、批量/文件夹导入、原文和解析预览、Chunks、重新解析、版本、导入导出、Project 绑定 |
| KB-002 | Sources | 文件/目录、URL、Confluence、Notion、GitLab，后续 SharePoint、Polarion、RV&S；同步范围、认证、增量、删除、重复识别、ACL、日志和恢复 |
| KB-003 | Document Pipeline | 可插拔 Parser、OCR、图片理解、Fast/High Fidelity/Custom、复杂表格及跨页、版面和来源定位、解析失败重试 |
| KB-004 | RAG | FTS、Vector、Hybrid、RRF、Rerank、父子分块、过滤、上下文补全、跨库及可选多模态检索；返回证据而非独立聊天回答 |
| KB-005 | Wiki | 自动编译、目录与 Index、摘要、实体、概念、综合、对比页面；双向链接、合并去重、原文引用、增量维护、编辑/版本/回滚/Lint |
| KB-006 | Graph | 实体/关系抽取、Neo4j、可视化探索、图谱增强召回、来源追踪；Canonical Entity、受控多跳、Ontology、人工确认 |
| KB-007 | Explorer | Wiki Graph / Entity Graph / Evidence Graph，支持筛选、邻居扩展、路径及跨视图跳转 |
| KB-008 | Lifecycle | 文档版本、三引擎状态、幂等入库、差量更新、失效引用处理、回滚与修复 |
| KB-009 | Agent Integration | Provider、原生工具、Project 绑定、知识选择器、引用、上下文发现和知识写回 |
| KB-010 | UI | PAIR 原生工作台，Knowledge Hub、Library、Wiki、Graph、Search、Sources、Jobs、Settings |
| KB-011 | Reliability | 失败恢复、权限、数据一致性、可观测性、备份/导出、模型索引版本 |
| KB-012 | Enterprise | 远程共享服务、集中权限、企业数据同步、可扩展存储及 ReqPilotX 证据接入 |
| KB-013 | Product Modes | PAIR Knowledge 为首要 Cordis 原生插件；PAIR KB 独立运行；未来企业服务使用统一 Provider |
| KB-014 | Shared Daemon | 每 OS 用户/Data Home/Profile 单实例，安全发现、并发启动、健康、租约、独立于客户端退出 |
| KB-015 | Universal Integration | REST、SDK、CLI、MCP STDIO/HTTP、Skill；真实 Codex/Copilot 接入 |
| KB-016 | Standalone Models | 独立模型配置和凭证，可选 PAIR Gateway；能力状态、无静默回退 |
| KB-017 | Integration UX & Grants | 客户端独立授权、Profile/KB scope、只读/提案/管理；Integrations 页与连接测试 |
| KB-018 | Distribution | 同一 Monorepo 发布 Core、Cordis Plugin、SDK/UI、Skill；兼容检测、安装、升级、保留知识资产 |
| KB-019 | Git-backed Wiki | 本地 Git Markdown Vault、按批次快照与 Auto Commit、跨页 Diff、历史和标签、分支及审阅合并 |
| KB-020 | Knowledge history lifecycle | 受控恢复/导入、Obsidian 导出、版本/证据映射、并发及失败恢复、历史 ACL 和可选授权远程同步 |

### Git-backed Wiki

保留 WeKnora 原生页面级历史；新增本地 Git 管理整个 Wiki 的 Markdown Vault（默认启用，受 KB 策略约束）。一次知识入库或批准更新形成逻辑批次快照。Git 分支是知识提案，不直接修改 live SQLite；接受后由 API 创建新修订并协调派生索引。远程同步默认关闭，不把 Git 快照视为整库备份。详见 [14 Git-backed Wiki](14-git-backed-wiki.md)。

### 产品形态与共享服务

PAIR Knowledge 是首要用户入口，由 PAIRNEW 随版本内置并默认启用 Cordis 原生插件，提供完整知识工作台及原生 Agent 工具；不要求另装插件或手动起服务。独立开发与发布边界见 [ADR-0004](adr/0004-independent-delivery.md)。PAIR KB 同时作为独立本地服务，不需要 PAIR 安装或启动；Codex、GitHub Copilot 及其他 Agent 可通过 MCP、CLI、REST 访问。一个 Profile 的服务与数据默认共享，各客户端单独授权。Standalone Model Provider 保证脱离 PAIR 仍能处理知识；PAIR Gateway 仅是可选模型来源。企业共享服务为未来扩展。完整形态见 [09 Product Modes](09-product-modes.md)，宿主、服务与通用接口见 [10](10-cordis-plugin-spec.md)、[11](11-daemon-lifecycle.md)、[12](12-agent-integration.md)。

### Library 与知识范围

Personal / Project / Domain / Shared。知识库可绑定 PAIR Project。支持每个知识库的 Parser、Embedding、Rerank、Wiki、Graph 模型及策略配置。保存原始文件、解析结果及索引，不仅保存分块。用户可重新选择解析引擎。

### 数据来源

第一批优先本地文件、目录和上游已有 Connector。支持 PDF、DOCX、XLSX、PPTX、Markdown、TXT、CSV、JSON、图片、网页，音频 ASR 按需扩展。复杂文档处理效果取决于 Parser 实测，不保证所有格式或版面无损解析。SharePoint 等新增 Connector 后续验证接口及权限。

### 三种知识表达

- RAG：定位具体原文和证据。用户/Agent 可以直接查找原文、读取上下文。
- Wiki：自动跨文档编译为主题化 Markdown 页面，形成目录、索引、链接、别名及原文引用。
- Knowledge Graph：从原文抽取实体及语义关系，通过 Neo4j 查询和 GraphRAG 增强召回。与 Wiki Graph 的页面链接不同。

### 生命周期

新增：识别文件→保留版本→解析及分块→RAG/Wiki/Graph 各自处理→统一关联→可用状态。

修改：新建版本，比较内容，更新受影响索引/页面/关系，维护旧版本、来源与待复核状态。

删除：移除失效索引，撤销当前来源，保留仍有其他证据支持的知识；标记失去全部有效证据的对象。处理与其他任务并发的情况。

人工确认内容不能被自动编译无条件覆盖；冲突以更新提案形式交付。区分原文明确陈述、模型推断及人工确认。

## 4. 典型使用场景

### IRPS 工程领域知识库（示意）

输入：产品规格、PCB 设计规范、目标轮设计指南、DFMEA、DVP&R、仿真及试验报告、Lessons Learned。

Wiki：产品架构（PCB、目标轮、壳体、线圈）；物理原理（电磁耦合、信号解调）；工程设计（Air Gap、公差链、材料）；验证（精度、温漂、EMC）；失效与经验。

Graph：产品包含零件、需求约束参数、试验验证需求、参数可能影响性能。具体技术关系必须由实际原文支撑，示例不构成已验证因果结论。

Agent 任务：根据新项目规格及历史知识分析设计风险并生成验证计划。Agent 先浏览 Wiki，查询实体关系，再读取原文证据，调用工程 Skill 并生成 DVP&R，人工确认后写回新知识。

## 5. 非功能要求

- 数据可靠性：不可变版本、来源、模型和索引版本；失败状态真实，支持部分可用。
- 数据安全：服务端授权、来源权限及派生知识 ACL、敏感凭证管理、数据外发控制及审计。
- 可恢复性：幂等、重试、重启恢复、备份、重建、跨库一致性修复。
- 可观测性：Parser、各阶段耗时、真实任务状态、模型调用及 Token 消耗、图谱写入及错误。
- 可扩展性：Parser、模型能力、存储、Connector、Wiki Compiler、Graph Extractor 均通过明确接口扩展。

## 6. 范围与状态

三大知识引擎、PAIR 原生 Cordis 插件及独立本地 Agent 接入均是 v1.0 核心能力。可独立配置每个知识库的引擎开关，不代表 Graph 是边缘功能。本文定义目标，详见 [上游矩阵](02-upstream-capability-matrix.md) 及 [验收计划](07-roadmap-acceptance.md)。

v0.4 增加 Git-backed Wiki 为首版正式产品需求：本地快照、历史/Diff、分支与审阅、受控恢复及 Vault 导出；远程 Git 同步必须可选且获授权。Git 操作的具体发行节奏见 [验收计划](07-roadmap-acceptance.md)。
