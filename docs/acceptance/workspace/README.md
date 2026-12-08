# PAIR Knowledge · 全量知识库 UI / UX 验收基线

**2026-12-08 | Whole Knowledge Workspace v1 | 离线合成原型，不是生产实现**

在 [Wiki & Graph 专项基线](../wiki-graph/README.md) 上扩展，不替换原有样板。`index.html` 直接内嵌原版 Wiki/Graph 的渲染器、图谱、18 个页面、78 条 WikiLink、28 条语义关系及 7 份合成来源，附加全局导航和其余知识工作台。无依赖、无网络请求；下载后用浏览器打开（GitHub 文件视图显示源码）。

## 1. 界面地图与核心闭环

Hub → 选择已有库／5 步建库 → Overview → Library → 入库清单 → Jobs → Library → Wiki / Graph → Search → Agent Context → History / Review。Sources、Settings、Integrations 为管理入口。Knowledge Hub、库工作台、阅读/图谱各有自己的侧栏；共享主题、图标、面包屑、检查器、错误反馈。原件与派生版本共用稳定 ID，引用总是回到产生该引用的版本，而不是最新原文。

| ID | 页面 | 本次原型可执行操作 | 生产复用／待核查 |
|---|---|---|---|
| UI-K01 | Hub / Wizard | 选择真实不同的示例库状态、五步创建空库、manifest 验证、切库与空态 | `docs/06-ui-ux.md` §2；复用已实现建库和库列表；真实导入需 Core schema/Profile 校验 |
| UI-K02 | Overview | 按当前 KB 计算来源、Wiki、关系数、跨工作流跳转 | 服务健康真实未知不得置绿；各引擎能力来自 API |
| UI-L01 | Library | 三栏目录、搜索、原文片段、文本投影、Chunk、关联 Wiki、版本、Context | 旧 `KnowledgePanel` 已有资料及原文入口；复用真实文件预览、parser 输出和版本读取，不重建文档服务 |
| UI-L02 | Import | 选择合成候选、预检、移除、确认目标、提交任务、旧版本回读 | 既有 12/6–8 入库验收证据；真实目录层级、文件 picker、重复与限额需复用生产实现 |
| UI-W01 | Wiki | 继承已认可的阅读、目录、链接、引用、历史、提案；新增原文跨页和 Context | 见 Wiki/Graph 源码级报告；`MarkdownText` 与现有 `wikiList/wikiPage/editWiki` |
| UI-G01 | Graph | 继承三类图谱、选择、证据、缩放、平移、邻域；证据回资料库 | 原有 `graph.read`、Wiki graph 等接口；正式迁移 WeKnora 布局和视口算法另验 |
| UI-R01 | Search / Lab | 字面检索、按类型过滤、空结果、Wiki 链接展开、来源和实体定位 | `KnowledgeController` 检索及 Wiki API；向量／Hybrid／Rerank／GraphRAG 未调用，不伪造得分 |
| UI-J01 | Jobs | 明确模拟状态机、失败、取消、重试、阶段推进、部分完成；新版本待派生 | 真实 job ID、阶段、checkpoint、可取消性、引擎独立状态及恢复需对照现行服务 |
| UI-S01 | Sources | 登记、暂停、恢复、生成模拟同步任务 | Connector、增量、权限、删除等需真实服务；原型不扫描磁盘 |
| UI-V01 | History | Wiki 提案审阅、查看历史、记录模拟接受/拒绝 | 旧 `WikiHistory` 与 `page.history` 可见；实际 Git-backed Wiki/分支/Tag/恢复、ACL 待核查 |
| UI-A01 | Integrations | 当前库 Context、预览引用、登记和撤销模拟 grant | Cordis、CLI/MCP、服务实例、配置、认证与撤权使用真实 Core；未连接不冒充成功 |
| UI-M01 | Settings | Provider、模型、Parser、分块校验、各库引擎开关、远程同步草案 | 复用现有模型/解析配置，换 Embedding 需重建、外发策略和授权由服务控制 |
| UI-X01 | Shell | 全局导航、主题、统一状态及验收清单、窄屏、按库保存会话上下文 | 宿主 Activity Bar、Slot、共享主题、响应式、菜单/焦点复用，不新增通用 Agent Runtime |

## 2. 复用方案和源码边界

