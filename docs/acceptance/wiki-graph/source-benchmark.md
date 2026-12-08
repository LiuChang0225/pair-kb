# PAIR-KB · Wiki & Graph 源码级对标报告

**专项：2026-12-07—08 | 版本 1.0 | 2026-12-08 | 独立产品验收基线**

> 结论：先保全已实现的知识服务、真实来源与版本，再升级阅读、探索和反馈的表现层。WeKnora 的 Wiki 图谱算法可迁移；DSH 的原生 React 控件与 Cordis 组合机制可复用。不要移植整套 Vue 应用，也不要重建已经走通的入库、检索、Wiki 或 Neo4j 链路。

## 01 / 证据范围与冻结基线

| 对象 | 本次可核查版本 | 证据等级 |
|---|---|---|
| Pair-KB 独立仓库 | `063ea7cc47fa34e10719086039d6a245f7f6891d`，main，2026-12-04 01:48 UTC | G：GitHub 树及文档实际读取 |
| PAIRNEW | `7c417a29371e332f74be1d7e7d31df5995d84fb7`，main，legacy 知识 UI 源码 | G：实际源码，不代表现行签包 |
| WeKnora | `72950dbb8a6644c6d148f0664bf639acf1bf20ca`，main，2026-12-08 03:04 UTC | G：实际源码与测试源码，未执行上游测试 |
| DeepSeek Harness | `da0d9842537f4ce472691d53ad9467eaa5a0b0a8`，master，2026-12-05 12:54 UTC | G：官方架构、规范及组件 export 实际读取 |
| 既有实测 | 12-06 `b456a5dc`、12-08 `977dbb1d`／`30c5694`，以及 0433 独立验收报告 | H：历史测试记录，本次未重新运行 |
| 当前本地工作区、运行签包、未推送分支 | Mac Runner 连接失败（tunnel-client 超过 300 秒未在线） | U：未知；不可标为缺失或完成 |
| 同附 HTML | fixture v1，独立、无服务、无 CDN | P：原型；已进行本次 Chromium 冒烟测试 |

来源目录与源码行号见文末；SHA 是 commit，不是发布版本号。WeKnora main 与历史实际对照的 v0.9.1（71c32af）必须分开。DSH 官方 master 与 PAIRNEW legacy 适配的旧 DSH 依赖也必须分开。未读到用户 7–8 日全部本地交互截图或未提交实现，不猜测其状态。

### 1.1 仓库核查：为什么不能直接重写

Pair-KB 独立仓库 main 的完整 Git tree 返回 42 项、`truncated=false`；文件主要为 14 份规格文档、4 份 ADR、`pairkb-wiki-builder` Skill、Python 脚本和对应测试。没有可见的 React Wiki/Graph 应用目录。README L10 明确写有独立服务和完整 Cordis 插件尚未交付的仓库状态。**这仅说明该提交的源码边界**，不能否定历史签包已实现独立服务。

PAIRNEW main 的完整树返回 1815 项、`truncated=false`。可见知识 UI 位于 `legacy/frontend/packages/client/ui-knowledge/src/client/`。`index.ts` 已通过 Cordis slots 注册导航、overlay 与会话选择入口；`controller.ts` 已提供 Wiki list/page/graph/edit 与 native workflow 请求；`views.tsx` 已有 Wiki/Entity 两个图谱入口；`entity-graph.tsx` 已有真正的交互与来源显示；`wiki-history.tsx` 已有加载、比较、恢复版本。不得因为 Pair-KB 独立仓库没有 UI 源码就重复实现这些能力。

### 1.2 已有历史验收成果（保留清单）

| 历史记录 | 已经证明 | 不能外推 |
|---|---|---|
| 《Pair-KB-WeKnora-对比报告.pdf》2026-12-06 | `b456a5dc` 实际 IRPS 目录入库：23 份独立文档成功；Wiki 167 页，覆盖 3/23 来源；正式图谱全库 1286 条有向边、21 份来源；原件抽查哈希一致 | WeKnora 268 页覆盖 21/24；Wiki 启用时机和文件条件不同，非同条件模型质量 A/B；旧资料补生成入口未见 |
| 《Pair-KB 对照 WeKnora｜建库与入库.pdf》2026-12-08 | 真实 Word 问答可回同版原文；`977dbb1d` 配置写入及读回；`30c5694` 合成 DOCX 在同签包生成关系图与 Wiki、冷开保留、来源下载一致 | 关系两端文档上下文不等于关系逐字证据；真实 IRPS 尚未在该签包完整验收；日用与验收包不同 |
| 《Pair-KB-0433-独立验收.pdf》 | 合成 Quartz Sensor → MONITORS → Quartz Rotor；冷开实例 `2a4884322cea` → `9d29e08e2283`，边 `0c6ca9274744` 与 Wiki `f68740ce-7e8` 保持；冷开重新上传 0、写入 0 | 不是新界面精细度与真实 IRPS 的验收；不代表 Windows 通过 |

**禁止重复工作：** 现有 parser、模型、向量、数据库、Wiki builder、GraphRAG、冷开、原件版本与上传去重保持不变。将本次报告作为表现层专项，先按已签包能力做只读功能 inventory，再决定是否补 API。未进行 commit、push、安装、服务切换或用户数据修改。

## 02 / 核心差距矩阵（G=源码；H=历史；U=当前本地未知）

