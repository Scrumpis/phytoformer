# Commands and verification boundaries

Repository root: `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`.
Branch/base commit: `main` / `675c7358c9c1d41ecdaff235e699ffb9b1f462e8`.
Prior dirty work was preserved. No job submission, package installation, model execution, new
peak calling, threshold/region optimization, manuscript edit or prior-artifact overwrite occurred.

Fresh image identity:

```
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
```

Actual SHA256: `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.
The image runs these bounded layout/verification calculations; this does not claim complete
runtime release revalidation or retraining/inference reproduction.

Scientific/layout Python commands used the exact prefix:

```
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u
```

Suffixes and redirections:

```
audit/fig3c_annotation_enrichment_layout_20261110/code/build.py > audit/fig3c_annotation_enrichment_layout_20261110/logs/build.log 2>&1
audit/fig3c_annotation_enrichment_layout_20261110/code/build.py > audit/fig3c_annotation_enrichment_layout_20261110/logs/build_final.log 2>&1
audit/fig3c_annotation_enrichment_layout_20261110/code/verify.py > audit/fig3c_annotation_enrichment_layout_20261110/logs/verify.log 2>&1
audit/fig3c_annotation_enrichment_layout_20261110/code/finalize.py > audit/fig3c_annotation_enrichment_layout_20261110/logs/finalize.log 2>&1
audit/fig3c_annotation_enrichment_layout_20261110/code/rebuild_check.py > audit/fig3c_annotation_enrichment_layout_20261110/logs/rebuild_check.log 2>&1
```

All exit0. Before the second build, initial new-only renders/code were preserved under
`attempts/initial_layout/`; only OptionB AP spacing/count-label wording changed. No original
directory was a build target. Approved direct container execution used no native scientific fallback.

The final builder retains byte-identical base-assembly snapshots and supports their use when the
old untracked v26 presentation directory is absent. A final-code check rebuilt in disposable
`/tmp` directories using both routes and confirmed all4SVG byte hashes match the delivered
artwork exactly. These checks generated no new scientific scores or old-directory output.

The existing, explicitly documented secondary native Figure3 librsvg/Cairo export route was used:

```
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_annotation_enrichment_layout_20261110/code/render.py > audit/fig3c_annotation_enrichment_layout_20261110/logs/render_final.log 2>&1
```

The first render used the same command redirected to `logs/render.log`; both exit0. This host
step only exports existing vector SVG content to PDF/PNG; no scientific metric is computed.
The native route and font configuration are the same as source v26, preserving italic rendering.

Native read-only checks included `pdfinfo`, `pdffonts`, `pdfimages -list`, and `pdftotext -layout`
on the new PDF. `pdftoppm -r72 -singlefile -png` generated actual-PDF print-width previews of
each complete candidate. `pdftoppm -r150 -singlefile -png` generated original-v26 and both new
PDF comparison rasters. All outputs are in `verification/`. Visual inspection used these rasters
and original450dpi standalone/full PNGs. Font-name aliases were not treated as proof of Arial:
all embedded glyph contours were compared with the actual source TTFs inside the SIF.

Before building, native structural-only commands required by the reproduction skill passed:
`python -B analysis_records/20261022/verify_record.py` PASS72files;
`python -B tools/validate_repository_structure.py` PASS2,083relocated hashes/958local artifacts
not requested/33regenerable caches excluded. These are not new biological checks.

Final checks:8AP/reference values and34curve vertices per layout; exact173retained a/b subtrees;
zero outside-c changes in450dpi PNG and150dpi PDF; no new text below5pt/collisions/clipping;
all4PDFs embed exact Arial contours; four protected source-package seals pass. Source hashes,
geometry, per-point values and exact results are supplied in source_data/ and verification/.
The new package is sealed with SHA256SUMS after documentation and status logging are complete.

Local progress versioning follows the user's earlier request that the agent handle commits and
the user perform pushes. Only this new candidate package, docs/FIG3_WORKING_STATE.md and the
append-only PUBLICATION_STATUS.md are staged. Staged whitespace/scope checks precede
`git commit -m "Add compact Fig3c AP and stacked enrichment layout candidates"`.
No original figure/manuscript is promoted and no push is run. The commit hash is available in
Git history and the delivery response; historical sealed input manifests are never rewritten.

The first staged whitespace check flagged CSV-writer CRLF endings and empty trailing optional
fields in newly generated TSVs; its output is preserved in attempts/initial_whitespace_check.txt
as losslessly escaped JSON so the original CR/tab bytes remain recoverable without introducing
the same whitespace warnings in the diagnostic record itself.
Only new generated tables were normalized to LF, with the always-populated value column last.
Every named-field string value was verified unchanged. Copied scientific source tables retain
their original bytes. The final builder emits the same formatting, and its8SVG rebuild comparisons
passed again; no figure or scientific value changed during this cleanup.
