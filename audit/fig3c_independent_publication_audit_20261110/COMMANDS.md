# Executed commands and outcomes

Working directory `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch `main`; HEAD `e702a2d6116b4c99da7ce6fb64e47a86949a9752`. The worktree already contained unrelated modifications; none was reset, stashed, committed or promoted.

All scientific calls used this exact prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Direct SIF execution was approved through the tool's standard sandbox escalation path. There was no automatic approval rejection and no host-Python scientific fallback. Each following line gives the suffix and redirection; paths are repository-relative.

```
audit/fig3c_independent_publication_audit_20261110/code/reconstruct.py > audit/fig3c_independent_publication_audit_20261110/logs/reconstruct.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/check_fixtures.py > audit/fig3c_independent_publication_audit_20261110/logs/fixtures.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/check_interval_thresholds.py > audit/fig3c_independent_publication_audit_20261110/logs/interval_thresholds.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/summarize.py > audit/fig3c_independent_publication_audit_20261110/logs/summarize_final.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/provenance.py > audit/fig3c_independent_publication_audit_20261110/logs/provenance_final.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/check_all_donor_channels.py > audit/fig3c_independent_publication_audit_20261110/logs/all_donor_channels.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/check_serialized_source.py > audit/fig3c_independent_publication_audit_20261110/logs/serialized_source_final.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/recipient_metadata.py > audit/fig3c_independent_publication_audit_20261110/logs/recipient_metadata.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/diagnostics.py > audit/fig3c_independent_publication_audit_20261110/logs/diagnostics.log 2>&1
audit/fig3c_independent_publication_audit_20261110/code/final_checks.py > audit/fig3c_independent_publication_audit_20261110/logs/final_checks.log 2>&1
```

Final outcomes: reconstructed51native BWs/4replicate peak files and all primary units; deterministic fixtures PASS; corrected interval order-statistic checks PASS294channel/threshold comparisons; summary PASS294AP comparisons/21figure+legend checks; provenance PASS62historical input hashes/49merge hashes/111source component joins/5BAM dictionaries; serialized-source PASS565records; recipient metadata PASS5distinct library/BioSample records in1study; diagnostics PASS12actual-vector geometries/coverage/control mechanisms. Final checks/seals are recorded in verification/FINAL_CHECK.json and final_checks.log.

`reconstruct.py` was executed once. Its initial non-5% threshold interpolation was subsequently fixed; `check_interval_thresholds.py` independently reread BWs/rebuilt cores and replaced only the new audit's interval reconstruction before successful comparison. `summarize.py` was rerun after that correction and after adding full combined tables/base-pair/scaffold summaries; only audit-local outputs were updated. Earlier failed summarize output/log and initial code are preserved in `attempts/initial_threshold_interpolation/`. Provenance and source-record initial failures and their fixes are documented in README.md and retained attempts logs. Successful outputs are identified by the final logs above, not by the presence of earlier files.

Native read-only/structural commands included `rg`/`sed`/`cat` to inspect source code/reports, `git status --short`, `git branch --show-current`, `git rev-parse HEAD`, `sha256sum` to identify the SIF and original sources, and the following original-artwork inspections:

```
pdfinfo audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.pdf > audit/fig3c_independent_publication_audit_20261110/verification/pdfinfo.txt
pdffonts audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.pdf > audit/fig3c_independent_publication_audit_20261110/verification/pdffonts.txt
pdfimages -list audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.pdf > audit/fig3c_independent_publication_audit_20261110/verification/pdfimages.txt
pdftotext -layout audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.pdf audit/fig3c_independent_publication_audit_20261110/verification/Fig3c_A_pdf_text.txt
pdftoppm -scale-to-x 519 -scale-to-y -1 -singlefile -png audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.pdf audit/fig3c_independent_publication_audit_20261110/verification/Fig3c_A_print
```

PDF dimensions183×132mm, embedded Arial regular/bold, no raster images/Type3 fonts. The actual PDF print-width raster and original PNG were visually inspected using view_image; the actual SVG XML was parsed against independent values. No artwork regeneration occurred.

Primary-source web checks used GEO SuperSeriesGSE54728, the Willing2015 primary-publication page/search record, PlantGARDEN's paired-reference listing, Karollus2023, Lin2026 and the Murphy/Koo2026 author-hosted benchmark. Individual GEO pages and some DOI/Nature redirects failed to fetch; no claim depends on pretending those full pages were read. Exact accessible URLs and citation scope are in PROVENANCE.md and MANUSCRIPT_TEXT.md. No large downloads occurred.

No GPU computation, Slurm submission, inference, training, read mapping, MACS peak calling, new threshold/region selection, fitted baseline, package installation or figure/manuscript modification was performed. The all-six-fraction check verifies existing definitions; it does not nominate a new operating point.

Completion checks also ran native `python -B tools/validate_repository_structure.py` (the expressly documented structural-only route), with output in `logs/repository_structure.log`, and `git diff --check -- PUBLICATION_STATUS.md`. No scientific host-Python computation occurred. The former checks repository source/artifact structure, not biological validity; the latter checks whitespace in the append-only status entry. The new package is sealed with a relative-path SHA256SUMS inventory and checked using `sha256sum -c SHA256SUMS` from its directory; neither alters previous seals.

Actual completion outcomes: repository structure PASS2,083relocated file hashes (958local artifacts not requested,33regenerable caches excluded); status whitespace check exit0. Protected package checks PASS7packages/1,277files. All294reciprocal50 rows and raw cutoff/selected-bin/tie-count rows passed the final comparison, in addition to the primary any-overlap/AP checks. Final metadata/provenance joins include all176training heads/409donor libraries and all5recipient library records. No inferential tests were run.