| 验收面 | PAIRNEW 可见 legacy (G) | WeKnora 可见 main (G) | 处理动作；本地一律先查 U |
|---|---|---|---|
| Wiki 导航 | `views.tsx:515–529` 仅按 path 平铺，末级文件名为标题 | `WikiBrowser.vue:205–425` Index、分类 tabs、目录树／列表、目录拖放、滚动分页、RecycleScroller | 复用已有 list/page，优先适配现有目录与分页契约；不得重复建索引 |
| 正文渲染 | `views.tsx:531–577` path、编辑、MarkdownText | `431–646` header/summary/metadata、footer backlinks/source refs；`5957–6490` reader 样式 | 保留 MarkdownText，新增 reader shell、metadata、引用导航和右栏；不引入 TDesign |
| 编辑与版本 | `controller.ts:389–390` expectedRevision；`wiki-history.tsx:19–57` 当前/候选文本、恢复 | `604–625` 编辑冲突提醒及恢复/覆盖操作；`3118` 保存流程 | 保留版本 API，增加可见冲突 Diff、权限与审阅状态；服务端比较并确认 |
| Wiki 图谱 | `views.tsx:734–776` 固定圆周、SVG、点开页 | `wikiGraphLayout.ts:24–629` 独立算法模块 | 优先替换布局和标签层，保留既有 page/graph 调用与 slug/id 映射 |
| Entity 图谱 | `entity-graph.tsx:21–61` 黄金角初始化、140 步两两排斥及边吸引；`67–189` 请求、拖动、缩放、选择、证据 | WeKnora 此次核查的是 **Wiki** 图，不直接证明 Neo4j 实体图的同等 UI | 保留 `graph.read`、搜索、重建、取消、同步和证据；对通用布局做实体类型适配；不重建 Neo4j |
| 性能 | `positions()` 每轮两两遍历 O(n²+e)，140 轮，位于 useMemo 渲染依赖；需实测 | 视口 transform 即时、rAF 合并、网格避让；同 scale 缓存 | 将重布局移出渲染路径，避免每 wheel 重算；保留稳定节点位置 |
| 图谱语义 | Graph 模式 Wiki 与 Entity 两个 | Wiki graph 页面链接，不自动表示物理关系 | 目标 Evidence Graph 是 Pair-KB 规格新增；先确认现有证据契约，不造来源 |
| 状态 | `views.tsx:616–618` / `entity-graph.tsx:120–122` error、status、截断 | `WikiBrowser.vue:8–203,212–225,418–425` 搜索、队列、问题、图谱状态、loading | 分层展示初次加载/刷新/错误/空/部分/离线/拒绝；只展示真实计数 |
| DSH 接线 | `index.ts:24–67` slots / locale / controller effects；已有主题 CSS | DSH `ui-primitives`, `ui-theme`, `ui-slots` | 沿用宿主组件与生命周期，不另搭全局 theme/React root |

## 03 / WeKnora 图谱源码：复用边界与算法解释

核查对象 `frontend/src/views/knowledge/wiki/wikiGraphLayout.ts`（blob `8c4eb9f69fd27669c6431adca2c8e770e4d5ca14`，629 行）。**注意：这里的 Louvain 参与主题地标选择，组件的空间布局本身不是简单地“按 Louvain 社区强制分区”。** 这是实现与概念最容易混淆的地方。

| 函数 / 行号 | 已核查行为 | React 复用建议 |
|---|---|---|
| `graphNodeRadius` L24–27 | 度数平方根增长，半径 5–20；`4 + 1.8√degree` 限幅 | 直接复用；保留节点类型与关系方向在业务层 |
| `graphCommunities` L29–89 | 无向无权图、多层 Louvain；稳定序号破平局；局部移动最多 32 pass/层、收缩超节点、更新 membership | 纯 TS 可直接评估移植；输入排序、去重、对称化；对方向语义只作布局投影 |
| `graphLandmarkTitle` L91–97 | 去 summary 后缀、文件扩展名及序号 | Wiki 可复用；实体标题必须保留业务原名，生成独立显示 caption |
| `selectGraphAnchors` L99–227 | 节点质量（实体 1.15、概念 1、摘要 .9、Index .2）、内部连接/外部连接权重、冗余邻域 Jaccard 与标题包含判断、BFS 距离；按规模预算 1–5，另有跨文档桥节点逻辑 | 原样优先；Entity 另定义类型映射；不把“地标”当作权威度或证据强度 |
| `buildGraphLayout` L229–403 | 连通分量分离；黄金角和 BFS 初始位置；空间格组件 packing；无可见边区分 unlinked/offscreen；已有位置 prior 保留 | 直接使用上游的数据类型/函数；跨模式、跨 KB 隔离 prior；版本与过滤缓存有 scope key |
| `graphDetailSlugs` / `graphDetailLevelForSlug` L407–444 | 0–3 级逐步显露地标与深层节点；定位深层节点时提升细节级别 | 同步到用户搜索/焦点；这是**节点细节**，不只是标签数量 |
| `stepGraphLayout` L450–538 | 迭代力布局；将渲染 tick 与布局解耦 | 复用且测量大图；必要时 Worker；不在 React render/useMemo 阻塞主线程 |
| `visibleGraphLabels` L539–563 | 屏幕坐标网格（160×32）、按 required/priority 排序；碰撞标签隐藏，required 即使碰撞仍保留 | 直接复用纯 TS；要求焦点/选中可读，其他标签不碰撞；不要仅 CSS 隐藏透明度 |
| `graphPointBounds` / `initialGraphViewport` L565–588 | 边界与初始 fit/focus | 复用；计算当前真实视口及 inspector 尺寸 |
| `graphClusterOutline` L589–629 | 随比例生成围绕节点的轮廓 | 可复用；重用平移缓存，缩放或节点位置改变才失效 |

