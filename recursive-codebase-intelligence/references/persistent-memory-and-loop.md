# Mode 3: Persistent `.agent/` Memory & Anti-Loop Protocols

## 1. `.agent/` Directory Templates

Create `.agent/` during Mode 1 Discovery and keep it updated across Mode 2 and Mode 3 iterations. **Never store secrets, `.env` values, tokens, or PII in `.agent/`.**

### `.agent/IMPROVEMENT_ROADMAP.md`
```markdown
# Improvement Roadmap

| ID | Priority | Title | Mode | Complexity | Status | Notes |
|---|---|---|---|---|---|---|
| RCI-001 | P0 | Fix missing auth check on /api/admin | Mode 2 | Low | pending | Affects routes/api + tests |
| RCI-002 | P2 | Add DB index on orders(user_id, created_at) | Mode 2 | Low | pending | Migration + query bench |
```

### `.agent/IMPLEMENTATION_HISTORY.md`
```markdown
# Implementation History

| ID | Date | Outcome | Summary | Files Changed | Validation |
|---|---|---|---|---|---|
| RCI-001 | 2026-12-06 | completed | Added auth middleware + feature test | routes/api.ts, tests/admin.test.ts | `npm test` (14/14 passed) |
| RCI-000 | 2026-12-05 | rejected | Rewrite ORM layer | — | Too risky; out of scope |
```

### `.agent/LEARNINGS.md`
```markdown
# Project Learnings

- **[2026-12-06]**: Test suite requires `DATABASE_URL` pointing to local Postgres; `npm test` spins up isolated test schemas automatically.
```

### `.agent/NEXT_ITERATIONS.md`
```markdown
# Next Iterations Queue

1. **Next Target:** `RCI-002` (P2) — Add composite index on `orders`.
2. **Entry Criteria:** `RCI-001` tests passing and working tree clean.
3. **Mode:** Mode 2 (Evolution).
```

---

## 2. Mode 3 Continuous Intelligence Cycle & Anti-Loop Guardrails

When entering **Mode 3 (Continuous Intelligence)**:
1. **Re-index Reality:** Check `git log -n 10 --stat` and `git status` to see everything that changed since the last `.agent/` update.
2. **Deduplicate:** Cross-check candidate findings against `.agent/IMPLEMENTATION_HISTORY.md`. Never re-propose `completed` or `rejected` Task IDs unless underlying requirements changed.
3. **Enforce Retry Limits:** Track `attempts` in `.agent/KNOWN_ISSUES.md`. If a task fails validation twice (`attempts >= 2`), mark it `blocked`, document the blocker, and advance to the next highest-value task.
4. **Prevent Cosmetic Churn:** Stop or switch back to Mode 1 if no `P0`–`P2` engineering improvements remain, rather than inventing busywork.
