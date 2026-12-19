# Conflict Resolution & Custom Fork Preservation

When syncing an upstream repository into a custom fork, conflicts happen because the fork deliberately diverged. Follow these rules so upstream fixes land cleanly **without** erasing fork customizations.

---

## 1. Conflict Triage Matrix

| Situation | Action | Ledger Status |
|---|---|---|
| **Clean 3-way apply** (`git am --3way` succeeds) | Verify tests and move on. | `applied` |
| **Adjacent lines changed in same file** | Combine upstream fix/feature with fork's custom lines manually. | `applied` |
| **Upstream modifies a file the fork intentionally replaced/customized** | Read upstream commit intent (`git show <sha>`), port only the bugfix/logic into the fork's custom implementation. | `adapted` |
| **Upstream modifies a feature the fork intentionally removed** | Run `git am --skip`, document why it was skipped in `.agent/PATCH_LEDGER.md`. | `skipped` |
| **Lockfile / generated bundle conflict** (`package-lock.json`, `go.sum`, `dist/`) | Keep fork's manifest changes, regenerate lockfile cleanly with the repo's package manager (only if dependencies changed). | `adapted` |

---

## 2. Step-by-Step Recovery When `git am --3way` Stops

```bash
# 1. See which patch failed and which files conflicted
git am --show-current-patch=diff
git status

# 2. If conflict markers (<<<<<<< / ======= / >>>>>>>) are present:
#    Inspect both sides, edit carefully to preserve fork customizations, then:
git add <resolved-files>
git am --continue

# 3. If file was renamed/moved in the fork and 3-way failed completely:
#    Apply with --reject to inspect .rej hunks, port manually, remove .rej files:
git apply --reject .patch-queue/batch-01-*/0003-*.patch
# (manually apply changes from *.rej to the fork's target files, then delete *.rej)
git add <ported-files>
git am --skip
git commit -m "chore(sync): port upstream <short-sha> (<subject>)"
```

---

## 3. Rules Against Silent Overwrites

- **Never** run `git checkout --theirs .` globally—it wipes out custom fork code.
- **Never** run `git am --abort` without checking if earlier patches in the batch already committed; use `git log -n 5` to verify branch state.
- If a batch introduces a test failure, **bisect within that batch** (`git bisect` or inspect the 3–5 commits in that batch) before applying the next batch.