**实现策略**：从固定 commit 获取完整 TS 文件及相关许可证，先将原函数及上游测试纳入隔离模块；不要将整个 7365 行 Vue 单文件复制到 React。对 `graphCommunities` 喂稳定排序后的无向布局邻接，对 Entity 的关系方向、重复边、关系证据保留原始有向数据。布局与渲染分离；SVG 先行，超过可用预算才评估 Canvas/WebGL。

### 3.1 视口测试源码（必须带回归，而不只是效果截图）

`wikiGraphViewport.test.ts`（blob `33954b98f6fbd2c7ff8e5fe2f7b25a86ba97d977`，230 行）通过读取 Vue 中 `setupPanZoom`、TypeScript transpile 和 VM mock 构建测试；不是浏览器端跑分。本次只读未运行。迁移时将视口逻辑抽成独立函数，保留可断言行为，避免依赖 Vue 文件文本切片。

| 上游测试行号 | React 必须重现的行为 |
|---|---|
| 72–88 | 连续滚轮事件立即改 cursor-anchor transform，同帧仅一次 label pass |
| 89–103 | 被拒绝标签退出 SVG layout，不再写 font/position |
| 104–115 | 仅平移，包括拖动，不重算标签 |
| 116–137 | hover / selection 临时揭示隐藏标签，使用当前缩放几何，退出后恢复 |
| 138–157 | contour 合并缩放更新，平移复用缓存，节点移动才失效 |
| 158–172 | 箭头阈值／开关正确更新端点 |
| 173–196 | 社区标题隐藏时退出 layout，显示时仍可键盘操作；替代普通锚点标签 |
| 197–206 | 同 scale hover 不重复写可见标签几何 |
| 207–217 | 动画聚焦最终到达 transform 并更新最终标签 |
| 218–230 | dispose 取消队列 label work 与动画导航 |

上游 Vue `setupPanZoom` L4741、rAF L4752、轮廓 L4793、label L4832、动画 L4874–4876。迁移目标是这些不变量，而非 Vue ref/reactivity 细节。旧 legacy `positions()` 的 140 步 O(n²) 松弛是静态代码推导；不宣称生产性能已差到某个实测阈值。

## 04 / Wiki：从“Markdown 显示器”到“工程知识阅读器”

`WikiBrowser.vue`（blob `17643718a170fa7a5c1a69c7ad409c8552266cb8`，7365 行）。原版基于 Vue、TDesign，React 只移植数据与交互原则。

| 区域/交互 | 原版源码证据 | Pair-KB 验收标准（提议） |
|---|---|---|
| 左栏 | L205–425，Index、分类 tabs、Tree/List、目录操作、RecycleScroller L398，IntersectionObserver L2060+ | 240–280px，目录可折叠、选中可见，搜索/清除可用，空结果不误作空库；长列表分页/虚拟化，按稳定 pageId，不按文件名 |
| 阅读导航 | L436–439 返回，`selectPage` L3724，`navigateToSlug` L3744，`handleContentClick` L2233 | 点击 wikiLink 进入授权页面，历史栈和滚动恢复；键盘／浏览器返回行为一致；不存在的 slug 清晰显示 |
| 元信息 | L444–546 title、type/version/source、alias、lead、问题提示 | 标题、摘要、页面类型、revision、review、来源数量及更新日期（仅后端提供时）明确；不把生成内容当审阅通过 |
| Reader | L5957–5975 padding 24px、lead line-height 1.65；L6306–6490 h1–h6、段落、列表、块引用、代码、图、WikiLink、表 | 宿主 token + 建议 max-width 760–840px（这是 Pair-KB 增补，非上游数值），正文 14–16px、行高 1.65–1.85；表格横向独立滚动；公式与代码可读；图片打开不跳转错误域 |
| 引用 | L631–646 backlinks 与 source refs；`parsedSourceRefs` L1414 | inspector 可定位 docId、versionId、chunkId、页/段（真实存在才显示）；打开同版原件；无权限/源不存在明示 |
| Markdown 安全 | L836 `sanitizeMarkdownHTML` / `hydrateProtectedFileImages`，L1705 sanitize；L2160 `renderedContent` | 使用 DSH 安全 GFM/TeX，不直接 dangerouslySetInnerHTML；内部 wiki://、证据引用由白名单 resolver 处理，外部链接校验，远程图片默认不泄露敏感内容 |
| 版本和冲突 | L604–625 冲突提示，L3118 保存；legacy expectedRevision 已存在 | 保留 optimistic concurrency；409/版本冲突提供“查看最新、对比、保留草稿、提交提案”，不能静默覆盖；恢复生成新版本，旧引用不变 |
| 状态反馈 | L212–225 任务/问题，L245 搜索空态，L418–425 无内容，L670–696 Index 加载/空态 | 局部 skeleton 或 indeterminate；明确空结果、离线、部分、错误、权限；重试同请求，避免二次上传；Wiki 可用但 Graph 离线时不要封锁整库 |

阅读区域可以有“关联 / 来源 / 历史 / 审阅”右侧 Inspector（300–360px，可折叠）；它是 Pair-KB 产品规格 L48+ 的要求，不应把 WeKnora 的 footer 或 graph drawer 错说为同款三栏。默认先显示本页目录，再展示出链/反链；来源用精确版本与 locator。工程正文引用点击与图谱跳转共用导航服务。

