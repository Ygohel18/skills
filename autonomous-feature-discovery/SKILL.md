---
name: autonomous-feature-discovery
description: >
  In-depth, high-rigor autonomous product and feature discovery engine that inspects an existing
  codebase end-to-end (schemas, models, routes, UI flows, jobs, configs, TODOs, and `.agent/` history)
  to identify missing features, incomplete user journeys, unwired capabilities, and high-value new
  requirements—especially after a goal completes or when deciding what to build next. Outputs scored
  `FEAT-XXX` proposals, `.agent/FEATURE_BACKLOG.md`, and implementation-ready feature specs without
  modifying application code. Trigger when asked "what feature is missing?", "what should we build next?",
  "suggest new features from this codebase", "run deep feature discovery", or "find missing requirements".
metadata:
  author: yash
  version: "1.0"
  scope: "feature-discovery, product-requirements, gap-analysis, roadmap, codebase-mining, prd"
---

# Autonomous Feature Discovery Engine (High-Depth Mode)

A dedicated, read-only **product & capability mining protocol** that deeply inspects an existing codebase to autonomously uncover missing features, half-built workflows, and high-leverage new requirements.

> **Relationship to `recursive-codebase-intelligence`:**
> - [`recursive-codebase-intelligence`](../recursive-codebase-intelligence/SKILL.md) manages the overall engineering audit, bug/security/perf fixes, and Mode 1/2/3 execution loop.
> - **`autonomous-feature-discovery`** goes much deeper on **product and functional completeness**—mining the domain model, user journeys, API/UI surface, and operational gaps to generate concrete `FEAT-XXX` requirement specs ready for `/plan` or Mode 2 implementation.

---

## 1. Operating Rules (High-Depth Read-Only Mode)

1. **Zero Application Code Edits:** Never modify source code, migrations, or dependencies during discovery. Only create/update `.agent/FEATURE_BACKLOG.md` (and `.agent/IMPROVEMENT_ROADMAP.md` if present).
2. **Evidence-Grounded Proposals Only:** Every suggested feature **must** cite concrete codebase evidence (exact file paths, models, routes, UI components, or missing counterparts). Never invent generic SaaS bloat unrelated to the product's actual domain.
3. **Deduplicate Against History:** Before proposing anything, read `.agent/IMPLEMENTATION_HISTORY.md`, `.agent/FEATURE_BACKLOG.md`, and `git log -n 15 --oneline` so completed or rejected ideas are never repeated.
4. **Full-Depth Coverage:** Run all **7 Mining Passes** below before ranking and writing specs.

---

## 2. The 7-Pass Deep Mining Pipeline

```mermaid
flowchart TD
    A["Pass 1: Domain & Schema Mining\n(Unused columns, enums, orphan relations)"] --> B["Pass 2: User Journey Completeness\n(Dead ends, missing CRUD/Search/Export/Undo)"]
    B --> C["Pass 3: API, Webhook & UI Parity\n(Unwired endpoints, UI stubs, missing states)"]
    C --> D["Pass 4: Ops, Admin & Observability\n(Health, DLQ/retries, audit logs, flags)"]
    D --> E["Pass 5: Implicit Code Signals\n(TODO/FIXME, unused .env keys, skipped tests)"]
    E --> F["Pass 6: Domain & Ecosystem Parity\n(Expected capabilities for this product class)"]
    F --> G["Pass 7: Score, Deduplicate & Spec\n(Value x Readiness -> FEAT-XXX Specs)"]
```

| Pass | What to Inspect | Typical Missing Features Uncovered |
|---|---|---|
| **1. Domain & Data Model** | Migrations, ORM models, enums, foreign keys, `deleted_at`, `status` fields | Soft-delete restore UI, enum state transitions with no endpoints, unexposed columns/tags |
| **2. User Journeys** | Entry points -> primary flows -> edge/exit flows | Create without Edit/Archive, List without Search/Filter/Sort/Pagination/Export, missing onboarding/empty states |
| **3. API & UI Parity** | Backend routes/controllers vs frontend pages/actions/hooks | Backend endpoints with no UI, disabled/stubbed UI buttons, missing webhooks, bulk actions, API keys |
| **4. Ops & Admin** | Jobs/queues, auth/RBAC, logging, health probes, admin routes | Failed-job retry UI, role/permission management, audit trail, rate limiting, health/readiness endpoints |
| **5. Implicit Signals** | `TODO`, `FIXME`, `NotImplemented`, `.env.example`, feature flags | Half-wired integrations (e.g., `STRIPE_*` or `RESEND_*` in `.env.example` with no handler), commented routes |
| **6. Product Parity** | Product category + target users inferred from `README.md` & UI | Standard domain expectations (e.g., keyboard shortcuts, CSV/JSON export, notifications, saved views) |
| **7. Synthesis & Spec** | `.agent/FEATURE_BACKLOG.md` & `.agent/IMPLEMENTATION_HISTORY.md` | Deduplicated, scored `FEAT-XXX` specs ready for immediate implementation |

> **Detailed Inspection Checklists:** [`references/deep-mining-lenses.md`](references/deep-mining-lenses.md)

---

## 3. Value × Architectural Readiness Scoring

Score every discovered candidate on **1–5** scales and classify into one of four buckets:

$$\text{Priority Score} = \frac{\text{User Impact (1–5)} \times \text{Architectural Readiness (1–5)}}{\text{Effort (1–5)}}$$

- **Quick Wins (High Impact, High Readiness, Low Effort):** Schema/API already partially exists; needs wiring or UI/validation. *Recommend first.*
- **Core Missing Pillars (High Impact, Medium/High Effort):** Essential user workflow gaps (e.g., search, auth recovery, permissions, exports).
- **Strategic Bets (High Impact, New Infrastructure):** Valuable integrations or automation requiring new services/migrations.
- **Reject / Do Not Propose:** Generic features with no grounding in the project's domain or user base.

---

## 4. Mandatory Discovery Output

Always deliver:
1. **Product & Domain Snapshot** (2–4 sentences summarizing what the app currently does and who it serves, based on inspected files).
2. **Ranked Missing Features Table** (`FEAT-XXX`, Title, Discovery Pass, Score, Effort, Evidence).
3. **Top 3–5 Implementation-Ready Feature Specs** using the exact template in [`references/feature-spec-template.md`](references/feature-spec-template.md) (Problem, User Story, Acceptance Criteria, Architecture Fit, Affected Files, Edge Cases, Verification Plan).
4. **Updated `.agent/FEATURE_BACKLOG.md`** persisting all discovered `FEAT-XXX` items for future `/plan` or `recursive-codebase-intelligence` Mode 2 runs.
