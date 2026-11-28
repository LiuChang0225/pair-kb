# PAIR Knowledge — Agent Development Instructions

## 必读

从 README.md 进入 docs/01–08，先阅读与任务相关的产品规格、上游矩阵、技术架构及验收标准。ADR 记录已经确定的产品方向。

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
