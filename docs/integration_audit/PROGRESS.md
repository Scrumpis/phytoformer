# Independent integration audit progress — 2026-10-23 UTC

- Baseline: publication-audit-hpc/f678cc4c16814d051f9d3cfc4839ee97f09236c1, dirty work retained.
- Full independent4693-file SHA256 audit: no missing/unexplained content; original894 tracked blobs
  differ from HEAD only for the6 pre-existing user edits.3074 moves accounted, classifications nonblank.
- Fresh proposed snapshot reproduced all-local-artifact checker failure; fixed portable/full-local modes
  with explicit991-path external/cache policy and fail-closed tests.
- Joined unambiguous invalid string literals in2 noncanonical scripts; originals/hashes retained.
- Initial full worktree tests202 PASS; proposed snapshot206 PASS, but one existing test uses external
  historical BigWigs. Marked hpc; final source-only run is separate.
- Frozen seals exposed13 ignored UUID metadata files; exact ignore exceptions preserve unchanged seals.
- Independently reproduced all352 current global cells,24 enrichment counts,7 local BigWig correlations,
 8 BigWig hashes and24 saved peak-set intersections; current final checkpoint SHA256 matches.
- Historical August31 matrix/retrieval numerically reproduce draft fingerprint, including84× at0.1%;
  current held-out overlap is0. Updated precise proposed discrepancy table; manuscript/results unchanged.
- Eight CLI help and eight safe imports pass;5 skill frontmatters validate;manual skill routing explicit.
- R packages absent; existing SIF cannot run dueFUSE/setuid restrictions. pip check isolated still detects
  TensorBoard/protobuf and conda-verify issues. No installs/shared-environment changes.
- Remaining: final source-only snapshot/frozen checks, status/report results and human integration gates.

Final source-only verified snapshot:205 PASS/1 hpc deselected; all7 final commands exit0, including
three frozen packages and Figure3 artwork.376 proposed Python/133 shell/12 figure R sources parse.
All20 canonical script identities match, final checkpoint hash matches, no tracked baseline destination
is missing from proposed contents. Final human integration/submission/release gates are documented.

Runtime metadata distinguishes inherited and isolated packages: pytest is provided by inherited HPC
path, not installed in clean enformer environment. Added actual pytest/PyYAML test-tool declarations,
without installation or clean-environment certification. Final source code/test identities unchanged.

Final all4693-file pass after changes:4618 identical,10 documented repaired originals,7 backed-up
doc/config changes,58 caches;zero missing/unexplained. Source-render Figure3 build+validator PASS
with existing system Python;SVG/PNG identical,PDF bytes differ but extracted text identical.
All safe verification/repairs complete; remaining review/release/submission gates are in final report.
