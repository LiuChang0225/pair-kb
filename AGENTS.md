# PAIR Knowledge — Agent Development Instructions

## 必读

从 README.md 进入 docs/01–14，先阅读与任务相关的产品规格、上游矩阵、技术架构及验收标准。ADR 记录已经确定的产品方向。

## 不可偏离的目标

1. PAIR 是唯一通用 Agent Runtime。PAIR KB 不是第二个聊天应用，也不得引入 DSH Runtime。
2. RAG、LLM Wiki、Neo4j Knowledge Graph/GraphRAG 是三个核心知识引擎；Neo4j 不是 Wiki Graph 的可视化实现。
3. 优先复用 WeKnora 成熟模块，再进行依赖解耦；禁止仅凭隐藏 UI 宣称完成 Knowledge-only 裁剪。
4. 原文及版本是事实基础；AI 派生知识、推断与人工确认知识必须区分。
5. 真实运行与源码证据优先。不得将 Mock、静态 UI、编译成功、推测或伪造百分比视为端到端功能验收。
6. 默认使用 SQLite、FTS5、sqlite-vec、本地文件与独立 Neo4j；Parser Worker 按需运行。保留必要安全校验，不能为免登录而关闭鉴权。
7. 不在未验证上游兼容性前进行大规模删除或重写。保留上游许可证、版本、变更记录。
8. 原始资料及凭证不得提交到 Git。工程测试用合成或授权样本，远程模型调用遵守数据外发策略。

## 工作流程

- WP0 是所有上游复用工作的基础；先锁定真实 commit、验证构建、SQLite migrations、Lite + Wiki + Neo4j 真实组合、API 和任务恢复。
- 每个需求维护 ID、实现位置、测试结果及未解决限制。新增关键决策更新 ADR，避免口头假设演变为事实。
- 改动后执行适用的单元测试、真实服务集成测试、UI 验收与故障注入；明确环境限制和未测试事项。
- 上游未验证的路径与 API 是实施候选，不是保证可用的接口。先读取固定版本源码和实际响应。
- 原文、Wiki、实体、关系及证据的权限要一致；禁止不受控的 Cypher 查询。

## 双入口与独立版本约束（v0.5）

- PAIR Knowledge 的第一产品形态是 Cordis 原生插件。插件随 PAIRNEW 固定版本打包、默认启用；按真实宿主契约验收首用、停用、重启和升级。PAIRNEW 不等待知识核心重构；详见 [ADR-0004](docs/adr/0004-independent-delivery.md)。
- PAIR KB Core 同时是独立知识服务，不依赖 PAIR/Cordis/DSH/其他 Agent Runtime。独立安装后能实际运行三个引擎。
- API、CLI、MCP 和 Cordis SDK 共享一个知识业务层。每 OS 用户、Data Home、Profile 默认一份 Daemon；并发启动加锁并验证身份，客户端退出不能终止其他客户端或任务。
- Model Gateway 是可选适配器，不是独立 Core 的硬依赖。支持 Standalone Provider；不得静默切换模型或假定共享 Codex/Copilot 订阅额度。
- Profile 隔离和客户端 grant 是独立权限边界。禁止以 Loopback、Skill 或 UI 选择代替服务端授权。
- 所有独立安装/MCP/CLI/Cordis 示例均是设计目标，必须在 WP1–WP5 进行实际验证；不得声称目前可以执行这些命令。
- 架构图使用 [docs/13-architecture-diagrams.md](docs/13-architecture-diagrams.md)，修改架构时同步 README、相关规格和 ADR。以 WP0 真实能力矩阵为依据，不无故裁掉三引擎或强行重写。

## v0.4 Git-backed Wiki 约束

- 保留 SQLite 页面修订为 live authority；Git 管理 Markdown Vault 投影和知识提案。不得直接让 git pull/reset/merge 覆盖数据库。
- 默认本地 Git（Wiki-enabled KB、受安全策略约束），远程默认关闭。不得把用户知识提交至项目公开源码仓库；历史对象同样受 ACL、保留与删除策略约束。
- Daemon 单写者、批次快照、持久化事件、幂等 commit/reconciliation；区分 Wiki 已更新、Git 待同步和其他引擎状态。
- 分支、恢复和外部导入必须经授权、冲突检测和受控 API 创建新版本；不得声称 Markdown/Git 快照能完整还原 RAG、Neo4j、原始文件。
- 实测 Git 历史、Diff、失败恢复、多客户端、Obsidian 导出及 ACL，详见 [Git-backed Wiki](docs/14-git-backed-wiki.md) 和 [ADR-0003](docs/adr/0003-git-backed-wiki.md)。
