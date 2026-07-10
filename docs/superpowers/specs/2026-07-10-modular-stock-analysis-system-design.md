# Modular Stock Analysis System Design

Date: 2026-07-10
Status: Approved for design review
Workspace: `/Users/fangjie/Documents/Ts_tst`
Reference UI doc: `/Users/fangjie/Documents/Ts_tst/stockts-simplified-ui-design.md`

## 1. Goal

Build a daily-use A-share stock analysis system that is:

- modular enough that each major capability can be optimized in a separate Codex session
- integrated enough that the user still gets one coherent page-based product
- operational enough to support daily market review, portfolio review, single-stock analysis, opportunity ranking, and morning briefing
- safe enough that one module failure does not break the whole system

The system should feel like a personal professional workbench, not a heavy institutional terminal and not a report-style dashboard.

## 2. Product Shape

The product has one unified page shell and seven cooperating agents:

- 1 orchestrator agent
- 6 module agents

The primary user-facing pages are:

- `大盘`
- `持仓`
- `个股分析`
- `每日机会`
- `晨报`
- `运行中心`
- `数据与配置`

The daily workflow is:

`看大盘 -> 看持仓 -> 分析个股 -> 看每日机会 -> 生成/复核晨报`

## 3. Non-Negotiable Design Principles

### 3.1 Strong module isolation

Each business module must own its own:

- inputs adapter
- analysis logic
- output writer
- config
- output directory
- tests

Modules must not directly import each other's business analysis logic.

### 3.2 Standard artifact collaboration

Cross-module collaboration happens through standard artifacts only, not through hidden in-memory coupling.

Allowed cross-module collaboration examples:

- `morning_brief` reads public output from `market_analysis`
- `portfolio_analysis` reads public output from `market_analysis`
- `web_shell` reads `status.json` and `result.json`

Disallowed examples:

- `morning_brief` importing internal scoring functions from `opportunity_analysis`
- `web_shell` recomputing core market scores directly from raw data
- `orchestrator` reaching into private helper functions inside a module

### 3.3 Thin shell, thick modules

The page service should remain thin:

- render data
- trigger tasks
- show health and history
- collect user inputs

The page service should not become a hidden analysis engine.

### 3.4 Human-usable, not report-heavy

Pages should prioritize:

- filters
- forms
- tables
- action buttons
- short conclusions
- explicit warnings

They should not become long narration-heavy report pages.

### 3.5 Safe partial availability

If one module fails, the system should still show:

- latest successful results for healthy modules
- current failure state for the broken module
- degraded morning brief behavior when possible

## 4. Architecture Overview

### 4.1 Agents

#### Orchestrator agent

Responsibilities:

- task scheduling
- dependency ordering
- run state tracking
- module invocation
- run history persistence
- latest-success pointer management
- partial-failure handling

Non-responsibilities:

- module-specific scoring logic
- UI rendering logic
- direct editing of raw user portfolio data

#### Module agents

1. `data_ingestion`
2. `market_analysis`
3. `portfolio_analysis`
4. `stock_analysis`
5. `opportunity_analysis`
6. `morning_brief`

### 4.2 Runtime layers

The system is split into these layers:

- `app/`: UI shell and unified API facade
- `orchestrator/`: scheduling and runtime coordination
- `modules/`: independent business modules
- `shared/`: contracts, small common models, infrastructure helpers
- `data/`: raw, workspace, outputs
- `configs/`: profiles, schedules, module configs

## 5. Repository Structure

Recommended structure:

```text
Ts_tst/
  src/stock_system/
    app/
      web_shell/
      api_facade/

    orchestrator/
      scheduler.py
      runner.py
      registry.py
      state_store.py

    modules/
      data_ingestion/
      market_analysis/
      portfolio_analysis/
      stock_analysis/
      opportunity_analysis/
      morning_brief/

    shared/
      contracts/
      models/
      utils/

  data/
    raw/
    workspace/
    outputs/
      data_ingestion/
      market_analysis/
      portfolio_analysis/
      stock_analysis/
      opportunity_analysis/
      morning_brief/

  configs/
    modules/
    schedules/
    profiles/

  docs/
    architecture/
    module-specs/
    superpowers/
      specs/
```

