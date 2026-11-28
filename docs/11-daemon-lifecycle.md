# Shared Local Daemon & Profile Lifecycle

状态：实施规格，未完成代码或平台测试。逻辑进程名 pairkbd，由 pairkb 可执行文件启动；实际进程、服务名、路径按目标 OS 定义。

## 1. 核心不变量

- 每 OS 用户、每规范化 Data Home + Profile 默认一个知识服务实例；多个客户端共享数据库与任务调度。
- 各客户端是独立连接，不直接打开数据库文件；各自拥有可撤销授权和知识库 scope。
- PAIR 插件、MCP bridge、CLI 均调用共享 API，不各自启动完整知识引擎。
- 不同 Profile 默认隔离；不能通过同名知识库、复用 Neo4j 或跨 Profile 搜索意外泄露数据。
- 独立运行不得依赖 Cordis、PAIR Agent Runtime 或 PAIR 前端。

## 2. Discovery & ensureRunning

建议逻辑步骤：

1. 解析 Data Home 和 Profile，校验目录权限和配置；使用规范化标识作为实例 key。
2. 检查 endpoint descriptor、版本及真实健康握手。不能仅凭 PID 或端口判断服务身份。
3. 已有兼容服务：使用客户端 grant 建立连接；不重新启动，不重复初始化。
4. 未运行：获得跨进程启动锁，再次检查状态，防止并发启动竞争；启动 daemon，等待有界健康检查。
5. 原子写入/更新 endpoint metadata。握手含 instance ID、Profile、API version、capabilities；验证 Profile/身份，不能连接错误服务。
6. 失败返回结构化错误并释放启动锁。过期锁或遗留 PID 必须基于可信实例信息安全处理，不自动杀死未知进程。

```mermaid
sequenceDiagram
    participant P as PAIR plugin
    participant C as Codex MCP bridge
    participant L as Profile startup lock
    participant D as pairkb daemon
    participant S as Storage / jobs
    par concurrent connect
        P->>L: ensureRunning(profile)
        L->>D: discover / authenticate
        Note over L,D: Start if absent, verify instance & API
        D->>S: Open one profile
        D-->>P: Endpoint + capabilities
    and
        C->>L: ensureRunning(profile)
        Note over L: serialize startup and recheck
        L->>D: attach to existing instance
        D-->>C: Authorized session
    end
    P->>D: disconnect / release lease
    C->>D: search / wiki read
    D-->>C: structured results
```

## 3. 服务生命周期及状态

| 命令/事件 | 约束 |
|---|---|
| init | 幂等初始化配置，不覆盖现有数据或凭证 |
| start | 自动发现/启动；明确 Profile |
| serve | 前台服务，供调试或服务管理器托管 |
| status | 真实实例、API 版本、引擎、模型、待处理任务及授权连接 |
| doctor | 检查二进制、SQLite、向量扩展、模型、Neo4j、Parser、配置和迁移 |
| stop | 显式管理操作，检查活跃客户端与任务；默认拒绝不安全停止或安全 drain |
| client exit / disable | 释放连接/lease，仅注销该客户端 |
| idle timeout | 无客户端且无未完成任务时才按策略退出；后台同步/任务调度须计入 |
| crash / restart | 恢复持久化任务与变更记录，检查索引一致性，失败明确 |

建议使用客户端心跳/租约或连接记录，允许清理断开的租约。启动锁与服务存活锁用途分离；实现平台级进程锁和可靠的 stale detection。后台服务可由系统服务管理器或受控本地子进程托管，独立于启动它的客户端。实现前针对 Windows/macOS/Linux 验证 detach、进程回收及权限。

服务和各引擎状态分别报告：Starting / Ready / Degraded / Unavailable / Stopping，以及实际 Job 状态。Neo4j 断线不能伪装成无图谱结果。模型 Gateway 断线不一定影响 Wiki 阅读或已有图谱浏览，但新编译和语义检索可能不可用。

## 4. 数据空间 / Profile