## 05 / DSH 组件与设计规范：真实 export、推荐替代和边界

DSH `packages/client/ui-primitives/src/client/index.ts`（blob `d99311126a428f8ab14f45fc70738c63a0898454`）实际导出如下组件。官方 `ui-primitives` README 明确 `/client` 是浏览器入口、组件不依赖 Cordis、调用者提供本地化文案；legacy 旧代码 L5 使用根包 import，**按宿主实际锁定版本确认入口，不盲目替换。**

| 功能 | 复用真实组件（源码出口） | 改造方法 |
|---|---|---|
| 行为按钮/图标 | `Button` L19、`Tooltip` L76、icons L133 | toolbar/ghost/outline/primary 统一；每个 icon-only control 有 aria-label 和 Tooltip |
| 左栏/筛选 | `Input` L37、`DisclosureRow` L10、`Pill` L25、`SegmentedTabs` L26、`Checkbox` L36 | 目录树复用行/展开样式，树的键盘语义由 feature 实现；虚拟化使用现有依赖 |
| 菜单与弹窗 | `Menu` L39、`MenuSurface` L40、`Modal` L53、`useModalLayer` L52 | 菜单支持键盘、嵌套层 Esc 与焦点恢复；版本冲突/危险恢复在 Modal 中 |
| 状态 | `StateDot` L8、`Toast` L79；README `DetailDocument` | 状态文字配合点；持续失败/权限留 inline，不只 Toast；初次加载 skeleton |
| 阅读/差异 | `MarkdownText` L129、`MarkdownDelegateProvider` L125、`DiffBlock` L109 | Markdown 继续使用安全渲染器；WikiLink 与来源交互走业务 resolver；Diff 不等于简单展示两段全文 |
| 分屏 | `ui-layout`、`ui-sidebar`、`ui-dockkit` README | 保留宿主已有 panel；dockkit 标为 internal engine，锁版本、不要直接复制成新 public API |

DSH `docs/web-styling.md` L5–36 及 `packages/client/AGENTS.md` 要求：`ui-theme` 为主题权威；feature CSS Modules + clsx；使用 `--dsw-alias-*` 语义变量，禁止字面 palette、Tailwind/额外组件库；0.5px 中性发丝边；菜单用共享 material；浮层用 elevation 而不叠加中性 border；hover 在 `(hover:hover)`；键盘 focus、reduced motion；Markdown 资源链接遵从宿主样式。`ui-theme` 根据 light/dark/system 生成 snapshot；不要自行写宿主全局主题 attribute。所有可见字符串、提示、ARIA 进入 locale。Graph 颜色从主题语义解析，不把图谱颜色硬编码进生产 CSS。

已有 legacy `knowledge.module.css` 已使用 `--dsw-alias-label-primary`、`--dsw-alias-bg-layer-1`、`--dsw-alias-border-l2` 等；复用而不是重置。下列是推荐局部 token 接线（以实际宿主 token 清单为准）：

```css
/* 新增局部规则，不覆盖宿主 root */
.reader { min-width: 0; overflow: auto; color: var(--dsw-alias-label-primary); }
.readerInner { max-width: 820px; margin-inline: auto; padding: 24px; }
.side { background: var(--dsw-alias-bg-layer-1); border-inline-end: .5px solid var(--dsw-alias-border-l2); }
.link { color: var(--dsw-alias-link); font-weight: 500; }
@media (hover: hover) { .link:hover { text-decoration: underline dotted; } }
```

独立 HTML 使用自定义主题变量，仅为了离线运行，**不是已套用 DSH token 的生产实现**；其中示意 1px 边框、自制 SVG 图标、native `<dialog>` 以及不同 modal 视觉与 DSH 精确规范有差异。正式接入须换回共享组件与主题规则。

## 06 / React + Cordis 适配蓝图（不是生产补丁）

### 6.1 先对齐已存在的业务契约

保留实际 `KnowledgeController` 的 `wikiList(kbId)`, `wikiPage(kbId,path)`, `wikiGraph(kbId)`, `editWiki(kbId,path,content,expectedRevision)` 与 `native(kbId,'graph.read',{query,type},signal)`。`page.history` 已由 WikiHistory 调用。新签包接口必须以当地源码与真实响应为准；下列只是前端内部 VM，不是新增服务 API 名称。

```ts
// Proposed view contracts; adapt real responses, no fabricated fields.
type Load<T> =
  | { kind: 'loading' }
  | { kind: 'ready'; value: T; revision: string; partial?: boolean }
  | { kind: 'empty'; reason: 'no-data' | 'no-match' }
  | { kind: 'error' | 'offline' | 'denied'; message: string; retryable: boolean };
type Evidence = {
  documentId: string; versionId?: string; chunkId?: string;
  locator?: string; quote?: string; // absent remains unknown
  kind: 'direct' | 'inferred' | 'endpoint-context' | 'unknown';
};
type ViewMode = 'wiki' | 'entity' | 'evidence';
type EdgeVM = {
  id: string; from: string; to: string; label: string;
  directed: boolean; evidence: Evidence[];
};
type GraphVM = {
  mode: ViewMode; kbId: string; nodes: NodeVM[]; edges: EdgeVM[];
  totalNodes?: number; partial: boolean; revision: string;
};
type NodeVM = {
  id: string; label: string; kind: 'page' | 'entity' | 'document' | 'chunk';
  pageId?: string; type?: string; linkCount?: number;
};
```

