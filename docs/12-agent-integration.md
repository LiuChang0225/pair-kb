# Universal Agent Integration · MCP / CLI / REST / SDK / Skill

状态：目标接口。PAIR KB 尚无发行版。所有 pairkb 命令、参数及配置均为设计示例；Codex/Copilot 客户端具体版本的注册语法需在 WP2 实测。

## 1. 统一接入架构

REST/API 为稳定业务协议。Cordis SDK、CLI、MCP Bridge 均调用同一个 API/Daemon；不复制 RAG/Wiki/Graph 算法，也不调用 WeKnora Chat Agent。

| 接口 | 职责 |
|---|---|
| REST API v1 | 版本化 schema、授权、错误、分页、Job、引用 |
| TypeScript SDK | PAIR Cordis 插件和 UI 的 typed client |
| MCP STDIO | 兼容本地 Agent，自动发现/启动 daemon |
| Streamable HTTP MCP | 已运行本地或远程服务的标准 MCP 接入 |
| CLI | 可执行命令的 Agent、用户和脚本，管理/查询/诊断 |
| Knowledge Skill | 知识使用方法、证据检查与写回策略 |

MCP/CLI 是客户端，不把底层 DB 文件直接暴露给 Agent。远程 MCP 默认关闭，明确配置认证和网络策略后启用；本地与远程使用相同工具语义。

## 2. 目标 CLI

```bash
pairkb init --profile default
pairkb doctor --profile default
pairkb start --profile default
pairkb status --profile default --json
pairkb kb list --json
pairkb ingest ./design-spec.pdf --kb engineering --json
pairkb search "Air Gap" --kb engineering --json
pairkb wiki index --kb engineering --json
pairkb wiki read air-gap --kb engineering --json
pairkb graph neighbors "Air Gap" --kb engineering --json
pairkb jobs list --json
pairkb mcp stdio --profile default
```

命令组：init/start/stop/status/doctor/serve、kb、source、ingest、search、wiki、graph、jobs、model、export、mcp、connect。支持 Profile、明确 KB ID/名称解析、分页、结构化错误与 exit code。所有业务命令提供 `--json` 以便自动化；stdout 输出结构化结果，stderr 日志。不得在默认日志输出敏感内容或凭证。长任务返回 Job ID，查询和重试；不将任务提交视为任务完成。stop/admin/config 写入受权限限制。

## 3. MCP STDIO Bridge

目标：兼容 MCP 的外部 Agent 可注册 `pairkb mcp stdio`。stdio 仅输出合法 MCP 协议，诊断日志走 stderr。Bridge 使用明确 Profile 与客户端授权；调用 ensureRunning、握手、转发；退出只释放连接，不停止 daemon。Tools 通过 capability 和 scope 动态声明或明确返回不可用。版本不兼容、模型未配置、Neo4j 离线等返回可解释错误。

### Codex

目标注册示例（先安装 pairkb、初始化 Profile、配置模型并创建授权）：

```bash
codex mcp add pairkb -- pairkb mcp stdio
```

或 `~/.codex/config.toml` 参考：

```toml
[mcp_servers.pairkb]
command = "pairkb"
args = ["mcp", "stdio", "--profile", "default"]
```

