# Legacy paths and HPC migration

The default checkout no longer exposes historical figure packages, launchers or scientific/journal records at root paths.
Owned targets, scientific JSON and frozen source bytes remain unchanged. Human-facing analysis
links/framing were updated separately; historical scientific explanations retain their dated bytes. The exact old-name→target map is
[retired_root_aliases.json](reorganization/retired_root_aliases.json); the earlier
[moves.json](reorganization/moves.json) is preserved as generation-time evidence.

## Maintained code and new jobs

Use `research/experiments/`, `manuscript/publication_controls/`,
`manuscript/publication_tables_20260910/`, and the owned paths listed in the map.
The four former root launcher names resolve to `triage/unknown/launchers/`; their removal does
not promote those historical jobs to supported workflows. New fitting should follow
[finetune](../finetune/README.md). No active software stage depends on root figure aliases.

For a recorded relative path, resolve the current physical location without creating anything:

```bash
python -B tools/legacy_paths.py --resolve publication_figures_20261005_fig3a_finishing_v15/rows.tsv
```

Python maintenance tools can use `tools.legacy_paths.canonical_path(repo, recorded_path)`.
The scientific JSON files now live in `reproducibility/manifests/`, the additional-analysis index
in `analysis_records/20261022/`, and earlier Markdown/journal records in
`docs/reorganization/historical_root/`. Scientific JSON paths remain repository-root-relative.
Frozen manifests retain old spellings and hashes; the crosswalk changes locations, not scientific
identities. Ordinary structure checks still require every distributed source/result target and hash.
An optional restored link must point to the declared target; drift/collisions fail explicitly.

## Frozen scripts and exact historical reproduction

Frozen Figure1/Figure3/Extended Data verifiers and some scientific audit tools read root manifest names directly. Some frozen builders concatenate root-level legacy names, and some historical Slurm scripts contain
site paths. Their original source is intentionally unchanged. Before using those scripts, make a
**separate disposable clone/source copy**, then restore compatibility aliases there:

```bash
# In a fresh copy of the reviewed post-migration source:
python -B tools/legacy_paths.py            # read-only preflight and complete map
python -B tools/legacy_paths.py --restore  # explicit opt-in; links only
```

Restoration refuses tracked legacy names and all conflicting files/links, preflights every target,
and never replaces existing data. Thus it intentionally refuses the current uncommitted review
worktree until the retirement is committed; use a standalone reviewed source copy for testing.
Restored names are ignored locally, not shipped in the public tree. Repeated restoration is safe.
All targets must be available, but this does not supply missing external data, licensed fonts or SIFs.

Frozen renderers can write beside their inputs even when given output arguments. Use the disposable
copy with original data mounted read-only and a new output location; never regenerate into the
canonical manuscript package. Follow [figure reproduction](MANUSCRIPT_REPRODUCTION.md), including
licensed historical font requirements. Restoring paths is not authorization to launch a Slurm job.

Deliberate compatibility break: direct calls such as `./run_subset_grid_lr1e-4_final.sh` or
`experiments/h2az_only/...` no longer exist in the default root. Migrate saved HPC job commands to
their canonical paths, or opt into aliases in the disposable reproduction copy. Unknown external
callers cannot be certified as migrated; no jobs or external workspaces were changed here.

The archived publication journal is read-only historical context, not a new task log. Restoring its
old name exposes only its previously committed bytes. Private local journal additions were preserved
separately and are never supplied by this compatibility mechanism. New tasks follow AGENTS.md and
the maintained task guide instead of appending to historical records.