WikiGraph 的 `pageId/path/slug`、EntityGraph 的 canonical entity ID 与 evidence IDs 必须独立，不能用标题作为主键；证据文档版本必须不可变。旧 Reference 的 documentId/page/quote/url 如果没有真实 versionId 或 chunkId，标记 unknown，不生成假的逐条证据。Wiki link 边从链接 API 取，Entity relation 从实体 API 取，Evidence 边从明确 provenance 取；同一份来源不代表两个实体之间有关系证据。

### 6.2 直接移植纯 TS，不复制 Vue

建议新代码目录以现有 package 真实路径为准；下列路径仅表达模块职责。

```text
ui-knowledge/
  controller.ts              # 保留真实 transport/取消/授权/快照
  stores.ts                  # 保留 view store，增加 pane/selection/nav state
  wiki/
    WikiExplorer.tsx          # 目录、search、分页与 selected row
    WikiReader.tsx            # DSH MarkdownText + source resolver
    WikiInspector.tsx         # Related, Sources, History, Review
  graph/
    adapter.ts                # normalize IDs, edges; preserve provenance
    upstream/wikiGraphLayout.ts # 固定上游 commit + license/notice
    viewport.ts               # 无 React 的 transform/scheduler
    GraphExplorer.tsx         # mode, scope, filters, inspectors
    GraphSurface.tsx          # SVG/Canvas renderer (presentational)
    layout.worker.ts          # 超预算时启用，避免阻塞 UI
  tests/                      # 原上游算法+视口不变量+真实接口+浏览器
```

直接复用示意（原上游类型字段已核对；完整模块需在本地编译）：

```ts
import { buildGraphLayout, graphNodeRadius, visibleGraphLabels } from './upstream/wikiGraphLayout';
const ordered = [...vm.nodes].sort((a,b) => a.id.localeCompare(b.id));
const nodes = ordered.map(n => ({
  slug: n.id, title: n.label, page_type: mapKindToLayoutType(n),
  link_count: n.linkCount ?? incidentDegree(n.id, vm.edges),
}));
const edges = vm.edges.map(e => ({ source: e.from, target: e.to }));
// stablePrior keyed by kbId + graphMode + dataRevision; filter snapshots preserve existing positions.
const layout = buildGraphLayout(nodes, edges, viewportWidth, viewportHeight, stablePrior);
const radius = graphNodeRadius(nodes[0]?.link_count ?? 0);
// visibleGraphLabels receives screen-space bounding boxes, not world coordinates.
```

实际生产图谱要做唯一 ID 校验、过滤 dangling endpoints、处理自环与重复有向边；上游 `link_count` 需要区分后端全库度数与局部可见度数（避免把 offscreen 节点标为 unlinked）。`mapKindToLayoutType`、`incidentDegree` 是建议适配函数，不是现成 API。算法源建议原文件保留版权及 NOTICE，并核查上游文件许可与依赖；未把上游文件复制进 HTML。

### 6.3 视口调度（可复用的独立代码模板）

```ts
// Render-time state is separate from per-frame geometry. Illustrative, not a shipped patch.
export function makeViewportScheduler(draw: (view: View) => void, labels: () => void) {
  let raf = 0, disposed = false;
  let view: View = { x: 0, y: 0, k: 1 };
  const queueLabels = () => {
    if (raf || disposed) return;
    raf = requestAnimationFrame(() => { raf = 0; if (!disposed) labels(); });
  };
  return {
    zoomAt(f: number, px: number, py: number) {
      const k = Math.max(.2, Math.min(4, view.k * f));
      view = { k, x: px - (px - view.x) * k / view.k,
                  y: py - (py - view.y) * k / view.k };
      draw(view); queueLabels(); // zoom writes transform synchronously
    },
    pan(dx: number, dy: number) {
      view = { ...view, x: view.x + dx, y: view.y + dy }; draw(view); // no label pass
    },
    invalidateLabels: queueLabels,
    dispose() { disposed = true; if (raf) cancelAnimationFrame(raf); raf = 0; },
  };
}
type View = { x: number; y: number; k: number };
```

正式版本再扩充 ResizeObserver、pointer capture、touch/pinch、轮廓缓存、动画焦点和箭头端点，并将所有事件解绑、Worker terminate、请求 abort 接入 effect cleanup。缩放时以图坐标 `(cursor - translate)/scale` 固定指向点；pan-only 可以缓存标签，因为相对碰撞不变；如果实现视口裁剪，须明确边界刷新策略，不应错误承诺永不更新。

### 6.4 Cordis 原生集成路径

已核查 PAIRNEW legacy `index.ts:24–67` 注册 `sidebar.navigation.action`、`shell.overlay`、`conversation.input.left`，共享 view store 与 `controller.face()`；无需再做入口。DSH `docs/subsystems/web-client.md` 描述 Host 权威、Remote、Client Model、UI adapter、Slots、React 的单向链路；`docs/subsystems/slots.md` 描述 `ctx.slots.register()`。保持现有 `ctx.effect` 的 start/dispose，UI 通过 props/observable 获取快照，组件本身不访问 `ctx`、不直连 SQLite/Neo4j、不在 render 发请求。

```text
Pair-KB shared daemon (authoritative evidence, Wiki, versions)
    ↓ existing scoped API / SDK; abort + auth
KnowledgeController / client model (stable snapshots, request generation)
    ↓ controller.face() / host Slot registration
KnowledgeWorkspace (existing navigation and pane store)
    ├─ WikiExplorer → WikiReader → Evidence/History Inspector
    └─ GraphExplorer → GraphSurface → same Inspector and navigation
    ↑ user actions through injected callbacks; no duplicate source of truth
```

