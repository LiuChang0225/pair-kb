# 开发工作包与验收计划

状态：规划，所有执行结果待验证。需求 ID 见 [产品规格](01-product-spec.md)。

v0.5：一套知识核心、两个入口、独立发布。WP1/WP2 与 WP3 可以并行，按 API 协议联调；PAIRNEW 的常规产品开发和发布不等待 WP1–WP5 完工。见 [ADR-0004](adr/0004-independent-delivery.md)。

| 工作包 | 目标与交付物 | Gate |
|---|---|---|
| WP0 WeKnora Lite Capability Baseline | 锁定版本、真实构建、SQLite、RAG/Wiki/Neo4j、Parser/API、恢复及资源报告 | 真实测试与修订能力矩阵 |
| WP1 Standalone Knowledge Core | Knowledge-only Core、API、CLI、Daemon、Profile、独立模型、精简依赖及服务端授权 | 无 PAIR 即能真实入库和使用三引擎；本地不依赖 Redis/PostgreSQL 或通用 Agent |
| WP2 Universal Agent Integration | MCP STDIO Bridge、Streamable HTTP、Skill、客户端授权及配置模板 | Codex 和 GitHub Copilot 实际读取、检索与引用知识 |
| WP3 PAIR Cordis Native Plugin | 原生 UI、Tools、SDK、Project、权限、引用、可选 Gateway、Integrations | 默认内置可用；启用、停用、重开与旧库引用在固定版本上通过 |
| WP4 Unified Multi-client Knowledge | Canonical Entity、Wiki/Entity/Evidence 联动、受控图谱、增量、版本、写回、审批、Git-backed Wiki 快照/分支/恢复、并发和隔离 | 三客户端同一 Profile，正确维护知识及证据、退出不互相影响 |
| WP5 Packaging & Release | 跨平台安装、校验、更新、兼容协议、诊断、Git Vault/Obsidian 导出、Tag、可选远程同步、备份/恢复 | 独立安装与插件安装复用同一内核和既有数据 |
| WP6 Enterprise Knowledge | Remote Provider、Confluence、SharePoint、Polarion、企业 ACL、ReqPilotX、工程 Ontology/Skills | 相同 Provider 接入远程共享知识及真实权限 |

WP4 的基础统一映射、证据追踪、增量及写回属于 v1.0；高级 Ontology、复杂多跳、更多分发渠道及企业扩展可分阶段。不能将三引擎、Cordis 原生插件或独立 Agent 接入从 v1.0 核心范围中移除。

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
| AC-01 | Runtime | 独立共享 KB Core，可由 PAIR/CLI/MCP 启动；无独立 WeKnora Agent/Chat/Session/Sandbox/前端运行；本地无 Redis/PostgreSQL |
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
| AC-13 | Standalone | 无 PAIR 安装/启动情况下，独立模型配置完成真实入库、RAG、Wiki、Neo4j；CLI/API 可用 |
| AC-14 | Universal Agents | 实际 Codex、Copilot MCP 注册及调用成功；CLI/MCP/PAIR 语义一致，来源可跳转 |
| AC-15 | Cordis | 随 PAIRNEW 默认可见且不另装；启用/停用同步管理 UI、Tools、引用入口和该插件自身连接；升级后旧库与原文引用保持 |
| AC-16 | Shared Daemon | 同 Profile 并发启动一实例，客户端退出不影响他人；双 Profile 隔离及客户端 grant |
| AC-17 | Models | Standalone Provider、可选 PAIR Gateway、宿主退出降级、无静默回退、索引模型一致性 |
| AC-18 | Distribution | 插件和独立安装复用数据与二进制；兼容握手、受控升级、凭证保护、备份/恢复 |
| AC-19 | Git-backed Wiki | 实际本地 Git 库、按批次自动 commit、历史/Diff、分支审阅、Tag、受控恢复/导入、页面修订与证据关联 |
| AC-20 | Git reliability & security | 多客户端与中断恢复、无重复提交、历史 ACL、Obsidian 导出、远程默认关闭且授权后同步、跨引擎一致性及协调备份 |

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

## v0.3 多客户端故障与验收扩展

- PAIR、Codex、Copilot 同时首次连接，确认同一 daemon instance ID，启动锁防重复数据库打开。
- PAIR 停用插件/退出后外部 Agent 继续读取同一知识；MCP 客户端退出也不停止 PAIR 使用的服务。
- 无 PAIR 的真实 Standalone 模型入库；仅 Gateway 模式退出宿主时停止未授权模型调用并保留可恢复任务。
- 不同 Profile 数据及 Neo4j scope 隔离；不同客户端 grant 及撤销；写提案并发和版本冲突。
- STDIO 协议不混日志，HTTP 不默认暴露公网；API/SDK schema、分页、引用与错误一致。
- 过期锁、遗留 PID、断线、服务 crash、stop 有活跃客户端、升级中断、数据 schema 不兼容；验证实际系统行为。
- Cordis host manifest、依赖、UI 扩展、Tool 注册、权限及生命周期真实运行，不使用假宿主验收。
- 至少记录客户端、OS/arch、Core/API/plugin 版本、命令、日志及结果；所有设计命令需先实测。

## v0.4 Git-backed Wiki 专项验收

WP4 实施本地 Vault、批次快照、历史/Diff、知识分支与审阅、受控恢复/导入及 UI/Agent 接口。WP5 完成 Tag、Obsidian 导出、保留策略、Git 工具包装及可选远程同步/备份验证。v1.0 包含 AC-19、AC-20，具体 GV-01 至 GV-10 详见 [Git-backed Wiki](14-git-backed-wiki.md)。

使用真实 Git 仓库与真实 Wiki 入库：多页变化一个逻辑 commit、无变化不产生 commit；故障注入到导出/commit/映射写入各阶段；多客户端并发、分支冲突、审批、恢复创建新 revision、原文缺失/撤权、索引或 Neo4j 不可用、删除敏感知识后的历史保留/清除、外部 Vault 导入及 Obsidian 兼容；严禁用 mock 历史、假 Git SHA 或 UI 示意作为验收。远程同步需要明确获授权的测试远程，不得将真实企业知识发送到项目源码仓库。