建议平台标准应用数据目录；PAIR 和独立安装共享同一解析规则，支持显式 Data Home override。

```text
PAIR KB Data Home/
  config/
    profiles.yaml
  profiles/
    default/
      knowledge.db
      sources/
      parsed/
      logs/
    engineering/
      knowledge.db
      sources/
      parsed/
      logs/
  runtime/
    default/
      service.lock
      endpoint.json
    engineering/
      service.lock
      endpoint.json
```

每 Profile 有独立配置、SQLite、索引版本、原文、任务及 Neo4j 数据范围。Neo4j 数据目录由 Neo4j 管理；可通过独立实例、数据库或经过验证的强制命名空间实现隔离。每个图查询/写入必须显式绑定 Profile、KB、授权范围；不得依赖 UI 过滤。跨 Profile 操作需明确授权、来源和目标。

Project 绑定一个或多个 KB，不必为每个 Project 启动 daemon。default、engineering、company、development 仅为示例，不自动创建或同步公司资料。

## 5. 本地接口与安全

默认 Loopback 或受平台保护的本地 IPC；不默认监听公网。端口发现文件应只对当前用户可读，并不包含明文长期模型密钥。Loopback 不等于鉴权：管理操作和知识访问均校验授权。客户端登记、token rotation/revocation、最小 scope、读/写提案/管理角色、审计；API Key 存于系统凭证库或经保护的配置，避免命令行参数、日志、stdout 或仓库泄露。

外部 Agent 的 scope 不从 PAIR 全权限自动继承。不同客户端认证、读取、写入提案及审批分离；共享存储不等于共享所有知识权限。MCP bridge 使用明确配置的本地 grant，不默认获得管理员权限。

## 6. 独立模型能力

同一 Model Service 支持：

- Standalone Provider：持久化模型/能力配置、受保护凭证，可在 PAIR 未启动时使用。
- Optional PAIR Gateway Adapter：复用宿主授权配置和能力，明确可用期；不从外部 Agent 偷渡订阅凭证。
- 每 Profile / KB 配置 Embedding、Rerank、Wiki Compiler、Graph Extractor、VLM、可选 ASR；记录实际模型、版本、索引版本。
- 模型不可用返回 capability unavailable，保存/暂停待处理 Job；禁止未经用户授权自动切换模型、端点或外发策略。Embedding 替换按索引版本重建。

## 7. 安装升级、迁移和备份

兼容性握手包含 API/core、客户端与数据 schema。插件/CLI/MCP 不自动并发替换 daemon；协调升级锁、通知活跃客户端、任务 drain、备份、迁移、重启和验证。迁移失败标记并使用受支持的恢复方案，不能直接用旧二进制打开不兼容数据库。校验二进制完整性和发布来源；卸载插件不会删除数据，清理须另行确认。

## 8. 多客户端验收

实际启动 PAIR、Codex、Copilot 三个客户端，验证同一 instance ID、Profile、数据及索引；并发首次启动只产生一实例；读取/提案、写入版本冲突与 ACL；退出任意客户端后另一个仍可读；无 PAIR 时执行真实入库、Wiki/Graph；仅 PAIR Gateway 模式下退出宿主的降级及恢复；双 Profile 隔离、断线、异常锁、服务崩溃、版本不兼容、停止与升级。必须运行真实后端和真实 Agent 客户端，不能只测假客户端。

## 9. Git snapshot worker（v0.4）

Daemon 按 Data Home/Profile/KB 管理独立 Git Vault 与单写者锁。通过持久化批次事件驱动 coherent snapshot/export/commit/reconcile，启动恢复待处理事件及 commit 后未写回映射的任务。客户端退出不丢失任务；停止、升级、备份应包含 Git 快照 worker 和 snapshot registry。Profile 隔离覆盖历史对象、临时导出、Git 凭证；doctor 检查 Git 工具/库能力、repo 状态与权限。禁止插件、CLI、MCP 并发直接写 managed repo。详见 [14 Git-backed Wiki](14-git-backed-wiki.md)。