不同产品形态复用同一 UI 组件与 VM adapter；嵌入 PAIR 由现有 Cordis Slot 挂载，独立 Web/desktop 由独立 shell 的 provider 挂载。两者不能各自维护一份权威数据库。插件停用只释放 UI 与其订阅，不能停止其他 Agent 正在使用的 daemon。DSH 官方 developer preview 接口可能变化，使用宿主已固定依赖和版本锁；不为 UI 升级而整体升级 Harness。

## 07 / 可量化验收标准（建议门槛，不是已测结果）

### 7.1 视觉与可用性

固定 1440×900、1280×800、1024×768、390×844，100%/125% Windows 缩放，macOS Retina 及 light/dark；截图同时记录签包/commit/fixture/hash。对照同一数据、同一状态、同一 viewport，不拿空页面对满页面。

| ID | 验收操作 | 通过标准 |
|---|---|---|
| V01 | Workspace 全页 | 主要操作 1–2 层内可达；左/右可折叠；阅读区 760–840px 上限（窄屏自适应）；无整体横向溢出、双边框、截断关键操作 |
| V02 | 正文包含 3 级标题、长表格、代码、公式、图、中文长标题 | 标题明显区分、表格局部滚动、正文行高 1.65–1.85；100%/125% 无遮挡；代码/图 caption 不漂移 |
| V03 | WikiLink/反链/搜索/返回 | 10/10 固定路径跳到正确稳定 ID；返回恢复原选中和滚动位置；同名页正确区分；空搜索与空库不同 |
| V04 | 来源点击、版本回读 | fixture 中每个引用都对应同版来源；真实原件抽查 SHA-256 完全一致；定位不得比解析器支持精度更细 |
| V05 | 编辑、冲突、历史与恢复 | 冲突不丢草稿、不覆盖历史；恢复创建新 revision；权限拒绝有理由；Git 历史与运行时 revision 区分 |
| V06 | Graph 全局、邻域、三种语义 | 标示 mode、方向、类型、节点/边的可见及总量；partial 真实标示；稳定 ID；切换不把 wikiLink 当实体边 |
| V07 | 图谱布局与标签 | 3 个明显主题地标（仅 fixture 目标，不强行要求所有库 3 个）；同布局输入重复运行稳定；非 required 标签 0 碰撞；选中/hover 标签必见；布局不把截断误作孤立 |
| V08 | 点节点、边、搜索、缩放、扩展 | 节点详情/对应 Wiki，边证据类别与方向、邻域扩展、回全局；鼠标滚轮锚点误差 ≤1 CSS px（确定性单测）；过滤恢复保留布局 mental map |
| V09 | loading / empty / error / offline / partial / denied | 不捏造百分比，只有真正的任务可重试/取消；图谱 offline 不阻塞 Wiki；旧请求不可覆盖切换后的新库 |
| V10 | 主题、键盘、可达性 | 正文对比度 ≥4.5:1，大字 ≥3:1，主要非文本 UI ≥3:1（WCAG AA 建议）；Tab 有可见 focus，Enter/Space/ESC 可用，模态 focus 恢复，reduced motion；图谱提供可操作的非图形替代列表 |

图谱色彩只是类别，不是关系可信度。可信度要用文本+线型/图标，source context 与 direct evidence 不混淆。评估 DSH 官方 whole-interface review（整体界面，而非单组件打分）。

### 7.2 性能：固定规模、分层阈值

建议参考硬件：Mac mini M4/16GB 与公司代表性 Windows 11 设备；记录 CPU、RAM、浏览器/Electron 版本、DPR、OS、签包、数据规模。冷开与热缓存分开，预热 3 次，至少 20 次重复；报 median/p95/max、失败数、主线程 long task、RSS/heap 与节点计数，保留 trace。所有阈值是初始 SLO，真实机器数据后再调整，不是上游跑分。

| ID | 数据规模 / 测试 | 建议门槛 |
|---|---|---|
| P01 | 500 / 5k Wiki 目录条目，滚动、键入、选页 | 输入反馈 p95 ≤100ms；可见 DOM 行约 viewport + overscan，5k 不全挂载；热 Wiki 初绘 p95 ≤250ms（服务/解析延迟另计） |
| P02 | 100 节点/300 边，本地快照首次布局 | 计算与渲染分离计时；首次可交互 p95 ≤300ms；不丢节点和边 |
| P03 | 1k 节点/3k 边 | 首批可交互 p95 ≤1s；布局可取消；重计算 Worker 或渐进，单个主线程 task ≤50ms；若超过则 SVG 不全量显示，测 WebGL/Canvas |
| P04 | 5k 节点/15k 边库 | 服务按需取可见子图，默认建议可见上限 500–1k，显示 partial 和总量；5k 不是要求全渲染；定位到未加载节点能定向加载 |
| P05 | 1k 节点可视预算内连续 2s 滚轮及拖动 | 60Hz 设备目标 frame p95 ≤33ms；每帧 label pass ≤1；纯 pan 标签 pass=0；不出现 >100ms 交互停顿；测试标签缓存 |
| P06 | 50 次切库/图谱 mount/unmount | 无悬挂 rAF、监听、ResizeObserver、Worker、请求；未完成旧响应丢弃；GC 后 retained heap 无持续增长，建议 ≤基线 10% 或解释缓存 |
| P07 | Graph 服务失效、网络断开、权限变更 | 错误可重现、切回 Wiki 不丢页面；权限立即作用于 inspector、旧引用与缓存，不暴露未授权历史 |

