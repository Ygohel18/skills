---
name: recursive-codebase-intelligence
description: >
  Self-recursive, self-learning autonomous software engineering skill with three operating modes:
  Mode 1 Discovery (Safe: inspect, audit, and build an improvement roadmap without modifying app code),
  Mode 2 Evolution (Implementation: implement approved low-risk P0-P3 improvements, run tests, fix
  regressions, update docs), and Mode 3 Continuous Intelligence (Recursive: revisit latest code, learn
  from .agent/ history, prevent duplicate work, and plan the next cycle). Stack-agnostic across any
  language or framework. Trigger when asked to "audit and evolve this codebase", "run discovery mode",
  "continuously improve the repo", "build .agent memory", or "run recursive codebase intelligence".
metadata:
  author: yash
  version: "1.0"
  scope: "codebase-intelligence, autonomous-evolution, architecture-audit, security-audit, persistent-memory, recursive-improvement"
---

# Recursive Codebase Intelligence & Autonomous Evolution

Transform the coding agent from a passive code generator into a disciplined, stack-agnostic autonomous engineering system that understands the codebase, discovers what is missing, learns current best practices, implements safe improvements, validates everything, and preserves institutional memory across iterations.

**Core Principle:** *Understand the codebase. Discover what is missing. Learn how to improve it. Implement intelligently. Validate everything. Remember what was learned. Repeat.*

---

## 1. The Three Operating Modes

Always identify and announce the active mode before taking action. Never cross mode boundaries without authorization.

| Mode | Name | Permitted Actions | Forbidden Actions |
|---|---|---|---|
| **Mode 1** | **Discovery (Safe)** | Inspect codebase, detect stack/architecture/conventions, audit security & tech debt, research official docs, create/update `.agent/` knowledge base & prioritized roadmap. | Modifying application source code, database schemas, or dependencies. |
| **Mode 2** | **Evolution (Implementation)** | Implement approved/low-risk improvements (`P0`–`P3`), add tests, run full validation & fix regressions, update docs & `.agent/` history. | Unapproved breaking changes, destructive commands, production DB/deployments, disabling security/tests. |
| **Mode 3** | **Continuous Intelligence (Recursive)** | Revisit latest codebase including prior changes, review `.agent/IMPLEMENTATION_HISTORY.md`, learn from failures/decisions, prune completed/rejected items, queue next cycle. | Repeating already-completed or rejected recommendations; infinite retry loops. |

---

## 2. Self-Recursive Execution Loop

```mermaid
flowchart TD
    A["1. DISCOVER\n(Initial / Latest Codebase & .agent/ Memory)"] --> B["2. ANALYZE\n(10-Point Audit: Bugs, Security, Perf, Debt)"]
    B --> C["3. RESEARCH\n(Official Docs, Advisories, Modern APIs)"]
    C --> D["4. PRIORITIZE\n(Triage P0 -> P3, Deduplicate via History)"]
    D --> E["5. PLAN\n(Mode 1 Boundary: Roadmap & .agent/ Update)"]
    E --> F{"Mode 2 Authorized?"}
    F -- "No (Mode 1)" --> J["Emit Final Iteration Report"]
    F -- "Yes (Mode 2)" --> G["6. IMPLEMENT\n(Incremental, Convention-Matched, Zero Placeholders)"]
    G --> H["7. TEST & VALIDATE\n(Unit/Integration/Lint/Type/Security/Build)"]
    H -- "Fail" --> G
    H -- "Pass" --> I["8. REVIEW & LEARN\n(Update .agent/LEARNINGS & HISTORY)"]
    I --> K["9. REPEAT (Mode 3)\n(Identify Next Highest-Value Cycle)"]
    K --> J
```

---

## 3. Priority Triage & Autonomous Decision-Making

Assign every discovered issue or feature a unique Task ID (e.g., `RCI-001`) and strict priority tier. Never spend iterations on `P3` cosmetics while `P0`/`P1` engineering issues remain.

- **P0 — Critical:** Active security vulnerabilities, auth/authz bypasses, data loss/corruption risks, or application-breaking bugs.
- **P1 — High:** Broken core functionality, missing validation/error handling, reliability hazards, or failing tests/CI.
- **P2 — Medium:** Significant performance bottlenecks, architectural coupling, missing observability, or high-value product/DX improvements.
- **P3 — Low:** Optional refinements, minor cleanup, and non-urgent enhancements.

