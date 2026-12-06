# Mode 2: Continuous Learning, Evolution & Recursive Validation

## 1. Continuous Learning & Adaptation

Ground every technical decision in verified sources rather than stale assumptions:

1. Existing source code and tests in the repo.
2. Project documentation (`README.md`, ADRs, `.agent/LEARNINGS.md`).
3. Framework documentation & bundled repo docs.
4. Official API references.
5. Release notes and changelogs.
6. Security advisories (GHSA, OSV, CVE databases).
7. Modern language/framework idioms.
8. Failing tests and compiler/linter diagnostics.
9. Previous implementation decisions in `.agent/IMPLEMENTATION_HISTORY.md`.
10. Lessons learned from past regressions.

**Rule:** When encountering an unfamiliar API or version jump, verify current official documentation before writing code. Prefer stable, non-deprecated APIs.

---

## 2. Autonomous Implementation Engine

For each approved low-risk task (Mode 2):
1. **Design First:** Confirm affected files, callers, and backward compatibility.
2. **Match Conventions:** Reuse existing helpers, error types, validators, and naming styles; avoid adding new dependencies unless strictly necessary.
3. **Complete Implementations Only:** No `TODO` stubs, mocked-out business logic, or placeholder returns masquerading as production code.
4. **Full Vertical Slice:** Update backend, frontend, schema/migrations, validation, error handling, tests, and API/project docs together as needed.

---

## 3. Recursive Testing & Validation Loop

Run all applicable checks for the detected stack after every implementation:

- Unit, integration, feature, and E2E tests
- Static analysis, type checking (`tsc`, `mypy`, `phpstan`, `cargo check`, `go vet`), linting, formatting
- Production build verification & migration dry-run/validation
- Dependency & security checks

### Failure Recovery Protocol
When any check fails:
1. Read the full failure output and identify the root cause.
2. Determine if the failure was introduced by the latest change or pre-existing.
3. Fix the implementation (never relax assertions or disable security/linters to fake a pass).
4. Re-run the targeted test, then run the broader regression suite.
5. Record the root cause in `.agent/LEARNINGS.md`.

---

## 4. Self-Improving Architecture

Continuously evaluate incremental opportunities for:
- Modularity and separation of concerns
- Shared helper extraction (eliminating duplicated logic)
- Database query/index optimization and caching
- Async processing, queues, and backpressure
- Consistent API contracts, structured error handling, and observability logging
- Clean security boundaries and resource/memory disposal

Prefer small, safe, incremental refactors that preserve existing behavior over risky full rewrites.
