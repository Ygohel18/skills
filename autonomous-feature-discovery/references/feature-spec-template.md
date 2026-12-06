# Feature Backlog Schema & Requirement Spec Template

## 1. `.agent/FEATURE_BACKLOG.md` Schema

Maintain a persistent, deduplicated backlog in `.agent/FEATURE_BACKLOG.md` (never store secrets or PII):

```markdown
# Autonomous Feature Backlog

Last Discovery Run: YYYY-MM-DD | Branch/Commit: <hash>

| ID | Title | Pass | Impact | Readiness | Effort | Score | Status | Evidence |
|---|---|---|---|---|---|---|---|---|
| FEAT-001 | Export filtered orders to CSV | Pass 2 | 5 | 5 | 2 | 12.5 | proposed | `handlers/orders.go`, `models/order.go` |
| FEAT-002 | Admin failed-job retry UI | Pass 4 | 4 | 4 | 2 | 8.0 | proposed | `jobs/`, `database/migrations/*_jobs` |
```

**Deduplication Rule:** Before assigning a new `FEAT-XXX` ID, check `.agent/FEATURE_BACKLOG.md` and `.agent/IMPLEMENTATION_HISTORY.md`. Never re-propose `completed`, `in_progress`, or `rejected` items unless the codebase has materially changed.

---

## 2. Implementation-Ready Feature Spec Template

Emit this full specification for each of the **Top 3–5** discovered features so the user (or `recursive-codebase-intelligence` Mode 2) can execute immediately:

```markdown
### [FEAT-XXX] <Feature Title>
- **Discovery Pass:** Pass <1–6> | **Priority Score:** <score> (`Impact: X/5`, `Readiness: Y/5`, `Effort: Z/5`)
- **Codebase Evidence:** `<exact file paths, models, routes, or TODOs observed>`

#### Problem Statement
<What is currently missing or broken in the user/operator workflow, and why it matters.>

#### User Story
As a `<role/persona>`, I want to `<capability>`, so that `<measurable outcome>`.

#### Acceptance Criteria
- [ ] <Concrete, testable behavior 1>
- [ ] <Concrete, testable behavior 2>
- [ ] <Error/permission/validation behavior>

#### Architecture Fit & Affected Components
- **Backend / API:** <routes, handlers, services, validation rules>
- **Data / Schema:** <migrations, indexes, or "None — uses existing schema">
- **Frontend / UI / CLI:** <pages, components, commands, empty/loading/error states>
- **Dependencies:** <"None — uses existing stack" or exact package needed>

#### Edge Cases & Risks
- <Concurrency, authorization/IDOR, large dataset pagination, or backward-compatibility risk>

#### Verification Plan
- **Automated Tests:** <exact unit/feature/E2E test cases to add>
- **Manual Check:** <quick end-to-end verification flow>
```