压测 fixture 生成规则：固定 seed，按 stable ID 生成社区/跨社区桥/高连接 hub/孤立/截断节点；增加同标题、中英文长标签、反向及多重关系，记录原始节点和边数；保留 100/1k/5k 图的 JSON 与性能日志。性能采样不得在同一帧 console 输出所有节点，避免测量污染。不要用本次 18 节点离线样板的速度替代压力测试。

### 7.3 真正的端到端产品门槛

1. 同一签包、同一脱敏 IRPS 输入、同一模型/开关时机，从真实入库→Wiki→关系→同版原件。历史 3/23 覆盖缺口首先核查现有 backfill 机制，若已实现仅验收；否则补指定文档的 Wiki 生成入口，幂等且不重传原件。
2. 各引擎分开衡量：Wiki 逐来源覆盖、陈述准确、引用版本一致；Entity 关系抽样核对 direct/inferred/endpoint-context/unknown；RAG 问答不由 UI 图谱美观度替代。
3. 真实业务测例建议至少 10 个工程问题、30 条关系（含跨文档、推断、无证据）、10 条引用、3 个版本冲突、1 次冷开，结果分 pass/partial/fail/not-run；真实签包生产门槛为 P0 全过且没有数据丢失/错版/越权。
4. Mac 与 Windows 11 同版本分别跑真实浏览器/桌面验收；独立入口和 PAIR 插件读取同一 Profile 实例时核对 IDs 和权限。签包、真实服务/版本、可用性三者分别记录。

## 08 / 独立离线交互样板：验收路径和已测试范围

样板 `index.html` 使用同一组合成 IRPS 语料：18 个 Wiki 页面，7 个来源片段，78 条有向 WikiLink，28 条语义关系。三类图谱分别为 Wiki 链接、Entity 关系、Evidence 页面引用；样板以页面 ID 简化实体 ID 映射，生产必须独立建模。无真实模型、PDF、Word、SQLite、Neo4j、API、Git 或 PAIR 宿主，全部来源均标示合成。可用 Chrome/Edge 直接打开，无 localhost 或 CDN；浏览器若限制本地文件，使用静态 HTTP server 或导入 HTML（无需依赖安装）。

**推荐验收操作**：打开轴向气隙→点击 [03] 查看 `IRPS_ME_DesignSpec.pdf` 示例 C.2 与定位→从 WikiLink 跳转再返回→编辑提案→Diff→图谱定位→Entity 关系选择→检查无直接证据与模型推断→邻域/扩展→Evidence 搜索“公差链计算记录”→返回 Wiki；打开验收清单可模拟状态与导出手工勾选 JSON。切换深浅主题与窄屏。

| 样板实现 | 对应生产需求 | 本次证据 |
|---|---|---|
| Wiki 三栏、目录/列表、搜索、引用、反链、返回、表格/公式/图表 | 阅读与导航 | Chromium 1440×900 冒烟通过核心路径 |
| 本地编辑提案与 Diff | 不覆盖 Wiki，审阅意识 | 已测试草稿与 Esc；非实际 Git/并发冲突 |
| 3 个 graph mode，搜索，选择节点/边，邻域 1–3 跳 | 探索、证据语义 | 已测试 18 Wiki 节点、28 Entity 边、25 Evidence 节点；检查 R08/R10/R15 |
| 视口 zoomAt、rAF 标签避让、纯 pan 缓存 | 交互稳定 | 实测 wheel label pass 1→2，纯 pan 2→2；小 fixture 不是性能 SLO |
| 工程域布局、动态 degree 半径、每域地标、缩放标签密度 | 图谱清晰性 | 已运行；**不是 Louvain、不是上游 buildGraphLayout、非真正 force layout**；原型 detail slider 控制标签，不是上游节点细节层级 |
| 合成状态模拟、主题切换、手工勾选 | 状态体验 | 实测 graph offline → Wiki 可读、dark、勾选；未穷尽每个状态 |
| 390×844 窄屏 | 响应式 | 实测打开目录→选页→关闭目录→图谱，无整体溢出；未做真实 iOS Safari/触摸 pinch 或 Windows 测试 |

测试方式：当前容器 Chromium headless、Playwright。环境策略阻止 `file://` 导航（ERR_BLOCKED_BY_ADMINISTRATOR）；因此测试用 `page.set_content` 注入完整 HTML 字节，仍由真实浏览器 DOM/JS 执行。没有外部依赖、没有 JS page error。此限制不是样板在真实用户浏览器的失败，也不能声称已经实测用户本地 file:// 打开。随包 `browser-smoke-test.py` 可复跑，截图取自该次测试。截图是验证资料，不是用户最终产物；以交互 HTML 为主。

仍未实现的原型细节：生产权限/真实编辑冲突、持久化历史/页面滚动恢复、原始文件真实下载、完整 Graph 键盘 roving/非图形替代列表、节点级 detail、Louvain / Worker / 1k–5k 压测、全浏览器与双平台。Wiki 样例中 reciprocal 有向边可重叠，生产应采用弯边或聚合表示并提供明确的边选择器。原型不做生产验收代签；手工检查清单默认未勾选。

## 09 / 实施顺序与不重复开发规则

