# Mode 1: Discovery, Recursive Analysis & Security Intelligence

## 1. Initial Codebase Intelligence (Stack-Agnostic)

Before proposing or making any change, inspect the repository systematically (in parallel batches, ignoring `node_modules/`, `vendor/`, `.venv/`, `.git/`):

- [ ] **Languages & Frameworks:** Detect primary languages, runtime versions, and frameworks from manifests (`package.json`, `go.mod`, `Cargo.toml`, `composer.json`, `pyproject.toml`, `Gemfile`, `pom.xml`).
- [ ] **Architecture & Patterns:** Map entry points, layering (routes, controllers/handlers, services, repositories, domain models), and module boundaries.
- [ ] **Dependencies & Tooling:** Inspect package managers, lockfiles, build tools, and scripts.
- [ ] **Docs & Config:** Read `README.md`, `AGENTS.md`/`CLAUDE.md`, `.env.example`, and config directories.
- [ ] **Data Layer:** Inspect database schemas, migrations, ORM models, indexes, and seeders.
- [ ] **APIs & Integrations:** Map REST/GraphQL/RPC endpoints, webhooks, third-party SDKs, and queues.
- [ ] **Auth & Authz:** Identify authentication flows, session/JWT handling, middleware, and policy/RBAC guards.
- [ ] **Frontend <-> Backend:** Trace data contracts, Inertia/SSR/API clients, state management, and form validation.
- [ ] **Tests & CI/CD:** Inspect test suites, coverage configs, `.github/workflows/`, and Dockerfiles.
- [ ] **Conventions & Debt:** Note naming/formatting idioms and locate `TODO`, `FIXME`, `HACK`, and stubbed code.

---

## 2. Recursive Codebase Analysis (10-Point Cycle)

On every Mode 1 or Mode 3 pass, evaluate the **latest** state of the code (including prior Mode 2 edits):

1. Current project health and runtime/build status.
2. Missing features and incomplete flows.
3. Bugs, race conditions, and edge-case failures.
4. Performance bottlenecks (N+1 queries, blocking I/O, missing caching/indexes, bundle bloat).
5. Outdated dependencies and deprecated APIs.
6. Duplicated logic and over-engineered abstractions.
7. Architectural coupling and unclear module boundaries.
8. Missing automation (CI checks, scripts, codegen, migrations).
9. Developer experience (DX) gaps (missing README steps, `.env.example`, local dev scripts).
10. Prioritized `P0`–`P3` roadmap deduplicated against `.agent/IMPLEMENTATION_HISTORY.md`.

---

## 3. Autonomous Feature Discovery

Look beyond bug-fixing to propose **product-relevant** improvements (never bloat):
- Missing core functionality, workflow automation, API ergonomics, admin/ops tooling.
- Integrations, advanced configuration, UX & accessibility (WCAG), observability/metrics/structured logging, caching/scalability, and modern framework features.

Every proposed feature in `.agent/IMPROVEMENT_ROADMAP.md` must document:
1. **What it does**
2. **Why it is needed**
3. **How it fits the existing architecture**
4. **Affected files and components**
5. **Dependencies & compatibility requirements**
6. **Implementation complexity** (Low / Medium / High)
7. **Potential risks**
8. **Testing requirements**

---

## 4. Autonomous Security Intelligence

Continuously audit these boundaries (never introduce insecure workarounds to pass tests):

- Authentication, session/token lifecycle, and authorization/IDOR checks on every endpoint/action.
- Input validation, mass assignment, SQL/NoSQL/command/template injection.
- XSS, CSRF, SSRF, open redirects, and unsafe file upload/path traversal handling.
- Secrets/credentials in repo/config/client bundles, insecure defaults (`DEBUG=true`, permissive CORS), missing rate limits, and dependency CVEs (`npm audit`, `composer audit`, `pip-audit`, `govulncheck`, `cargo audit`).
