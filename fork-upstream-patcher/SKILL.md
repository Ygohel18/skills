---
name: fork-upstream-patcher
description: >
  Safely sync and patch custom code forks from an upstream or origin Git repository by fetching
  unpatched diffs since any date (`--since`) or commit SHA, exporting all diffs locally into an
  ordered patch queue, and applying them in logical batches with 3-way conflict resolution that
  preserves custom fork behavior. Trigger whenever asked to "patch from upstream diff",
  "sync custom fork since date", "pull diffs locally and patch in batches", "port upstream
  commits to fork", or "apply git patches in batches".
metadata:
  author: yash
  version: "1.0"
  scope: "git-patching, fork-maintenance, upstream-sync, batch-patching, diff-management, conflict-resolution"
allowed-tools: Bash(git:*) Bash(python3:*) Read Write
---

# Fork Upstream Diff & Batch Patcher

An operational protocol for maintaining **custom forks** when syncing accumulated changes from an external upstream/origin Git repository—without blind `git pull` / `git merge` overwrites.

---

## 1. The 5-Phase Batch Patching Pipeline

```mermaid
flowchart TD
    A["Phase 1: Pre-Flight & Fetch\n(Clean tree, backup branch, git fetch upstream)"] --> B["Phase 2: Range Discovery\n(--since YYYY-MM-DD or last-patched SHA, exclude cherry-picked)"]
    B --> C["Phase 3: Local Diff Export\n(Export .patch files locally grouped by module/batch)"]
    C --> D["Phase 4: Batch Application\n(git am --3way / semantic port, preserve fork customizations)"]
    D --> E["Phase 5: Verify & Ledger\n(Run tests/build per batch, update .agent/PATCH_LEDGER.md)"]
    E -- "Next Batch" --> D
    E -- "All Batches Done" --> F["Clean Up Temp Queue & Report"]
```

---

## 2. Phase-by-Phase Protocol

### Phase 1: Pre-Flight & Clean Remote Fetch
1. **Verify Clean Working Tree:** Never patch onto dirty uncommitted work. Run `git status --short` and commit or stash pending work first.
2. **Create a Safety Branch:**
   ```bash
   git checkout -b sync/upstream-$(date +%Y%m%d)
   ```
3. **Configure & Fetch Upstream (Read-Only):**
   ```bash
   # If upstream remote is not yet configured:
   git remote add upstream <UPSTREAM_GIT_URL>
   git fetch upstream --tags --prune
   ```
   🚫 **Never** run `git pull upstream main` directly into your working branch.

### Phase 2: Discover Unpatched Commits Since Date or SHA
Find commits on `upstream/<branch>` that are not yet in `HEAD` (accounting for both merge history and already-cherry-picked patch IDs via `git cherry`):
```bash
# By cutoff date (first sync or unpatched window):
git log --reverse --no-merges --since="2026-10-01" --cherry-pick --right-only HEAD...upstream/main --oneline

# Or from a recorded last-patched commit SHA:
git log --reverse --no-merges <LAST_PATCHED_SHA>..upstream/main --oneline
```
Cross-check against `.agent/PATCH_LEDGER.md` (if present) so intentionally skipped commits are excluded.

### Phase 3: Pull All Diffs Locally & Group Into Batches
Export all unpatched commits as local `.patch` files organized into small, logical batches (grouped by top-level directory/module or max 5–10 commits per batch):
```bash
python3 fork-upstream-patcher/scripts/extract_patch_batches.py \
  --upstream upstream/main \
  --since 2026-10-01 \
  --out .patch-queue
```
Inspect `.patch-queue/manifest.json` before applying anything.

### Phase 4: Apply Batches & Preserve Fork Customizations
Process **one batch at a time** (never dump 50+ patches in one blind step):
1. Apply chronologically with 3-way merge context:
   ```bash
   git am --3way .patch-queue/batch-01-*/*.patch
   ```
2. **When a Conflict Occurs:**
   - Inspect both sides (`git diff`, `git show <upstream-sha>`).
   - **Preserve Fork Behavior:** Keep custom fork logic, branding, config, or extensions intact while integrating the upstream fix/feature.
   - If `git am --3way` cannot locate a moved/renamed file, abort that single patch (`git am --skip` or `git apply --reject`) and **semantically port** the diff onto the fork's current file structure, recording it as `adapted` in the ledger.
   - After resolving conflicts: `git add <files> && git am --continue`.
   > **Deep Dive:** [`references/conflict-and-fork-preservation.md`](references/conflict-and-fork-preservation.md)

### Phase 5: Per-Batch Verification & Ledger Tracking
After **every** batch:
1. Run the project's relevant build, type-check, and test suite (`npm test`, `go test ./...`, `pytest`, `php artisan test`, etc.).
2. Fix any regression introduced by the batch before moving to the next batch.
3. Record every upstream commit SHA (`applied`, `adapted`, or `skipped` with reason) in `.agent/PATCH_LEDGER.md`.
   > **Ledger & Batching Guide:** [`references/patch-ledger-and-batching.md`](references/patch-ledger-and-batching.md)

---

## 3. Mandatory Safety Guardrails

- 🚫 Never run `git reset --hard`, `git push --force`, or `git checkout -- .` to discard fork changes during conflict resolution.
- 🚫 Never blindly accept `theirs` (`-X theirs`) across an entire batch—that silently deletes custom fork features.
- ✅ Always keep `.patch-queue/` ignored or deleted before final commit so temporary `.patch` files are not committed to the repo.

---

## 4. Pre-Delivery Checklist

- [ ] Working tree was clean and a `sync/upstream-*` branch was created before patching.
- [ ] Upstream diffs were fetched and exported locally into `.patch-queue/` before application.
- [ ] Patches were applied in logical batches (not one giant merge).
- [ ] All conflicts were resolved while preserving custom fork behavior.
- [ ] Tests/builds passed after the final batch.
- [ ] `.agent/PATCH_LEDGER.md` is updated with the new `last_patched_date` / `last_patched_sha` and commit statuses.
