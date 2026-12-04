# PAIR KB · Architecture Diagram Collection

v0.5 目标架构。以下 Mermaid 图是可随 Git 维护的设计源，不是现有源码依赖图、运行截图或实测结果。GitHub 支持在 Markdown 中渲染 Mermaid。详细规格见各章节。

## 1. One Core, Multiple Product Modes

```mermaid
flowchart TB
    subgraph Primary["PAIRNEW release: pinned, enabled by default"]
        A["PAIR Native Knowledge Workspace"]
        B["Built-in Cordis Adapter"]
        A --> B
    end
    subgraph External["Standalone agent integrations"]
        C["Codex"]
        D["GitHub Copilot"]
        E["Other agents / automation"]
    end
    B --> S["SDK / REST"]
    C --> M["MCP"]
    D --> M
    E --> M
    E --> L["CLI"]
    S --> K["PAIR KB shared local service"]
    M --> K
    L --> K
    K --> R["RAG"]
    K --> W["LLM Wiki"]
    K --> G["Neo4j / GraphRAG"]
    R --> U["Unified knowledge and evidence"]
    W --> U
    G --> U
    U --> P["Parser / source / lifecycle"]
    S -. future remote provider .-> N["Enterprise Knowledge Server"]
    classDef primary fill:#dbe4ff,stroke:#6178c4,color:#172554
    classDef core fill:#dbeafe,stroke:#4782c5,color:#17365b
    class A,B primary
    class K,R,W,G,U,P core
```

箭头只从入口指向知识核心，核心不反向依赖 PAIRNEW。插件和独立服务在同一 Pair-KB 仓库开发；PAIRNEW 只固定已验收的版本，两边发版互不等待。企业部署为未来扩展。详见 [ADR-0004](adr/0004-independent-delivery.md)。

## 2. Shared Local Daemon

```mermaid
flowchart TB
    A["PAIR"] --> PA["Cordis service manager"]
    B["Codex"] --> MB["MCP bridge"]
    C["Copilot"] --> MB2["MCP bridge"]
    D["Shell / automation"] --> CL["CLI client"]
    PA --> L["Discover / ensureRunning(profile)"]
    MB --> L
    MB2 --> L
    CL --> L
    L --> D1["One daemon per OS user / Data Home / Profile"]
    D1 --> DB["SQLite / FTS5 / sqlite-vec"]
    D1 --> G["Neo4j"]
    D1 --> F["Raw files + job state"]
    classDef shared fill:#dbeafe,stroke:#4782c5,color:#17365b
    class L,D1 shared
```

```mermaid
sequenceDiagram
    participant P as PAIR
    participant C as Codex MCP
    participant L as Profile startup lock
    participant D as Daemon
    participant J as Persistent jobs / storage
    P->>L: ensureRunning
    L->>D: start if absent, health handshake
    D->>J: initialize / recover
    D-->>P: authorized connection
    C->>L: ensureRunning
    L->>D: discover existing instance
    D-->>C: authorized connection
    P->>D: release lease on exit
    C->>D: search
    D-->>C: evidence-backed result
    Note over D,J: Other clients and jobs remain active
```

See [Daemon Lifecycle](11-daemon-lifecycle.md).

## 3. Cordis Plugin Composition

```mermaid
flowchart TB
    H["PAIR Cordis host"]
    H --> P["Knowledge native plugin"]
    subgraph Plug["Host-specific integration only"]
        A["UI / navigation"]
        B["Native tools"]
        C["Project context / citations"]
        D["Service manager / settings"]
        E["Identity / permission adapter"]
        F["Optional model gateway adapter"]
        X["Knowledge facade"]
        A --> X
        B --> X
        C --> X
        D --> X
        E --> X
    end
    P --> A
    P --> B
    P --> D
    X --> SDK["TypeScript SDK"]
    SDK --> API["Independent Knowledge API"]
    API -. authorized model route .-> F
    F --> M["PAIR Model Gateway"]
```

See [Cordis Plugin](10-cordis-plugin-spec.md).

## 4. Unified Interface Stack

```mermaid
flowchart TB
    A["PAIR UI & Agent"] --> S["Cordis / SDK"]
    B["MCP-compatible agents"] --> M["MCP stdio / HTTP"]
    C["Shell / scripts"] --> L["CLI"]
    D["External apps"] --> R["REST client"]
    S --> V["PAIR KB API v1"]
    M --> V
    L --> V
    R --> V
    V --> AUTH["Auth / scope / version / pagination"]
    AUTH --> KB["Knowledge domain services"]
    KB --> K["RAG / Wiki / Graph / jobs"]
    SK["Knowledge Skill"] -. workflow guidance .-> A
    SK -. workflow guidance .-> B
```

See [Agent Integration](12-agent-integration.md).

## 5. Model Routing

```mermaid
flowchart TB
    C["Knowledge tasks"]
    C --> R["Capability router"]
    R --> E["Embedding"]
    R --> RR["Rerank"]
    R --> W["Wiki compilation"]
    R --> G["Graph extraction"]
    R --> V["VLM / optional ASR"]
    E --> A["Authorized provider selection"]
    RR --> A
    W --> A
    G --> A
    V --> A
    A --> ST["Standalone providers"]
    A -. optional .-> PG["PAIR Model Gateway"]
    ST --> M["Configured model endpoints"]
    PG --> M
    A --> U["Unavailable / paused job if no authorized provider"]
```

No silent model fallback or automatic use of external Agent subscriptions. Model and index versions stay bound.

## 6. Knowledge Compilation & Evidence

