# Deep Mining Lenses (Passes 1–6)

Use these concrete inspection checklists to extract high-signal missing features from any codebase without guessing.

---

## Pass 1: Domain & Data Model Gap Mining
Inspect migrations, schemas (`schema.prisma`, SQL, Eloquent/Django/Go/Rust models), and domain enums:
- [ ] **Unused Columns / Tables:** Columns defined in migrations/models that are never written or displayed in handlers/UI.
- [ ] **Orphaned Enum States:** E.g. `OrderStatus` has `Refunded` or `Paused` or `Archived`, but no route/handler transitions to that state.
- [ ] **Soft Deletes & History:** Tables with `deleted_at` or `archived_at` lacking a "Trash / Restore" endpoint or UI.
- [ ] **Multi-Tenancy / Ownership:** Models with `team_id`, `org_id`, or `workspace_id` lacking team switching, member invites, or role management.
- [ ] **Missing Constraints / Indexes:** Relationships that imply missing features (e.g., `tags` or `attachments` table exists without upload/tagging UI).

---

## Pass 2: User Journey & Lifecycle Completeness
Trace each core entity through its full lifecycle:
- [ ] **CRUD Completeness:** Can users Create, View, Edit, Duplicate, Archive, and Delete? (Especially Edit and Delete/Cancel!).
- [ ] **List Ergonomics:** Do collections with >20 items support Search, Filtering, Sorting, and Pagination/Infinite Scroll?
- [ ] **Data Portability:** Can users Import (CSV/JSON) or Export/Share their data?
- [ ] **Batch / Bulk Actions:** Can users select multiple items for bulk delete, status change, or export?
- [ ] **Feedback & Recovery:** Are there empty states with clear CTAs, loading skeletons, inline validation errors, confirmation dialogs for destructive actions, and Undo where appropriate?
- [ ] **Account & Auth Flows:** Registration, login, logout, password reset/magic link, email verification, profile settings, and session/token revocation.

---

## Pass 3: API, Webhook & UI Parity Audit
Cross-reference backend routes (`routes/`, controllers, OpenAPI) against frontend pages/components/CLI commands:
- [ ] **Orphan Backend Endpoints:** API routes that exist and work, but have no frontend UI, CLI command, or documentation.
- [ ] **Orphan UI / Dead Controls:** Buttons, tabs, menu items, or form fields that have `onClick={() => {}}`, `disabled`, or hardcoded mock data.
- [ ] **Missing Real-Time / Async Feedback:** Long-running operations (exports, imports, AI generation, emails) lacking progress polling, WebSocket/SSE updates, or job status views.
- [ ] **Integration Hooks:** Missing webhooks, API keys/personal access tokens, or OAuth/SSO providers implied by the domain.

---

## Pass 4: Operational, Admin & Observability Gaps
- [ ] **Admin & Moderation:** Does the app have an admin/ops view or CLI commands for inspecting users, failed jobs, or system state?
- [ ] **Health & Readiness:** `/health` / `/up` / `/ready` endpoints checking DB and cache/queue connectivity.
- [ ] **Queue Reliability:** Retry/backoff policies, dead-letter handling, and idempotency keys on payment/webhook/job handlers.
- [ ] **Audit & Activity Logs:** Recording who changed what and when for sensitive actions.
- [ ] **Feature Flags & Config:** Runtime toggles or per-tenant settings currently hardcoded in source files.

---

## Pass 5: Implicit Code Signals
Search the repository (excluding `node_modules/`, `vendor/`, `.venv/`, `.git/`) for:
- [ ] `TODO`, `FIXME`, `XXX`, `HACK`, `NotImplemented`, `panic("unimplemented")`, `todo!()`.
- [ ] Unused environment variables in `.env.example` or `config/` (e.g., `SENTRY_DSN`, `REDIS_URL`, `SLACK_WEBHOOK_URL`, `S3_BUCKET` declared but never wired).
- [ ] Skipped or pending tests (`it.skip`, `@pytest.mark.skip`, `t.Skip`, `#[ignore]`) that reveal unfinished features.

---

## Pass 6: Domain & Ecosystem Parity
Based on the product's actual purpose (e.g., SaaS dashboard, developer CLI, e-commerce, content platform, API service):
- Ask: *"If a real user adopts this today, what is the #1 missing capability that will block their workflow or force them to build a workaround?"*
- Propose only features that directly serve that core workflow.