### 5.1 Module internal structure

Each module should use the same internal skeleton:

```text
modules/<module_name>/
  inputs.py
  analyzer.py
  writer.py
  runner.py
  schema.py
  README.md
```

Optional module-local files are allowed when needed, but the top-level shape should remain predictable.

### 5.2 Shared layer restrictions

`shared/` may contain only genuinely reusable pieces such as:

- file IO helpers
- timestamps and clock helpers
- JSON and schema validation helpers
- lightweight enum and dataclass-like models
- result contract definitions
- logging utilities

`shared/` must not become a dumping ground for hidden business logic.

## 6. Module Responsibilities

### 6.1 `data_ingestion`

Purpose:

- normalize upstream data into stable internal snapshots

Inputs:

- market feeds
- news feeds
- announcement feeds
- user holdings CSV or local portfolio source
- future finance or earnings sources

Outputs:

- workspace-ready normalized snapshots
- source freshness status
- input completeness status

Non-goals:

- market scoring
- ranking opportunities
- generating morning commentary

### 6.2 `market_analysis`

Purpose:

- produce market-level judgment and market structure summaries

Core outputs:

- index state
- rise/fall breadth
- heat and trend
- sector/theme strength
- risk level
- short market headline

Non-goals:

- deciding what a specific user should do with a position
- single-stock deep scoring

### 6.3 `portfolio_analysis`

Purpose:

- evaluate the user's current holdings and daily action priorities

Core outputs:

- portfolio summary
- per-holding status
- floating PnL overview
- stop-loss distance
- urgency ranking
- today's action suggestions

Allowed dependency style:

- may read public market result artifacts
- may read normalized data snapshots

Non-goals:

- changing market module conclusions
- producing global candidate rankings for all stocks

### 6.4 `stock_analysis`

Purpose:

- analyze a single stock deeply under a stable six-dimension model

Required six dimensions:

- funds / capital flow
- price action / K line
- fundamentals
- sentiment / public opinion
- financial reports
- sector context

Core outputs:

- composite score
- trigger price
- invalidation price
- completeness score
- evidence snippets by dimension
- warnings

This module must support ad hoc single-stock execution without requiring a full daily run first.

### 6.5 `opportunity_analysis`

Purpose:

- generate a ranked observation pool for the day

Core outputs:

- candidate list
- confidence score
- reasoning
- trigger conditions
- invalidation conditions
- exclusion reasons
- configurable score-weight breakdown

Language rule:

- this module expresses observation priority, not guaranteed upside and not direct trading advice

### 6.6 `morning_brief`

Purpose:

- compose the daily pre-open or post-close brief from public module artifacts

Core outputs:

- human-readable brief markdown
- optional HTML preview
- send status
- dry-run status
- missing-data warnings

Non-goals:

- recomputing base analysis scores from raw data
- acting as a second orchestrator

## 7. Data Flow

The canonical flow is:

`raw inputs -> normalized workspace snapshots -> module runners -> output artifacts -> web shell`

### 7.1 Raw layer

`data/raw/` contains source-shaped input material such as:

- imported holdings files
- raw feed snapshots
- raw announcement pulls
- raw news pulls

### 7.2 Workspace layer

`data/workspace/` contains normalized internal data snapshots that are safe for modules to consume.

This layer exists to decouple upstream source changes from downstream analysis modules.

### 7.3 Output layer

Each module writes only to its own output directory under `data/outputs/<module_name>/`.

The system should retain:

- latest success
- current run status
- historical run records

## 8. Standard Result Contract

### 8.1 Required artifacts per module

Each module should write these artifacts:

- `result.json`
- `summary.md`
- `status.json`
- `debug.json` (optional but recommended)

### 8.2 `result.json` minimum fields