```mermaid
flowchart TB
    RAW["Raw documents / folders / connectors"] --> V["Immutable document version"]
    V --> P["Parser / structured content"]
    P --> C["Chunks and source locators"]
    C --> R["RAG: FTS + vector + rerank"]
    C --> W["Wiki: candidate extraction / map / merge / finalize"]
    C --> G["Graph: entity and relation extraction"]
    W --> WP["Wiki pages / index / backlinks"]
    G --> N["Neo4j: mention entities and relations"]
    R --> E["Unified evidence and version IDs"]
    WP --> E
    N --> E
    E --> CE["Canonical entity / relationship evidence"]
    CE --> X["Wiki / Entity / Evidence explorer"]
    E --> X
    X --> H["PAIR Agent & human review"]
    H -. approved writeback .-> V
```

Wiki Graph is a page-link view; Entity Graph describes semantic relations; Evidence Graph provides provenance. Writeback creates an approved source version or a derived knowledge revision, not overwrites original source.

## 7. Three Knowledge Graph Views

```mermaid
flowchart LR
    subgraph W["Wiki Graph"]
        A["Air Gap page"] --> B["Design Rules page"]
        B --> C["Validation page"]
    end
    subgraph G["Entity Graph"]
        D(("Air Gap")) -->|affects, if evidenced| E(("Signal"))
        F(("Target Wheel")) -->|related to| D
    end
    subgraph EV["Evidence Graph"]
        V["Document version"] --> CH["Chunk / locator"]
        CH --> RE["Relationship evidence"]
    end
    A -. describes .-> D
    A -. cites .-> CH
    RE -. supports .-> E
```

Illustrative graph only; no engineering facts are asserted.

## 8. Profile Isolation

```mermaid
flowchart TB
    P["PAIR"] --> A["Client grant A"]
    C["Codex"] --> B["Client grant B"]
    X["Test agent"] --> T["Test grant"]
    A --> D["engineering daemon"]
    B --> D
    T --> D2["development daemon"]
    D --> KB1["Engineering KBs (scope enforced)"]
    D2 --> KB2["Development KBs"]
    KB1 --> S1["Isolated SQLite / files / graph scope"]
    KB2 --> S2["Isolated SQLite / files / graph scope"]
```

One daemon per Profile, not one daemon globally across distinct data spaces. Graph namespace/database/instance isolation must be verified.

## 9. Distribution / Repository

```mermaid
flowchart TB
    G["pair-kb monorepo"]
    G --> E["Go engine / API / daemon / CLI / MCP"]
    G --> P["Cordis plugin + SDK + UI"]
    G --> S["Knowledge Skill + integration templates"]
    E --> B["Versioned binary releases"]
    P --> PM["PAIR plugin distribution"]
    S --> SK["Agent skill package"]
    B --> U["Standalone users"]
    PM --> PU["PAIR users"]
    PU --> B
    SK --> U
    U --> D["Shared local service and Profile"]
    PU --> D
```

See [Product Modes](09-product-modes.md).

## 10. Native UI Information Architecture

```mermaid
flowchart TB
    P["PAIR Activity Bar"] --> K["Knowledge Hub"]
    K --> W["Knowledge Workspace"]
    W --> O["Overview / KB wizard"]
    W --> L["Library"]
    W --> WI["Wiki"]
    W --> G["Graph"]
    W --> S["Search / Retrieval Lab"]
    W --> SO["Sources"]
    W --> J["Jobs"]
    W --> I["Integrations"]
    W --> ST["Settings"]
    WI --> IN["Inspector: links / entities / sources / history / review"]
    G --> IN
    L --> IN
    I --> C["Client grants / MCP setup / skill / service status"]
```

See [UI/UX](06-ui-ux.md). Prior UI wireframes remain part of the design baseline.

## 11. Git-backed LLM Wiki: live database and portable history

```mermaid
flowchart TB
    A["PAIR / Codex / Copilot"] --> API["Authorized Knowledge API"]
    API --> W["SQLite Wiki / page revisions"]
    W --> O["Durable batch event"]
    O --> V["Deterministic Markdown Vault"]
    V --> G["Local Git repository"]
    G --> B["Branch / proposal / diff / tag"]
    B --> R["Review & controlled import"]
    R --> API
    G -. explicitly approved .-> REM["Optional private / enterprise remote"]
    API --> X["Affected index / graph reconciliation"]
    X --> N["RAG / Neo4j"]
    W --> E["Evidence and revision mapping"]
    E --> V
    classDef core fill:#dbeafe,stroke:#4782c5,color:#17365b
    classDef git fill:#e8def8,stroke:#9172be,color:#3c235a
    class API,W,O,E,X core
    class V,G,B,R git
```

```mermaid
sequenceDiagram
    participant A as Agent / Human
    participant API as Knowledge API
    participant W as SQLite Wiki
    participant S as Snapshot worker
    participant G as Local Git
    A->>API: Ingest / approved knowledge update
    API->>W: New revisions + durable event
    S->>W: Read coherent batch
    S->>G: Export, stage, commit
    G-->>S: Commit SHA
    S->>W: Record snapshot mapping
    A->>API: Read commit / compare / propose restore
    API-->>A: Diff + provenance + impact
    A->>API: Authorized approval
    API->>W: New live revisions
    Note over W,S: Reconcile affected indexes, graph and next snapshot
```

SQLite is authoritative; Git captures the Wiki projection, not full runtime state. Branch/restore is reviewed input through API. Full backup includes DB, raw files, graph and Git. See [14 Git-backed Wiki](14-git-backed-wiki.md).