- Pair-KB `main` 基线：[`063ea7cc`](https://github.com/LiuChang0225/pair-kb/tree/063ea7cc47fa34e10719086039d6a245f7f6891d) 为规格与 skill 仓库，PR #1 先加入 Wiki/Graph 验收。不是当前签包的生产前端源码。
- PAIRNEW 固定旧实现 [`7c417a29`](https://github.com/LiuChang0225/PAIRNEW/tree/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client)：`views.tsx` 的 `KnowledgePanel`/`KnowledgePicker`、`controller.ts` 的 scoped HTTP 和 lifecycle polling、`index.ts` 中 Slot 注册/释放、`stores.ts` 视图状态、`entity-graph.tsx`、`wiki-history.tsx` 与 `knowledge.module.css`。先核对实际启用的实现与其 API，不把 legacy 当最新。Mac Runner 当前离线，无法核实现行本地前端。
- WeKnora [`72950dbb`](https://github.com/Tencent/WeKnora/tree/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki)：图谱与 Wiki 细节复用候选保持上一份报告；建库/入库/搜索/设置的上游细节需进一步锁定对应组件及接口，不把推测路径写成已确认。禁止移植整套 Vue 应用。
- DSH [`da0d9842`](https://github.com/deepseek-ai/deepseek-harness/tree/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/client/ui-primitives) 的共享组件：Button/Input/Menu/Tooltip/Modal/StateDot/DisclosureRow/SegmentedTabs/Checkbox/Toast/MarkdownText/DiffBlock；`ui-theme` 语义别名、CSS Modules、0.5px hairline、可访问焦点、`ui-dockkit` 内部引擎不视为稳定 API。具体 export 路径按 PAIR 固定宿主版本核验，不为使用 UI 组件重新引入 DSH Runtime。原型独立 CSS 只服务视觉验收，生产不复制全局主题。
- 接入策略：`KnowledgeController/SDK -> scoped read & actions -> view state -> native React components`。Wiki/Entity/Evidence、文档版本、Job、grant 各自稳定 ID 与授权范围；取消旧请求、按 KB/版本隔离缓存，订阅和清理随 Cordis lifecycle。生产编辑应使用 expectedRevision，审阅由服务授权、冲突检测和版本快照完成，不能直接覆写数据库。

## 3. 视觉与功能验收门槛（目标，非性能实测）

- 1440×900：Library 三栏同屏看目录、原文与检查器，Wiki 正文不被过长表格撑破，Graph 操作区与检查器独立；1280px 以下折叠或堆叠；390px 无全页横向溢出，移动端可以通过目录/检查器控制导航。
- 同级按钮、hover/selected/focus/disabled、原文引用和警告统一；主阅读区清晰、正文不超宽；避免在每个页面堆大卡片或重复按钮。深/浅主题均需验证内容对比度与图谱边/标签辨识；生产 WCAG AA 对比度目标，键盘完整路径与屏幕阅读器仍须专项测试。
- 首次打开与数据规模、P95 响应、长列表虚拟化、1000+ / 10000+ 节点受控加载和布局、泄漏和重开都在固定正式包实测；沿用 Wiki/Graph 专项性能门槛。当前仅小样例，不能外推规模性能。
- 对真实服务最终验收：复用 `docs/07-roadmap-acceptance.md` AC-01–20；同一套授权 IRPS、相同模型、同一签包，验证新建/导入/检索/原件/版本/权限/失败恢复/重启。未运行的 engine、connector、模型不可假 Ready。所有 mock 只算 UI 设计验收。

## 4. 复测

```sh
python -m pip install playwright
python -m playwright install chromium
python -X utf8 test-workspace.py
```

脚本生成 12 张截图；也可指定 `CHROMIUM_PATH`。已实跑 1440×900 与 390×844 的 Chromium `page.set_content`，详见 `test-workspace.log`。环境策略拦截 `file://`，未将本地 URL 打开认定为通过。无需模型、数据库或网络。

原型的范围：会话内 state，原件为合成片段，不读取真实文件、没有实际 OCR／向量库／LLM／Neo4j／Git／MCP 操作；不提供伪造的服务健康、模型成绩或关系逐字证据。新建空库隔离，不伪造入库后知识。模拟审批不改变已发布内容。全量生产 UI 的实现、性能和实际业务链路验收另行开展。
