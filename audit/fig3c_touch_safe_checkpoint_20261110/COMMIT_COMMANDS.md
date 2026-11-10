# Commit the Fig3c work-in-progress candidate and audit

Run from `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`. The observed branch is `main`,
tracking `origin/main`; origin is `git@github.com:Scrumpis/phytoformer.git`. The staging area was
empty when inspected. These commands do not stage unrelated modified implementation files.

```bash
git add -f --pathspec-from-file=audit/fig3c_touch_safe_checkpoint_20261110/COMMIT_PATHS.txt
git diff --cached --stat
git diff --cached --check
git commit -m "Checkpoint Fig3c lollipop candidate and independent scientific audit"
git push origin HEAD
```

Review the staged summary before committing. The explicit path list contains the sealed figure
package, independent audit, this preservation checkpoint, `docs/FIG3_WORKING_STATE.md` and the
append-only `PUBLICATION_STATUS.md`. The force-add flag includes intentionally ignored figure
exports/audit artifacts by explicit path; it does not force a push or add large raw data/checkpoints.
The source-state patch is included as a record; applying it or staging unrelated source files is
not part of these commands. No commit or push has been executed by the agent.

This commit records a **work-in-progress candidate**, with scientific qualifications and pending
author presentation decisions. It neither promotes the figure nor claims the manuscript is final.
Large scientific inputs remain at paths/hashes recorded in the audit; this is not a full raw-data
archive. If the remote has advanced, a normal push may be rejected; reconcile normally and do not
force-push this checkpoint.
