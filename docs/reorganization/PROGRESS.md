# Reorganization progress and decisions — 2026-10-23 UTC

Starting branch publication-audit-hpc, commit f678cc4c16814d051f9d3cfc4839ee97f09236c1.
Original dirty status is captured before moves. No branch/commit/job actions authorized or taken.

1. Inspected project guidance, status, audit, local paths, manifest, current results, component docs,
   environment/container records and recent Git history.
2. Found current adjacent manuscript; extracted via pdftotext to /tmp. Hash recorded separately.
3. Inventory traverses tracked/untracked/ignored regular files without following symlink directories;
   excludes protected .git/.agents/.aws/.codex internals. Byte hashes calculated before moves.
4. Move plan preserves old paths with relative symlinks for recorded absolute HPC references.
   This deliberately retains root aliases: deleting them would break provenance callers.
5. Shared implementation directories/build contexts stay in place. Former dev code goes to unknown,
   not automatically deprecated. Earlier selected-over artwork is deprecated as presentation only.
6. .agents is explicitly read-only; skills supplied under skills/ with manual discovery guidance.
7. Scientific defects are documented separately; no numerical/scientific algorithm changes authorized
   by this structural cleanup. Path-discovery repairs will be recorded as content exceptions.

Remaining: execute relocations after inventory completes; verify bytes, repair root discovery,
create panel map/skills/checks, run scientific CPU suite and report actual failures/limits.

Completed physical moves, source repairs, six focused tests,196 existing tests, docs/skills and final checks.
Review remaining limitations in docs/PUBLICATION_READINESS.md; no expensive computation or Git mutation.

Final: all106 originally untracked≥10MB artifacts ignored at physical paths;2 tracked canonical
Figure1 source tables retained. New suite6 PASS, existing suite196 PASS, all5 skills valid,14 maintained
document links resolve, git diff --check PASS. Publication/root-alias/skill-install limitations documented.
