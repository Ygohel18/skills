# Batch Sizing & `.agent/PATCH_LEDGER.md` Schema

## 1. Batch Sizing Heuristics

Group exported `.patch` files into small, independently verifiable batches before applying:
1. **Group by Subsystem / Top-Level Directory:** Keep `api/`, `auth/`, `ui/`, `db/`, `docs/` changes in separate batches so failures are isolated to one domain.
2. **Cap Batch Size:** Aim for **5–10 commits** or **<= 400 changed lines** per batch. Split larger date ranges chronologically (e.g., Week 1, Week 2).
3. **Apply Infrastructure & Migrations First:** Config, schema/migration, and shared utility patches go before feature/UI patches that depend on them.

---

## 2. `.agent/PATCH_LEDGER.md` Template

Track every sync run in `.agent/PATCH_LEDGER.md` (never store tokens or credentials):

```markdown
# Upstream Patch Ledger

- **Upstream Remote:** `https://github.com/org/upstream-repo.git` (`upstream/main`)
- **Last Synced Date:** `2026-12-19`
- **Last Patched Upstream SHA:** `a1b2c3d4e5f6`

## Sync History

| Upstream SHA | Commit Date | Subject | Batch | Status | Fork Notes |
|---|---|---|---|---|---|
| `9f8e7d6c` | 2026-12-02 | fix: handle null token in auth middleware | batch-01-auth | `applied` | Clean 3-way apply |
| `5a4b3c2d` | 2026-12-05 | feat: add rate limit header | batch-01-auth | `adapted` | Kept fork's custom Redis store |
| `11223344` | 2026-12-08 | chore: update telemetry banner | batch-02-ui | `skipped` | Fork intentionally removed telemetry |
```

## 3. Resuming Future Syncs

On the next sync run:
1. Read `Last Patched Upstream SHA` (or `Last Synced Date`) from `.agent/PATCH_LEDGER.md`.
2. Run `extract_patch_batches.py --from-sha <LAST_SHA>` (or `--since <LAST_DATE>`).
3. Filter out any SHAs already marked `applied`, `adapted`, or `skipped` in the ledger.