| 阶段 | 具体动作 | 退出条件 |
|---|---|---|
| P0-0 库存 | 在 Runner 恢复后只读确认 Pair-KB、PAIRNEW 活跃项目实际 HEAD/dirty diff、签包资源、入口、已有 HTML/测试、API capability；记录文件 SHA 与运行签包；检查现存 Louvain/图谱模块、Wiki tree、组件复用和实际调用 | 对每个矩阵项标记 implemented/partial/absent/unknown，已有功能指向文件和真实截图；不执行重建或迁移旧数据 |
| P0-1 契约 | 固定现有真实服务接口、版本证据、数据样本；保留已有测试；仅补缺字段与受控查询，先核验真实 IRPS backfill | 三类图谱语义分离；同版原文，Graph offline 不封锁 Wiki，旧数据未修改 |
| P0-2 Wiki | 将现有 reader 与 tree 接到 DSH controls、统一导航和来源 inspector，版本冲突及状态反馈 | V01–V05、V09、V10 通过；不重写 Markdown 引擎和 Wiki builder |
| P0-3 Graph | 评估复用固定版 layout TS 与测试；接入现有 SVG/renderer、viewport、选择/搜索/详情；先真实 Wiki graph，再实体图；证据图仅暴露可查关系 | V06–V08、viewport 10 项不变量；P02/P03/P05 实测；无虚构边与证据 |
| P1 | 超预算策略、分页/虚拟列表、Worker、Canvas/WebGL 选型；真实跨平台与代表性工程师使用验证 | P01–P07 真实报告，Mac/Win 同版、完整证据闭环 |

**决策闸门：** 若当前活跃实现已经具备某项功能且真实测试通过，只补回归与视觉一致性；若未知，先读取代码及响应，禁止默认“从零实现”。任何修改只在隔离工作树验证；不自动切换日用包、迁移库结构或删除已有 Pair-KB。最终用同一套真实 IRPS 数据进行签包验收，不将本 HTML 的勾选当生产通过。

## 10 / 固定源码索引（可逐行复查）

以下为 GitHub commit 固定链接；仓库访问权限以用户账户为准。历史实测材料为上面列出的用户已有报告，并非本次重新跑测。

**Pair-KB / PAIRNEW**

- [Pair-KB main 固定树](https://github.com/LiuChang0225/pair-kb/tree/063ea7cc47fa34e10719086039d6a245f7f6891d)；[README L6–22、76–110](https://github.com/LiuChang0225/pair-kb/blob/063ea7cc47fa34e10719086039d6a245f7f6891d/README.md#L6-L22)；[06-ui-ux.md 固定版（§4 Wiki、§5 Graph、§9 验收、§11 Git）](https://github.com/LiuChang0225/pair-kb/blob/063ea7cc47fa34e10719086039d6a245f7f6891d/docs/06-ui-ux.md)；文件 blob `6e4da099e06183812c01500af554c8b64f0a514f`。
- [PAIRNEW legacy views.tsx L515–615](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/views.tsx#L515-L615)；[圆周 Graph L734–776](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/views.tsx#L734-L776)，blob `e3606aa334e27c4997f127a2666018fd3ea16f51`。
- [entity-graph.tsx L21–61](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/entity-graph.tsx#L21-L61)；[交互 L67–189](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/entity-graph.tsx#L67-L189)，blob `b31aec04f0893a04ce008a051d3426927a933df4`。
- [controller.ts L345–413](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/controller.ts#L345-L413)；[index.ts L24–67](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/index.ts#L24-L67)；[wiki-history.tsx L19–57](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/wiki-history.tsx#L19-L57)；[knowledge.module.css](https://github.com/LiuChang0225/PAIRNEW/blob/7c417a29371e332f74be1d7e7d31df5995d84fb7/legacy/frontend/packages/client/ui-knowledge/src/client/knowledge.module.css)。

**WeKnora**

- [wikiGraphLayout.ts 固定源码](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/wikiGraphLayout.ts)：[Louvain L29–89](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/wikiGraphLayout.ts#L29-L89)、[地标 L115–227](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/wikiGraphLayout.ts#L115-L227)、[布局 L232–403](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/wikiGraphLayout.ts#L232-L403)、[label L539–563](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/wikiGraphLayout.ts#L539-L563)。
- [WikiBrowser.vue 固定源码](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/WikiBrowser.vue)：[目录 L205–425](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/WikiBrowser.vue#L205-L425)、[阅读与冲突 L431–646](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/WikiBrowser.vue#L431-L646)、[视口 L4741–4876](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/WikiBrowser.vue#L4741-L4876)、[排版 L6306–6490](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/WikiBrowser.vue#L6306-L6490)。
- [wikiGraphViewport.test.ts L72–230](https://github.com/Tencent/WeKnora/blob/72950dbb8a6644c6d148f0664bf639acf1bf20ca/frontend/src/views/knowledge/wiki/wikiGraphViewport.test.ts#L72-L230)。

**DSH / Cordis**

- [ui-primitives 实际导出](https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/client/ui-primitives/src/client/index.ts)；[组件目录及说明](https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/client/ui-primitives/README.md)；[ui-theme](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/ui-theme/README.md)。
- [Web Styling L5–36](https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/docs/web-styling.md#L5-L36)；[Client AGENTS](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/AGENTS.md)；[Web Client 架构](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/web-client.md)；[Slots](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/slots.md)；[Dockkit README](https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/packages/client/ui-dockkit/README.md)。其中标为 master 的补充架构文档读取自官方可见页面，可能随分支移动。

---

**最终验收原则：看得清、点得动、找得准、证据回得去、版本不丢失；所有状态真实可解释。** 这是源码对标与交互参考，不是对当前本机 Pair-KB 生产实现的签字验收。