```json
{
  "contract_version": "1.0",
  "module": "market_analysis",
  "run_id": "2026-07-10T08-30-00+08:00",
  "trade_date": "2026-07-10",
  "as_of": "2026-07-10T09:31:00+08:00",
  "inputs": {
    "source_snapshot": ["market_bars", "sector_heat", "holdings"]
  },
  "summary": {
    "headline": "市场修复中但分歧加大",
    "score": 72,
    "risk_level": "medium"
  },
  "sections": [],
  "actions": [],
  "warnings": [],
  "artifacts": {
    "summary_md": "summary.md"
  }
}
```

### 8.3 `status.json` minimum fields

`status.json` should include:

- `contract_version`
- `module`
- `run_id`
- `status` (`pending`, `running`, `success`, `failed`, `degraded`)
- `started_at`
- `ended_at`
- `duration_ms`
- `data_freshness`
- `error_summary`
- `latest_success_run_id`

### 8.4 Contract evolution rule

Contracts must be versioned. Field changes must not happen silently.

Breaking changes require:

- version bump
- compatibility note
- updated contract tests

## 9. Scheduling and Execution Model

The user approved a mixed execution model:

- scheduled production runs
- manual per-module reruns
- ad hoc single-stock runs

### 9.1 Scheduled full run

Recommended morning flow:

1. validate dependencies and profile
2. check source freshness
3. run `data_ingestion`
4. run independent analysis modules in allowed order
5. trigger `morning_brief`
6. update run history and latest pointers

Recommended execution ordering:

- `data_ingestion` first
- `market_analysis`, `stock_analysis`, `opportunity_analysis`, and `portfolio_analysis` next
- `morning_brief` last

### 9.2 Manual rerun

The system must support rerunning exactly one module from the page service or CLI.

Requirements:

- rerun does not require rerunning the entire pipeline
- rerun writes a fresh run record
- rerun does not destroy prior successful results on failure

### 9.3 Ad hoc stock analysis

The user can input a stock code/name in the UI and trigger `stock_analysis` directly.

Requirements:

- independent run path
- dedicated result artifact or sub-run naming
- no dependency on full daily job completion

## 10. UI and Page Design

### 10.1 Product feel

The approved direction is a middle state:

- not a heavy institutional terminal
- not a lightweight report card dashboard
- a personal professional workbench

### 10.2 Visual direction

- deep dark workspace background
- restrained professional style
- warm accent for primary actions
- explicit green/red/yellow/blue status semantics
- strong software-shell feel

### 10.3 Core page shell

The shell includes:

- left navigation
- top status bar
- main content area

Left navigation entries:

- `大盘`
- `持仓`
- `个股分析`
- `每日机会`
- `晨报`
- `运行中心`
- `数据与配置`

Top status bar should surface:

- trade date
- market timestamp
- data confidence
- current run health
- search box
- page refresh or rerun actions

### 10.4 Core page patterns

Every main page should prefer:

- an input/filter area first
- KPI cards second
- tables/lists/structured evidence next
- actions and warnings clearly visible

Avoid:

- narration cards that explain the page itself
- large prose-heavy sections at the top
- hidden state or hidden failure conditions

### 10.5 Page-specific expectations

#### `大盘`

Must include:

- filter controls
- breadth KPIs
- trend visualization
- strong/weak theme tables
- short market conclusion

#### `持仓`

Must include:

- editable holdings form
- import CSV action
- holdings table
- account summary
- today's action list
- single-position drilldown

#### `个股分析`

Must include:

- stock input
- analysis trigger
- six-dimension result
- trigger and invalidation price
- link to add to holdings or opportunities

#### `每日机会`

Must include:

- opportunity filters
- weight configuration
- candidate ranking table
- exclusion record
- action links into stock analysis

#### `晨报`

Must include:

- config form
- generate action
- dry-run action
- send action
- send status
- editable preview

#### `运行中心`

Must include:

- per-module status
- durations
- latest artifacts
- freshness indicators
- recent alerts
- rerun actions

#### `数据与配置`

Must include:

- holdings import visibility
- module config access
- data freshness overview
- environment-safe status surfaces

## 11. Failure Handling and Degradation

### 11.1 Module-level failure rule

A failing module should:

- write its own failed `status.json`
- preserve prior successful output artifacts
- expose a short error summary
- avoid deleting usable historical outputs

### 11.2 System-level behavior

The orchestrator should:

- mark the run as partial or degraded when needed
- avoid overwriting latest-success pointers on failed runs
- continue independent modules when safe
- record dependency-related skips explicitly

### 11.3 UI behavior on failures

The page service should:

- show last successful content when available
- show current failure state separately
- show freshness and degradation flags
- avoid pretending the module succeeded

### 11.4 Morning brief degradation

If an upstream module is missing or stale, `morning_brief` may still generate output, but it must explicitly state:

- what section is degraded
- which data is stale or missing
- whether send should be considered draft-only

## 12. Testing Strategy

### 12.1 Module unit tests

Each module should have its own unit tests for:

- `schema.py`
- `inputs.py`
- `analyzer.py`
- `writer.py`
- `runner.py`

### 12.2 Contract tests

The system should validate:

- `result.json` shape
- `status.json` shape
- version fields
- mandatory sections and fields

### 12.3 Orchestrator integration tests

Test:

- dependency ordering
- single-module rerun flow
- full scheduled run flow
- failed-module isolation
- latest-success preservation

### 12.4 UI tests

Test only:

- page rendering against fixture artifacts
- rerun entry wiring
- health/state visibility
- form presence and expected actions

Do not rely on UI tests to validate business analysis correctness.

### 12.5 Sample-data regression tests

Keep stable sample datasets so that module outputs can be compared before and after refactors.

This is especially important because the user plans to optimize modules in separate Codex sessions.

## 13. Session-Friendly Development Model

This design is intentionally optimized for future multi-session work.

### 13.1 How later Codex sessions should work

A focused module session should primarily touch:

- one module directory
- its module config
- its tests
- contract adapters only if required

### 13.2 Safe replacement rule

The preferred rule is:

- preserve contract
- preserve output location
- preserve page integration behavior
- allow internal algorithm replacement

### 13.3 Per-module specs

After this system-level design is accepted, each module should receive its own detailed module spec.

Suggested module specs:

- `data-ingestion-module-spec`
- `market-analysis-module-spec`
- `portfolio-analysis-module-spec`
- `stock-analysis-module-spec`
- `opportunity-analysis-module-spec`
- `morning-brief-module-spec`
- `web-shell-and-run-center-spec`

## 14. Delivery Phases

### Phase 1

- repository skeleton
- shared contracts
- orchestrator scaffolding
- page shell scaffolding
- run center base UI

### Phase 2

- `data_ingestion`
- `market_analysis`
- `portfolio_analysis`
- sample-data end-to-end flow

### Phase 3

- `stock_analysis`
- `opportunity_analysis`
- single-stock ad hoc flow

### Phase 4

- `morning_brief`
- preview generation
- dry-run
- send workflow

### Phase 5

- richer run center
- historical run browsing
- degradation polish
- configuration page polish

## 15. Out of Scope for First Implementation

The first implementation should not include:

- a distributed multi-service deployment topology
- a heavy real-time event-driven streaming stack
- a complex frontend state-management framework before the workflow is proven
- cross-module shared hidden scoring engines
- broker-style trading execution behavior

## 16. Success Criteria

The design is successful if:

- one module can be refactored without forcing edits across all other modules
- one module failure does not destroy overall usability
- the user can rerun one module from the UI
- the user can inspect module state from one run center
- the user can produce a morning brief from public module artifacts
- the UI feels like a daily-use workbench rather than a static report viewer

## 17. Open Follow-Up Work After This Spec

After user review of this system design, the next step is to create an implementation plan that:

- establishes the repo skeleton
- defines the first contract package
- sequences Phase 1 delivery
- identifies test fixtures and sample datasets
- splits work into module-safe milestones