参考 [Codex MCP documentation](https://developers.openai.com/codex/mcp)，实际版本、配置路径、环境变量及授权需联调确认。

### GitHub Copilot

目标 CLI 示例：`copilot mcp add pairkb -- pairkb mcp stdio`（具体是否支持此非交互语法以安装版本为准，可使用其 MCP 配置交互）。按官方版本文档配置 `~/.copilot/mcp-config.json` 或客户端支持的配置路径。IDE、CLI 配置格式不能假定相同。

参考 [GitHub Copilot docs](https://docs.github.com/en/copilot)，在 WP2 获取实际安装版本 MCP 文档和命令帮助后生成可用模板。

### Generic MCP client

```json
{
  "mcpServers": {
    "pairkb": {
      "command": "pairkb",
      "args": ["mcp", "stdio", "--profile", "default"]
    }
  }
}
```

不同客户端 schema 可能不同，模板由实际客户端适配。Token 通过保护的客户端配置/凭证获取，不在公开示例、命令参数或仓库嵌入。普通 Agent 使用只读或读+提案 grant；需要明确授予知识管理权限才可执行 ingest/admin。

## 4. MCP Tools 与 API

工具集复用 [Provider API](05-provider-api.md) 的 kb_list、kb_search、kb_read_document、kb_read_source、kb_wiki_index/search/read/neighbors、kb_entity_search、kb_graph_neighbors/path/search、kb_ingest、kb_wiki_update、kb_graph_update 等。按任务及权限提供发现、分页、引用和更新提案；不暴露任意 SQL/Cypher 或无范围读文件接口。

MCP 与 native tool/CLI 的读写结果、错误、引用 handle、source version 一致。对实体图谱查找限制最大跳数、结果数和授权范围。对来源权限检查及派生知识过滤不能只发生在客户端。API versioning、SDK type generation 和 transport contract tests 纳入发布流程。

## 5. 官方 Knowledge Skill

```text
skills/pair-knowledge/
  SKILL.md
  references/
    knowledge-workflow.md
    rag-retrieval.md
    wiki-navigation.md
    graph-exploration.md
    evidence-policy.md
    knowledge-writeback.md
```

Skill 说明什么时候采用 KB、如何发现知识范围、先读 Wiki Index 获取概览、按需使用 GraphRAG、用 RAG/原文验证关键结论、区分推断/事实、输出来源及提交知识更新提案。不是每个问题都必须调用三个引擎；精确事实可直接 RAG，专题研究优先 Wiki，关系问题优先 Graph。不要将整个知识库注入上下文或把 Skill 当作授权。优先读，写回须有权限及证据。支持 MCP、CLI 两种调用路径；Skill 不执行安装未经批准的服务。实际 skill 发布格式和客户端安装路径 WP2 验证。

## 6. Standalone 模型与客户端授权

独立服务配置自己的 Embedding/LLM/Rerank/VLM 等模型资源。Agent 自身的模型订阅不默认向 MCP 提供模型调用、Embedding 或计费权限。已有知识仍受实际存储、检索模型和授权约束。禁止未经授权的 provider fallback。

每个客户端明确 Profile、KB scope、read / propose / admin 权限。管理 CLI 和 UI 支持客户端登记、撤销、轮换、连接测试、审计。示例不构成真正 grant；服务端验证。

## 7. 接入验收

- 无 PAIR 安装或运行时，以独立服务真实导入文档、构建 RAG/Wiki/Neo4j。
- Codex、GitHub Copilot 各自真实安装并注册 MCP，读取同一 Profile 的真实知识和来源。
- CLI、MCP、PAIR native tool 对相同输入返回语义一致的结构化结果；确保错误、分页和引用一致。
- STDIO 握手与关闭无协议污染，外部客户端退出不停止共享服务。
- 两个客户端同时写入提案，验证版本、授权、冲突、审批及原文不可变。
- 可选远程 HTTP MCP 经认证访问相同协议；未启用时不开放公网。
- Skill 在真实支持的 Agent 中被加载并按知识策略工作；不把静态示例当验收。

## 8. Git-backed Wiki integration（v0.4）

统一 API/SDK/CLI/MCP 增加 Wiki history/diff/snapshot/proposal 读取与提案接口，实际 CLI 目标如 `pairkb wiki history --kb engineering --json`、`pairkb wiki diff --kb engineering --from <commit> --to <commit> --json`。Agent Skill 增加知识版本与审阅策略：比较知识变化、在受控分支/提案上提出修改，保留来源，冲突先审阅；不可直接 merge/push/reset live data。批准、restore、tag、export、remote sync 独立授权；不提供无限制 Git 命令工具。实际工具名待实现。详见 [14 Git-backed Wiki](14-git-backed-wiki.md)。
