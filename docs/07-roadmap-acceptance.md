# 开发工作包与验收计划

状态：规划，所有执行结果待验证。需求 ID 见 [产品规格](01-product-spec.md)。

| 工作包 | 目标与交付物 | Gate |
|---|---|---|
| WP0 Upstream Capability Baseline | 锁定版本、编译 Lite、真实模型、SQLite、RAG/Wiki/Neo4j、Parser、API、恢复及资源报告 | 有真实测试证据及修订后的能力矩阵 |
| WP1 Knowledge Provider | PAIR Provider、API Client、原生知识工具、Project 绑定及引用 | Agent 无需 WeKnora Agent 即可读取知识 |
| WP2 Knowledge-only Core | 独立构建、精简装配/路由、模型与身份适配、服务生命周期 | 三引擎运行，不依赖 Redis/PostgreSQL/独立 UI/通用 Agent |
| WP3 Native Workspace | Hub、Wizard、Library、Wiki、Wiki/Entity Graph、Search、Sources、Jobs、Settings | PAIR 内完成真实知识管理 |
| WP4 Unified Knowledge Graph | Canonical Entity、Wiki/Entity Mapping、关系证据、Evidence Graph、受控多跳、Ontology | 跨视图双向导航与证据验证 |
| WP5 Lifecycle | 文档版本、增量、冲突/提案、写回、Vault、备份/恢复 | 更新后不产生失效引用、错误合并或无来源的高可信知识 |
| WP6 Enterprise | Confluence、SharePoint、Polarion、远程 KB、ACL、ReqPilotX 及工程 Skill | 统一 Provider、真实权限与企业应用验收 |

WP4 的核心跨视图映射和证据追踪、WP5 的基础增量与可靠性要求属于 v1.0；高级工程 Ontology、复杂多跳和企业扩展可分阶段，不能将三引擎本身延后为可选功能。

## WP0 具体测试与记录

- 验证 release/tag 对应完整 commit SHA、许可证与锁定依赖；记录环境 OS/架构、构建标签、命令、版本和日志。
- 构建 Lite；确认 SQLite/FTS5/sqlite-vec，初始化并升级数据库；检查服务实际依赖和进程。
- 使用真实授权或合成 PDF、DOCX、Markdown，配置真实 Embedding 和 LLM，验证解析/Chunks/原文、全文/向量/Hybrid/Rerank；记录返回字段和错误。
- 开启 Wiki：验证自动生成、目录、Index、页面类型、引用、双向链接、版本、回滚、Lint、增量、pending operations 及关机恢复。
- 连接真实 Neo4j + APOC：知识库级配置、抽取、写入、实体/关系/来源、graph-search 查询边界；同名实体及关系证据语义验证。
- 验证 Lite + Wiki + Neo4j 同时运行，不假设 Standard 文档能力等价；记录资源占用、Parser Worker 依赖、失败恢复、重启与模型限流。
- 用复杂 PDF 表格、扫描页、图文混排、跨页内容评估不同 Parser；记录定位质量、失败页、限制，不承诺未测准确率。
- 检查官方资料与源码路径、HTTP 方法、输入输出、授权、分页；修订 `02-upstream-capability-matrix.md` 和 `08-references.md`。

WP0 交付：实际构建命令、版本、API Contract、矩阵、样本及哈希、真实运行日志、依赖图、资源报告、已知限制。Mock 只适合单测，不作为真实集成验收。

## v1.0 最低验收

| ID | 检查 | 通过标准 |
|---|---|---|
| AC-01 | Runtime | PAIR 自动管理独立 KB Core；无独立 WeKnora Agent/Chat/Session/Sandbox/前端运行；本地无 Redis/PostgreSQL |
| AC-02 | Library | 原始文档及版本保留，实际预览/解析/Chunks，失败真实展示 |
| AC-03 | RAG | 真实全文、向量、混合检索及重排返回正确来源；可读取上下文 |
| AC-04 | Wiki | 自动生成摘要、实体、概念、目录、Index、双向链接、图谱、编辑、版本与回滚 |
| AC-05 | Graph | 真实 Neo4j 实体/关系抽取、写入、查询、图谱探索和 GraphRAG 召回；来源可追溯 |
| AC-06 | Unified Explorer | Wiki/Entity/原文之间实际跳转，基础实体映射及关系证据，不混淆 Wiki Graph 与实体图谱 |
| AC-07 | PAIR Integration | 原生 Knowledge UI、Project scope、Agent 工具、引用卡片和写入权限 |
| AC-08 | Lifecycle | 新增、更新、删除后同步三引擎；失效证据被标记；人工确认知识受保护 |
| AC-09 | Recovery | 应用退出/重启、模型限流、Neo4j 故障、跨库写失败可重试或修复，状态真实 |
| AC-10 | Data security | 服务端 ACL、模型外发策略、派生知识防泄露、凭证管理 |
| AC-11 | Migration/Backup | SQLite 初始化升级、恢复及索引重建、模型索引版本；备份含原文/Neo4j/配置 |
| AC-12 | Evaluation | 用真实文档建立检索、Wiki、Graph 回归；提供证据及可重复步骤 |

## 工程验收场景（IRPS 示意）

输入：产品规格、PCB 设计、目标轮设计、DFMEA、DVP&R、温度分析及验证报告。使用获授权或合成样本。

任务：根据历史知识和新项目规格分析目标轮及气隙相关设计风险，生成带原文证据的验证建议。验证 Agent 使用 Wiki Index、实体图谱、RAG 原文及工程 Skill；区分事实与推断；生成报告及待确认写回。加入修订温度报告，检查原文版本、变化分块、Wiki 更新、实体及关系证据、旧引用可追溯。模拟同名不同对象、矛盾来源、权限受限和删除最后有效来源。

评价：检索标注 Recall@K/MRR/nDCG，原文引用准确性，Wiki 目录及事实覆盖、重复/冲突，图谱实体消歧与关系证据、增量正确性、端到端可用性。阈值在 WP0 数据和目标需求确认后制定，未指定时不凭空声称达到指标。

## 故障注入与安全回归

| Case | 预期 |
|---|---|
| Parse 中途退出 | 失败或待恢复，不虚报 Ready |
| Wiki Map/Reduce 退出 | pending 可恢复，幂等，无重复页面 |
| Neo4j 写失败 | Graph 明确不可用/失败，其他已完成引擎仍可用 |
| SQLite 成功、Neo4j 失败 | 持久化记录并 reconciliation |
| 模型限流/超时 | 可重试、限次、错误真实 |
| 重复导入 | 幂等或用户确认版本 |
| 删除与重建并发 | 无孤立高可信对象，失效引用处理 |
| Embedding 模型更换 | 安全重建，不混用向量 |
| 限权来源参与 Wiki/Graph | 无未经授权的数据泄露 |
| 重启及数据库迁移 | 保留历史，恢复未完成任务 |

每次提交保留测试命令、执行结果、环境、未验证事项和对应需求 ID。UI 必须是真实后端驱动，不接受 mock 图谱作为集成证明。