---

## 4. Persistent Learning Memory (`.agent/` Knowledge Base)

Maintain a stack-agnostic project memory in `.agent/` so future sessions resume without repeating full discovery. **Never store credentials, API keys, tokens, or sensitive production data in `.agent/`.**

| File | Purpose |
|---|---|
| `.agent/PROJECT_CONTEXT.md` | Detected languages, frameworks, runtime versions, entry points, and tooling. |
| `.agent/ARCHITECTURE.md` | System topology, data flows, DB schemas, auth boundaries, and integrations. |
| `.agent/CODING_STANDARDS.md` | Observed naming conventions, patterns, lint/format rules, and testing idioms. |
| `.agent/IMPROVEMENT_ROADMAP.md` | Active `P0`–`P3` backlog with Task IDs, rationale, and complexity/risk. |
| `.agent/IMPLEMENTATION_HISTORY.md` | Completed and rejected Task IDs (prevents duplicate recommendations). |
| `.agent/KNOWN_ISSUES.md` | Confirmed bugs, tech debt, flaky tests, and dependency advisories. |
| `.agent/LEARNINGS.md` | Verified API behaviors, root causes of past regressions, and architectural lessons. |
| `.agent/NEXT_ITERATIONS.md` | Queued candidates and entry criteria for Mode 3 continuation. |

> **Templates & Anti-Loop Rules:** [`references/persistent-memory-and-loop.md`](references/persistent-memory-and-loop.md)

---

## 5. Safety & Execution Boundaries

- **Git & Workspace Hygiene:** Inspect `git status` before editing; preserve unrelated user changes; prefer small, reviewable, incremental diffs.
- **Hard Prohibitions:**
  - Never delete critical project files or overwrite user data without authorization.
  - Never modify production databases, deploy to production, or expose/rotate production credentials.
  - Never run destructive commands (`rm -rf`, `git reset --hard`, `DROP TABLE`) without explicit approval.
  - Never disable security controls, skip assertions, or add insecure workarounds to make tests pass.
  - Require explicit human approval for high-impact architectural rewrites or breaking API/schema changes.
- **Anti-Loop Guardrail:** Track retry counts per Task ID (max 2 failed implementation attempts before escalating to `.agent/KNOWN_ISSUES.md` and moving on).

---

## 6. Deep-Dive Protocols (`references/`)

- **Mode 1 & Security / Feature Discovery:** [`references/discovery-and-analysis.md`](references/discovery-and-analysis.md)
  *(12-point initial intelligence, 10-point recursive audit, 8-field feature proposals, security inspection)*
- **Mode 2 & Validation / Architecture Evolution:** [`references/evolution-and-validation.md`](references/evolution-and-validation.md)
  *(10 learning sources, implementation engine, stack-aware test/lint/type/build loop, incremental architecture)*
- **Mode 3 & `.agent/` Memory Schemas:** [`references/persistent-memory-and-loop.md`](references/persistent-memory-and-loop.md)
  *(Exact file templates, task ID lifecycle, deduplication, retry limits)*
- **Dedicated High-Depth Feature Mining:** For deep post-goal product/workflow gap analysis and `FEAT-XXX` specs, pair with [`autonomous-feature-discovery`](../autonomous-feature-discovery/SKILL.md).

---

## 7. Mandatory Final Iteration Report

End **every** Mode 1, Mode 2, or Mode 3 iteration with this structured report (only reporting observed file paths, symbols, and actual command/test outputs):

1. **Codebase Status** — Current project health, detected stack, and key architectural findings.
2. **Discoveries** — New bugs, security risks, missing features, weaknesses, and opportunities (with Task IDs & `P0`–`P3`).
3. **Implementations** — Files changed and functionality implemented (or `"None (Mode 1 Discovery)"`).
4. **Validation** — Exact tests, linters, type checks, and builds executed with observed results.
5. **Security** — Newly discovered or resolved security concerns.
6. **Learning** — New architectural, API, or codebase knowledge recorded in `.agent/LEARNINGS.md`.
7. **Remaining Work** — Pending roadmap items and unresolved issues.
8. **Next Iteration** — The next recommended Task ID / Mode and its expected impact.
