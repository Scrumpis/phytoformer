# Touch-safe Figure 3 progress checkpoint

Purpose: retain unambiguous working-state/provenance before the user's recursive SCRATCH `touch`.
Content hashes and semantic roles identify files; no filesystem timestamps are used. A change to
mtime/ctime/atime alone does not change any SHA256 record. This is a provenance checkpoint, not
a copy of all external raw data or a new scientific evaluation.

**Resume from `docs/FIG3_WORKING_STATE.md`.** The new lollipop Fig3c_A is the current publishing
direction but remains work in progress, not a promoted final figure. The independent audit returns
QUALIFIED GO. Existing figures/manuscript, all historical seals and unrelated dirty work remain intact.

Contents:

- `STATE.json`: branch/commit, remote/branch relationship, candidate/audit paths, decision and next action.
- `ARTIFACT_INDEX.tsv`: fresh content identities of every sealed lollipop/audit file and selected prior-version anchors, with roles.
- `EXTERNAL_INPUT_INDEX.tsv`: merged original-input paths/hashes/bytes/roles and originating hash records. These are **recorded verified input identities**, not a fresh rehash of all large external data in this logging pass.
- `SOURCE_STATE.tsv`: tracked-file and selected small source/config/document identities, independent of modification dates. Coverage/exclusions are recorded in `SNAPSHOT_SUMMARY.json`.
- `GIT_STATUS.txt`, `TRACKED_DIFF.patch`, `UNTRACKED_PATHS.txt`: current checkout context. The tracked patch includes unrelated existing work for identification/recovery; those unrelated paths are not included in the proposed staging list.
- `VERIFICATION.json`: fresh checks of both sealed candidate/audit packages and commit-path existence/size. No biological metrics recomputed.
- `COMMIT_PATHS.txt`, `COMMIT_COMMANDS.md`: exact paths and commands to record current figure progress without staging unrelated implementation changes.
- `SHA256SUMS`: content seal for this checkpoint. Excludes itself; does not rely on Git or filesystem timestamps.

Verification after touching, from the repository root:

```bash
(cd audit/fig3c_touch_safe_checkpoint_20261110 && sha256sum -c SHA256SUMS)
(cd audit/fig3c_lollipop_redesign_20261110 && sha256sum -c SHA256SUMS)
(cd audit/fig3c_independent_publication_audit_20261110 && sha256sum -c SHA256SUMS)
```

All three commands check content, so refreshing timestamps alone is harmless. Earlier packages
retain their own seals and the independent audit's seven-package/1,277-file preservation record.
No external-input identity record is presented as a substitute for retaining the input itself.

This checkpoint was written using native standard-library structural/file-identity tools only;
no scientific computation, figure generation, package installation, staging, commit, push, or
recursive touch was performed. Exact progress-commit commands are supplied for the user to run.

Executed: `python -B audit/fig3c_touch_safe_checkpoint_20261110/code/snapshot.py`, PASS74candidate
files and110independent-audit files against their unchanged seals;4,656source/worktree identities,
194recorded input identities,208artifact/anchor identities,202explicit commit paths. No commit path
exceeds100MiB. After appending the publication log, `python -B
audit/fig3c_touch_safe_checkpoint_20261110/code/snapshot.py --refresh-log` refreshes the log/resume
identities and Git context while retaining the completed broad source snapshot. This option is
only for this immediate log append; run the full command for a new future source-state snapshot.
The resulting checkpoint is sealed and verified using `sha256sum -c SHA256SUMS` in this directory.
