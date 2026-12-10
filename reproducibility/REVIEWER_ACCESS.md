# Controlled reviewer access and manuscript corrections

For the December 9 public-access verification and remaining v0.2.0 release steps, use the
[release checklist](../docs/RELEASE_CHECKLIST.md). The November observations below are historical.

For the v0.2.0 deposit filenames and current access instructions, use the
[installation guide](../docs/INSTALLATION.md#arabidopsis-model-and-dataset).
The public checkpoint is `athaliana_176.pth`; historical/internal checkpoint names below remain
execution provenance. Dated access observations below do not establish current public availability.

Prepared 2026-11-17 from scientific source `0112087`, following the completed
[publication assessment](PUBLICATION_READINESS.md). No scientific implementation, checkpoint,
accepted figure, original reference result or manuscript was changed. This is the bounded reviewer
handoff, not a new publication audit. Actual forward inference now passes on CPU.

## Manuscript corrections for author application

The author-identified current upload, `phytoformer_manuscript_V1.docx`, has SHA-256
`fd3b25c4c59df5cb16e6ae0a16d07a904ee2fc3da82dbd073f6af80a89032f69`.
The identically named older Word file in the submission-ready directory has SHA-256
`9abca9989df3076e9d688cd80af644a580e4ea6c2bd68bf6802eda4716cf1c3a`.
The current upload adds the approved Fig. 3c AP values to the abstract and updates author details and
wording; its nine embedded media files match the earlier submission version. Author identification
and content comparison, not filename/mtime alone, establish the current working version. The older
archive manuscript is historical. Both V1 files remain untouched; no version was silently promoted.

Paragraph numbers below are **one-based document.xml w:p order, including empty/table paragraphs**,
not Word page numbers. Both inspected V1 files have the same relevant 103/125/126 paragraph locations.
Use the section and exact phrase to find them if subsequent edits change numbering.

| Location | Current text / issue | Exact minimal correction or disposition |
|---|---|---|
| Methods, track-count/subset paragraph 103, beginning “To assess the effect of training track count” | “s.e.m. is their sample standard deviation divided by 3” | Replace only **“divided by 3” → “divided by √3”**. Preserve the rest of the sentence, which already says this reflects subset selection, not biological uncertainty. Do not replace the unrelated CAGE `n=3`. |
| Figure 2 legend paragraph 52, panel b | Three subset selections, mean median r, error bars s.e.m. | Consistent with the actual calculations; no numerical or legend edit required solely for the formula correction. |
| Data/code accessibility paragraph 125 | GitHub `v0.1.0` and DockerHub preprocessing/metadata `v0.1.0`, model `v0.2.0` described as available | The project repository is private; those release tags and immutable image correspondence are not verified. Use the current-stage source language below or first verify the actual resources. Do not assert absent images merely because they were not verified. |
| Availability paragraph 126 | TFRecords/targets/plant checkpoints “are available on Zenodo”, DOI20388787 | Owner reports a private record; exact files, version DOI and reviewer route remain unconfirmed. Replace with staged-access language below until access is actually enabled. |

### Standard-error finding: textual, not a calculation defect

A fresh check in the exact model SIF independently calculated the sample SD (denominator n−1) and
SD/√3 from all 42 saved subset medians. All 14 saved error bars agree within1e-12 with both that
independent calculation and the original `aggregate` function in
[finalize_fig2b.py](protocols/linear_probe_converged_final/finalize_fig2b.py).
The [frozen aggregate table](figures/fig2/data/fig2b_subset_aggregate_metrics.tsv) stores SE explicitly;
[the approved renderer](figures/fig2/assemble_fig2_vector.R) reads it and draws mean±SE, without dividing
it again. Example, fine-tuned two-track cell: medians 0.6289387643/0.5838541090/0.7944662273,
sample SD 0.11089742369053808, saved SE 0.06402665742016815; SD/3 would incorrectly give 0.036965807896846024.
No error-bar value, mean, artwork or reported performance needs alteration based on this finding.

The three units are separately randomized **target-subset selections**, not three independently
collected biological samples, genomic datasets or training-seed replicates. Historical selection
metadata records seed 43 and three orderings; the original generator uses 43/44/45. Each ordering is
nested across track counts. All share the frozen genomic partitions and seed 42 training protocol;
model types are paired on the selected targets. Larger subsets overlap between orderings (at 128 total
tracks, pairwise overlaps 100/101/105). Thus this SE describes conditional subset-selection variation;
it is not a biological/genome-level confidence interval or proof of independence between sizes.
That limitation is already consistent with the manuscript’s wording. No computational correction was made.

### Current-stage replacement prose

These are author-review drafts, **not statements that delivery or deposition has occurred**.

**Paragraph125 replacement:**
“Phytoformer is an Enformer-based computational framework. Source code, configurations and manuscript
reproduction procedures are maintained at https://github.com/Scrumpis/phytoformer, which remains private
during submission. A history-free demonstration using the manuscript checkpoint has been prepared for
controlled reviewer access; authorization and delivery are being arranged. Container recipes and the
identities of the executed environments accompany the code. Correspondence between newly built release
images and those historical environments has not yet been certified. Upstream implementations and
Basenji-derived preprocessing components are credited in the accompanying notices.”

**Paragraph126 replacement:**
“Public sequencing and reference inputs are identified by their authoritative accessions in the target
and preprocessing records. Processed datasets, plant checkpoints and frozen prediction inputs are staged
privately. Controlled reviewer access is being prepared, subject to the relevant redistribution permissions.
Verified access instructions and versioned archival identifiers will be supplied before publication.”

Retain the owner-controlled identifier `10.5281/zenodo.20388787` in private records, but do not claim
its public accessibility or its exact version role until the owner verifies it. The starting model
[EleutherAI/enformer-official-rough](https://huggingface.co/EleutherAI/enformer-official-rough) and
underlying Enformer/enformer-pytorch source are public third-party resources; that does not make the
plant checkpoint, processed dataset or matched SIF public. Once authorized access is actually delivered,
replace “being arranged/prepared” with the verified route and source/artifact version. No secret or
expiring reviewer token belongs in the public repository/manuscript.

**Small author checklist:** choose/promote the current upload without discarding either version;
apply the one formula phrase correction; replace or verify paragraphs 125/126; approve exact source and
artifact access wording before peer review. Cover letter/reporting forms and other unchanged editorial
items remain those in the existing publication report, not a new checklist generated here.

## Canonical checkpoint and matched environment

Use the existing general-use full176 model; no new checkpoint selection is needed.
The [distribution inventory](manifests/data_release.json),
[full176 protocol](protocols/full_176_protocol_comparison/canonical_fp16_lr2e-4.json) and
[model provenance](../docs/MODEL_PROVENANCE.md) remain authoritative.

| Required component | Exact identity | Reviewer role |
|---|---|---|
| Plant checkpoint `assets/model.pth` |1,007,316,143 bytes; SHA-256 `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4` | Seed 42 full176; validation-selected epoch66/stopped74; full Enformer fine-tuning from the pinned mammalian weights |
| Upstream `assets/base_model/pytorch_model.bin` |1,005,149,571 bytes; SHA-256 `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c` | Required by the existing loader before strict plant-state loading; do not replace that implementation |
| Upstream `assets/base_model/config.json` |439 bytes; SHA-256 `ad7a0e07b2fe40fd4c93a8528416406b4429f303946f5a93209ef26f160a034f` | Enformer architecture; snapshot `affe5713ae9017460706a44108289b13c5fee16c` |
| Model SIF, separate from the package |7,459,897,344 bytes; SHA-256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` | Same historical image, freshly verified;85 active versions/imports pass |

The model is standard enformer-pytorch 0.8.10 Enformer with a3072→176 Linear+Softplus
HeadAdapterWrapper (`post_transformer_embed=False`); strict loading reports zero missing/unexpected keys.
The executed SIF provides Python 3.10.12, PyTorch 2.7.0+cu126, NumPy 1.26.4 and pyBigWig. CPU execution
needs **no working NVIDIA driver**. Host Python 3.10+ runs only standard-library orchestration;
Singularity CE 4.1.2 is demonstrated. No host scientific dependency substitution or package installation.

The original SIF is unchanged. It may be supplied only through an approved route after installed
software/NVIDIA and other redistribution terms are checked. Neither a source OCI digest nor a recreated
image matching it is certified. Existing recipes remain candidates; rebuilding them is not an equivalent
substitute for this validated environment. An authorized remote execution route could avoid distributing
image bytes, but no account, service or link was created. Figures/fonts/R/TFRecords/scratch checkpoints
are unnecessary for this bounded demonstration.

## Staged history-free package

A private staging receipt records exact owner-local paths. The **code package** contains10 files
(75,151 bytes before archive compression): unchanged `zero_shot/run_zero_shot.py`, the existing runtime
check/inventory, software notices, a short README, example identities and
[reviewer_demo.py](reviewer_demo.py) copied as `run_demo.py`. The helper only orchestrates the existing
CLI, verifies files/coordinates and compares outputs; it contains no alternative model or preprocessing.
The code package has its own SHA256SUMS and no Git history, private evidence, weights, manuscript,
figures, fonts or collaborator records. Source bytes are verified against the development version.

The **separate payload hold** contains six files,2,013,308,013 bytes: the two weight files/config above,
`example.fa` (199,083 bytes), `targets.tsv` (11,865 bytes), and `expected.npy` (630,912 bytes). These remain
private validation materials, not an approved distribution. Each byte identity is in the package’s
example.json. The matched SIF is referenced, not copied; no checkpoint is compressed, converted or altered.
The local scratch payload hold is temporary staging, not durable archival storage or a delivery service.

The example is the first test region in the frozen TAIR10 sequences.bed, selected before inference:
input Chr1:[27,989,760,28,186,368), central output[28,030,720,28,145,408), all zero-based half-open.
The new short FASTA is a direct uppercase slice of the recorded cleaned genome. The existing CLI performs
ACGT one-hot encoding (N→all-zero); input length 196,608, output 896×128bp, 176 original ordered channels.
The existing inference encoder also matches the first frozen test TFRecord’s 196,608×4 tensor exactly
when checked against the existing evaluator decoder. No assay normalization is applied to the DNA.
Target projection removes unused site file paths while
preserving indices, identifiers, descriptions, genome and sum-stat labels. Signals remain in the model’s
training-target space, not calibrated expression or causal effects. The reference is a new **demo** output,
not replacement manuscript data; no existing predictions were overwritten.

Permissions are not inferred from private access. In particular, [NCBI’s molecular-data policy](https://www.ncbi.nlm.nih.gov/home/about/policies/)
places no NCBI restriction on distribution but does not clear third-party claims. The sequence and target
projection stay in the hold pending owner/provider review or an authorized source-acquisition route.
Plant adaptation/expected-output access and image delivery likewise require approval. Enformer/DeepMind,
Phil Wang’s MIT implementation and EleutherAI’s CC BY4.0 weights are attributed separately. Root Apache-2.0
does not clear every payload or installed image component. No uncertain resource is embedded in the code kit.

## Independent handoff validation

Two real CPU forward executions used the unchanged CLI and canonical checkpoint. The second ran the sealed
package from a fresh recipient directory, with no `.git`, developer checkout, private audit directory or
home mount. Only code, approved-for-local-validation payload copies and a fresh output root were mounted.
The same verified SIF/host were used: this is clean-directory isolation, not a new laboratory, OS build or
independently implemented prediction algorithm. No new GPU test or full performance evaluation is claimed.

| Check | Fresh result |
|---|---|
| Initial real-sequence forward | PASS; 46.55 s; peak RSS 4,460,300 KiB;176 BigWigs |
| Full clean-recipient command | PASS; 60.03 s including hashes/runtime/verification; peak RSS 4,891,456 KiB |
| Runtime check | PASS; 85 active distribution identities and imports; no dependency changes |
| Strict plant loading | PASS; missing=0, unexpected=0 |
| Output | PASS; effective shape (1,896,176); 157,696 finite, nonnegative values |
| Coordinates/channels | PASS; 176 ordered target IDs,896 intervals per BigWig; local[40,960,155,648),128-bp bins |
| Reference input | PASS; exact one-hot agreement with the first frozen test TFRecord; no TFRecords needed by the delivered demo |
| Isolation | PASS; both original/development checkouts and private audit storage are not visible inside the recipient container |
| Numeric comparison | PASS; all 157,696 values match the author-side CPU reference; maximum absolute difference 0 |
| Signal summary | minimum 0.00027121673338115215; maximum 811.4668579101562; mean 34.678455888266846 |
| Uncertainty check | PASS; 42 cell medians→14 correct SD/√3 error bars; original producer and independent formula agree≤1e-12 |
| Engineering regressions |47 source/release tests pass (5 added handoff-safety tests);3 integration tests pass |
| Frozen materials |383 existing hashes, all previous scientific manifest fields and both Word identities preserved |

Measured RAM/time are observations, not portable minima. Allow OS/runtime headroom above about 4.7 GiB
process RSS; two CPU threads are configured. The code kit is about 75 KB, but required assets/image need
about 9.5 GB disk before outputs/cache. Comparison policy is rtol 1e-4/atol 1e-5; observed same-host error is 0.
Other CPUs/OS/Apptainer installations and GPU/dtype modes were **not tested**; investigate disagreement,
do not loosen tolerance or relabel this as BF16 RC-TTA reproduction. No training, whole-genome inference,
figure rendering, checkpoint conversion, new image build or hosted Actions execution was performed.
The old265 scientific CPU/H200 evidence remains separate; it was not rerun wholesale.

The executed recipient command has this portable form (paths are placeholders for authorized delivery):

```bash
cd /path/to/code_package
sha256sum -c SHA256SUMS
python3 -B run_demo.py run \
  --assets /path/to/approved/assets \
  --sif /path/to/verified-model.sif \
  --out /path/to/new-external-run
```

Outputs include176 BigWigs and their manifest, stage logs, verification.json and run.json.
Only completed=true **and** a passing numerical/geometry verification establish success. Preflight
refuses mismatched files, extra package material and existing output directories. Failures preserve
logs and never replace the reference. Full study reproduction remains in [the existing guide](README.md),
not this one-context demo. New safety tests cover source corruption, unlisted private files, path escape,
symlinks and preservation of existing outputs/aliases. Real BigWig/numerical rejection checks supplement them.

## Smallest outstanding author decisions

1. **Authorize the payloads/environment:** approve controlled access to this exact plant checkpoint,
   example/target projection/expected output, and a lawful delivery/execution route for the matched SIF.
   Resolve actual provider/institutional obligations; alternatively authorize acquisition from providers
   rather than redistributing uncertain bytes. No new checkpoint choice or architecture work is needed.
2. **Choose and enable controlled delivery:** verify the owner’s existing Zenodo record/version/inventory
   or an approved institutional file route, recipient permissions and access instructions. No link/upload
   has been generated. Reviewers need both the code kit and authorized payloads/runtime; the kit alone
   cannot run inference. Keep credentials outside Git and keep both repositories private.
3. **Apply manuscript corrections:** the single formula phrase, staged-access language and deliberate
   current-Word promotion. For initial submission, finalize truthful wording/editorial items; before
   peer review, enable the actual access route. Public DOI deposition, full provider permissions,
   hosted release validation and reachable-history disclosure clearance remain later publication gates.
   History review does not block this explicitly history-free code handoff.

**Can an external reviewer obtain and execute it now?** The prepared workflow is technically executable
and clean-directory tested on CPU. **Access is not enabled:** no recipient can yet obtain all components
through an authorized verified route. The next necessary action is author approval and controlled delivery
of this prepared set, not another audit, training run, model rewrite or figure regeneration.
