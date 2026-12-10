# Phytoformer publication readiness

The manuscript was submitted to bioRxiv on December 9, 2026. Source and model/data are public;
the [release checklist](../docs/RELEASE_CHECKLIST.md) supersedes the dated access/release observations
below. Scientific authority remains [manifest.json](manifest.json).

For the v0.2.0 deposit filenames and current access instructions, use the
[installation guide](../docs/INSTALLATION.md#arabidopsis-model-and-dataset).
The public checkpoint is `athaliana_176.pth`; historical/internal checkpoint names below remain
execution provenance. Dated access observations below do not establish current public availability.

Assessed 2026-11-17 on `simplify/manuscript-repro`, scientific baseline `c38ba62` after `c428365`.
This is the current milestone assessment; [manifest.json](manifest.json) remains the scientific authority.
No manuscript, scientific implementation, accepted artwork, model or input dataset was changed.

**Reviewer-access follow-up:** [the bounded handoff report](REVIEWER_ACCESS.md) now records two successful
real-sequence CPU forwards, clean-directory numerical agreement and the exact textual corrections.
Earlier audit statements below about no new inference refer to that earlier audit; no whole-figure
reproducibility grade is upgraded by the one-context demo. Access authorization/delivery remains pending.

## 1. Executive assessment

| Milestone | Assessment | What remains |
|---|---|---|
| Nature Genetics initial submission | **PARTIAL — author completion needed** | Cover letter, current Word-version reconciliation, editorial checks, truthful availability text and the specific s.e.m. wording correction below. Initial screening need not wait for new model training, exact PDF bytes or a public container registry. |
| Controlled peer-review access | **BLOCKED until access is supplied** | The CPU demonstration is prepared and tested; authorize/deliver its code, payloads and matched runtime with access instructions, and complete requested forms. A private repository URL alone is insufficient. |
| Public software release | **BLOCKED** | Author/provider redistribution clearance, reachable-history disclosure review, accessible model/runtime inputs and final approved source integration/version. |
| Final publication | **BLOCKED pending the above** | DOI-archived result-producing code, final data/model access statements and permanent inputs/source data, completed applicable reporting and journal production materials. |

The evidence supports the retained results within the boundaries below. No new scientific failure was
identified. Missing public access is a real usability gap; cosmetic render differences and unrerun full
training are not themselves failures of the reported calculations. Both GitHub repositories remain private.

## 2. Scientific identity and contributions

**Phytoformer is an Enformer-based computational framework for plant regulatory genomics.**
It supports transfer learning, fine-tuning and evaluation of sequence-based regulatory predictions
across plant species. It does not introduce the Enformer architecture.

| Category | Verified scope |
|---|---|
| Architecture | Enformer trunk and standard library HeadAdapterWrapper:3072-feature Linear+Softplus plant head. No novel trunk architecture identified. Credit Avsec/DeepMind and Phil Wang’s MIT enformer-pytorch 0.8.10 separately. |
| Methodological/computational | Plant adaptation and the experimental design: frozen target/split preprocessing; full-model versus scratch/subset/probe comparisons; coordinate-safe cross-species inference; annotation-aware regional AP and position controls. Not every script is a novel method. |
| Software/reproducibility | Stage-based preprocessing/training/inference/evaluation, strict checkpoint/track contracts, immutable input identities, current builders and independent numerical verification. |
| Empirical findings | In the frozen 176-track comparison, mean/median test r is 0.737283/0.748722 for fine-tuning versus 0.622548/0.645315 for scratch; all 176 paired values improve. This is a specific comparison, not a universal performance claim. A. lyrata evaluation tests transfer without recipient weight fitting. |

The starting weights are EleutherAI’s PyTorch port of mammalian Enformer weights (CC BY4.0), not
original Phytoformer pretraining. Scratch construction uses the same Enformer configuration with random
learned weights and explicit initialization safeguards. Plant head adaptation is not architectural novelty.
Full-model fine-tuning and scratch have different selected LR/budget settings; see the original protocols.
Recipient observations inform preprocessing/evaluation, and recipient-label-guided track selection in a
separate analysis is selection adaptation. Current Fig. 3c averages 49 mark-selected channels within then
across BioProjects; it is not a claim of universal label-free channel selection or causal regulation.
Only the tested species/assays are supported empirically. [Model provenance](../docs/MODEL_PROVENANCE.md)
now explains these boundaries. The inspected manuscript already describes an Enformer workflow; no
unsupported “novel architecture” claim was found. The README now states the framework identity explicitly.

### Configuration contract

The frozen full176 protocol uses 196,608-bp inputs,114,688-bp central predictions,40,960-bp margins and
896×128-bp output bins. TAIR10 `GCF_000001735.4` has 473/46/46 train/validation/test windows after
full-context separation, with 64 ATAC,109 ChIP and 3 CAGE outputs in the frozen target order. Targets use
sum128/scale1 and recorded assay soft-clipping thresholds 256/608/64, extreme clipping and float16
serialization; do not substitute an unrecorded normalization. A. lyrata processing is separately recorded.

Seed 42 full-model training uses FP16/scaling, Adam 2e-4 (betas 0.9/0.999; eps1e-8), Poisson NLL with
`log_input=False`, `full=True`, eps1e-8, micro-batch2/accumulation8, clip0.2,625-step warm-up,
ReduceLROnPlateau factor 0.5/patience 2/minLR 1e-6, max100 epochs, early-stop patience 8/minDelta 0.001,
RC and3-bp jitter. Validation selected epoch66/stopped74. The general CLI’s5000 warm-up default is
**not** this protocol. Scratch candidate B uses LR1e-4, max150 and selected epoch72. Seed 42 does not
guarantee bitwise determinism: CUDA/TF32 and nondeterministic kernels remain recorded limitations.
Subset BF16 and frozen-feature FP32 AdamW probes have their own protocols, not shared defaults.
Original configurations, loss/selection code and checkpoint hashes are retained under
[revalidation](protocols/README.md); training hardware/time requests are observations, not minimums.

## 3. Requirements, evidence and prioritized blockers

Policy sources checked2026-11-17. Several Nature HTML pages redirected to inaccessible cookie/identity
pages; the official indexed text, NG editorial and accessible official PDFs were used. No claim is made
that every portal field or editor-specific request has been independently inspected.

| Requirement | Required / recommended / optional | Status | Existing evidence | Gap / action | Priority / milestone |
|---|---|---|---|---|---|---|
| Initial manuscript with methods/figures and cover letter | Required at submission | PARTIAL | Canonical Word and approved artwork preserved | Author cover letter/editorial completion; initial Word/PDF/TeX allowed, final formatting is later | P0 submission; [initial guidance](https://www.nature.com/ng/submission-guidelines/preparing-your-submission), [formats](https://www.nature.com/ng/submission-guidelines/initial-formatting) |
| Data Availability with sources/restrictions | Required | PARTIAL | Accession/target records and exact artifact catalogs | Replace unverified public-deposit claims; supply minimum supporting inputs to reviewers, then publication access | P0 submission/review/final; [reporting standards](https://www.nature.com/nature-portfolio/editorial-policies/reporting-standards) |
| Central custom code and software checklist for referees | Required before peer review when applicable | BLOCKED | Retained source, README, scripts and local checks | Supply actual reviewer access and requested checklist | P0 review; [NG policies](https://www.nature.com/ng/editorial-policies) |
| Installation, dependencies, test/example inputs, outputs and usage | Required for central custom software submission | PARTIAL | CLI startup tested; tensor/geometry/H200 evidence; stage docs | Small real-sequence CPU demonstration now passes; accessible matched runtime/checkpoint delivery remains pending | P0 review; [code submission guidance](https://media.nature.com/full/nature-cms/documents/GuidelinesCodePublication.pdf) |
| Code Availability and DOI-deposited code supporting major results | Required by NG before publication | BLOCKED | Versioned Git source; owner-controlled Zenodo identifier | Confirm a permanent exact software snapshot and version DOI; current private data DOI alone does not establish this | P0 final; [NG code editorial](https://www.nature.com/articles/s41588-023-01411-0) |
| Model weights and test inputs enabling evaluation | Required insofar as essential supporting materials; no specific host mandated | BLOCKED | Exact full176/scratch/upstream identities and previous strict-loading evidence | Give reviewer access; finalize compatible public checkpoint/terms/acquisition | P0 review/public/final; [reporting standards](https://www.nature.com/nature/editorial-policies/reporting-standards) |
| Life-science Reporting Summary | Required when requested before review/final | PARTIAL | Methods, sample units, controls and preprocessing retained | Authors complete current form, study design and applicable public-data ChIP/plant fields; do not invent wet-lab experiments | P0 at editorial request; [NG policies](https://www.nature.com/ng/editorial-policies), [reference form](https://www.nature.com/documents/nr-reporting-summary-flat.pdf) |
| ML reporting checklist | Recommended preparation; mandatory only if editor requests | NOT VERIFIED | Configurations, partition/seed/selection records | Verify applicability with editor; not an assumed additional NG submission requirement | P1; [ML checklist](https://www.nature.com/documents/ML-reporting-summary.pdf) |
| Clear scientific units, statistics and controls | Required reporting | PARTIAL | Per-track versus region versus donor grouping documented | Author corrects s.e.m. wording; do not alter plotted values | P0 submission; [statistics fields](https://www.nature.com/documents/nr-reporting-summary-flat.pdf) |
| Source-data files and final figure formats | Required where applicable at final production; otherwise encouraged | PARTIAL | TSV/JSON data,3 tables and33 artwork references | Reconcile Word’s two supplementary-table references with 3 retained tables; prepare editor-requested source-data workbooks | P1 now / P0 final if requested; [AIP guidance](https://www.nature.com/ng/submission-guidelines/aip-and-formatting) |
| Rights, attribution and disclosed access restrictions | Required | PARTIAL | Apache-2.0/NOTICE; MIT text; separate CC BY weights notice | Author/provider sign-off below; do not infer ownership from commits or public accessions | P0 public/final; [policies](https://www.nature.com/ng/editorial-policies) |
| Open-source license and unfamiliar-colleague installation check | Recommended | PARTIAL | Apache-2.0 approved; local engineering checks | Real external-user demonstration remains outstanding | P1; [code guidance](https://media.nature.com/full/nature-cms/documents/GuidelinesCodePublication.pdf) |
| Package registry, GHCR/HF mirror, pixel-identical graphics or fresh full retraining | Optional | NOT APPLICABLE as universal requirements | Existing scripts and mapped environments suffice in principle | No invented requirement for PyPI, GPU CI or reconstructing frozen vector artwork | P2 |

The NG code editorial distinguishes understandable documented analysis code from a guarantee that every
HPC script runs universally. A usable advertised research tool still needs its actual dependencies and
example inputs. Code submission guidance also asks for installation/demo timing; none is invented here.
No clinical trial, human-participant or de-novo wet-lab reporting obligations are inferred for this
public-data plant study. Editors/authors determine applicable form sections.

### Concrete unresolved actions

- **P0 — Author-controlled availability:** confirm record20388787’s contents, draft/concept/version
  relationship and reviewer access; approve code/data/checkpoint versions, creators and rights. Populate
  exact file URLs. Public GitHub, Zenodo and versioned OCI availability must not be asserted prematurely.
- **P0 — Manuscript factual wording:** canonical Word Methods (paragraph beginning “To assess the effect
  of training track count”) says s.e.m. is sample SD divided by 3; retained code/data use SD/√3 for n=3.
  Recommend correcting the prose only. Availability paragraphs claim GitHub/container tags and public
  Zenodo access not verified here. Authors must reconcile them. Word was not edited. Fig. 3c’s legend
  already labels its profiles conceptual, not measured loci; no correction is needed there.
- **P0 — Rights/disclosure before public visibility:** authorize retained original artwork and derived
  records, lawful document font use, provider obligations and historical disclosure. Exact affected
  categories are in [distribution boundaries](../docs/PUBLIC_DISTRIBUTION.md). No new broad legal grant
  is implied by Apache-2.0. Link provider genomes/annotations instead of repackaging uncertain rights.
- **P1 — Portable execution:** match an accessible model environment and lock/distribute the additional
  R library. The preprocess candidate lacks bwa-mem2; recover the executed version before attempting a
  raw-read rebuild. This does not invalidate the existing processed TFRecord evaluation.
- **P1 — Rendering and CI:** document final export libraries, externally test installation, run actual CI
  after approved integration. No need to repair harmless PDF metadata or rerun training for appearance.

### Reachable Git history

A fresh read-only scan at the baseline covered694 locally reachable commits,7,952 objects and4,392
blobs (431,197,074 bytes). Neither known excluded Arial blob is reachable; no standalone font-program
payloads or screened credential patterns were found. This bounded screen is not proof of absence of
all possible secrets. The two largest blobs are legitimate Fig. 1 source TSVs (about28MB each), not weights.
Historical internal records remain in102 paths;1,062 blobs contain institutional/HPC paths. Paths alone
are not credentials or automatically prohibited, but owners must clear disclosure and third-party rights
in retained history, not merely approve today’s tree. Detailed hits/backup metadata remain private.

Connected GitHub checks confirmed `Scrumpis/phytoformer` (ID1460743453) and its historical archive
(ID920242704) are both **PRIVATE**, with main/dev advertised by the API. No settings changed. Fresh SSH
`ls-remote` failed for lack of a usable key; complete remote tags/hidden refs could not be rechecked.
No local tags are present. Prior isolated-repository font-object access checks are reused, not claimed
as a fresh GitHub-wide purge. No newly exposed payload was found that justifies discarding development
history. Prefer the existing identity/history after owner review; propose isolated targeted remediation
only for specifically uncleared content. Do not make a new repository or rewrite history automatically.

Current source CI is read-only/pinned/time-bounded; container builds are manual and cannot publish.
The API combined-status result for the recorded remote dev commit contained no statuses; that endpoint
is not a complete Actions check-run inventory. Actual latest remote Actions outcomes remain **NOT VERIFIED**.
This unpushed branch has no new Actions result. Never equate the local passes below with hosted CI.

## 4. Scientific reproducibility matrix

Grades: **A** calculation and final figure independently reproduced within the stated input boundary;
**B** calculations reproduced but graphics differ nonscientifically; **C** authoritative results/provenance
verified without full calculations rerun; **D** essential material missing. A grade does not imply model
training was repeated. Evidence below is **inspected prior simplification evidence**, unless marked fresh.
All 33 artwork identities and saved reference checks are freshly rechecked separately in section 8.

| Figure / analysis | Objective and authoritative inputs / original code | Evidence and grade | Outstanding boundary |
|---|---|---|---|
| Fig. 1a/b | Human→plant all-pair/best-match correlations; observed/null5313×176 matrices; `reproducibility/protocols/regenerate_fig1_human_zero_shot.py`; Fig. 1 package | **C** overall:935,088 pairs per matrix and176 maxima checked;48 predetermined raw correlations independently recomputed; approved SVG reproduced | Full raw pair matrix not independently recomputed; upstream inference external |
| Fig. 1c/d | Donor-category/selected locus; fixed selection table and saved observed/predicted tracks; canonical R producers | **C** overall; source selection/statistics and approved SVG/PNG verified | Local retained source is not fresh inference or all raw tracks |
| Fig. 2a | Full176 fine-tuning and scratch held-out r; strict evaluator, paired176 TSV, selected checkpoint/protocol | **C**; mean/median/paired differences rederived from retained metrics; SVG exact | Full checkpoint-driven test evaluation not independently rerun in this pass |
| Fig. 2b |42 subset/probe cells,14 summaries; frozen subset/probe workflows and3 subset selections each | **C**; saved cell aggregation verified, SVG exact; s.e.m. is SD/√3 |42 model evaluations/training not repeated; subset-selection variation is not biological replication |
| Fig. 2c | Plant predicted versus observed local tracks; retained numeric tracks and R renderer | **C**; SVG exact | Original inference external; PNG rasterization and PDF metadata differ |
| Fig. 3a | A. lyrata whole-genome correlation352 rows; `zero_shot/eval_zero_shot.py`, original-grid producer/target preprocessing | **C**; saved global metrics/population matched to display; final assembly exact |176 original-grid BWs+2 observations; full raw global evaluation not rerun; violin vector source retained |
| Fig. 3b | Selected A. lyrata locus and7 correlations; `analyses/fig3/local_correlations.py` | **C** overall;7 raw BigWig correlations independently match using8 verified files/2001 display bins | Signal curves retained vector components; assembly is not independent rerendering of curves |
| Fig. 3c | Annotation-aware AP/controls; `analyses/fig3c/recompute.py`,49 corrected-grid channels, peaks,FASTA/GFF,PRIMARY/CHANNEL_AP references | **A** from frozen prediction/experimental inputs:62 verified files;294 rows/12 summaries match≤1e-12; panel SVG exact | No new inference; public input access outstanding; original a/b grids must not be substituted |
| ED1 | Architecture/preprocessing schematic; existing builder | **A**, schematic rendering only, no experimental calculation | External typography; not evidence of pipeline execution |
| ED2 | Candidate-count/category balancing; retained matrices and `analyses/donor_structure.py` | **A** at retained-correlation-matrix boundary;1000 draws/100000 permutations, source tables agree; PNG matches | Original whole raw correlation matrices not independently recalculated |
| ED3 | Balanced transfer/correspondence from the same donor matrices | **A** at that same boundary;7 donor source tables reproduce, PNG matches | Candidate sensitivity, not independent biological or genomic replication |
| ED4 | Individual-donor/top-K composition and influence | **A** at that same boundary; source tables reproduce, PNG matches | One genomic null realization; no extra independent null datasets claimed |
| ED5 | Scratch versus fine-tuning paired176 track performance; frozen trainer/selection, paired table and `render.R` | **C** overall; saved statistics and exact SVG verified | No fresh training/evaluation; PNG export differs; current number is ED5 despite old filename |
| ED6 | Three single-H2A.Z adaptations, recipient cross-feature associations, enrichment and loci; retained original workflow and numerical records | **C**; final renderer/PNG and saved metrics/loci verified | Fresh enrichment/recipient evaluation not rerun;3 datasets are not training-seed replicates or measured recipient H2A.Z |
| Supplementary target tables (A. thaliana/A. lyrata) |2 frozen TSVs, original generator and source target metadata | **C**; byte identities verified | No fresh full generator run from external acquisition inputs |
| Supplementary scratch table |176-track paired TSV and original generator | **C**; byte identity/reference values verified | Author reconcile3 retained tables versus2 Word references |
| Full176 seed controls | Seeds41/42/43 protocol/selected identities and reviewed summary | **C**; reviewed records retained | Only3 runs; nondeterminism/limited seed sampling; no repeat training |
| Method correctness / negative controls | Split/context overlap, terminal/partial128-bp bins, RC/TTA, strict state/channel contracts, finite data, AP masks/ties, position controls, donor/null checks |265 prior CPU regressions passed; Fig. 3c producer/independent primitives/scikit-learn agree | Unit tests and partial raw checks do not establish full raw-read-to-figure replication |

Final Fig. 3c refers to the **corrected** terminal grid, whereas a/b use the original September4-v2 grid.
The raw Fig. 3c verification is not “original-grid Fig. 3c” evidence. Model AP for H3K4me3/H3K27me3 is
0.8755603027409202/0.6245541878340818 versus selected position controls0.6852512900863097/
0.21223173274991577. Region definitions, full-bin finite/ACGT common masks, consensus experimental
peaks, per-channel AP and equal BioProject averaging remain explicit in the [method](analyses/fig3c/README.md).
No D-grade loss of an essential implementation was identified. Public unavailability is tracked separately.

## 5. Artifact publication inventory

Exact row-level sizes, checksums, roles and extraction destinations are already maintained in the
[65-file inventory](manifests/data_release.json), [178 original-grid track inventory](data/fig3ab_inputs.json)
and [62 corrected-grid input inventory](data/fig3c_inputs.json). These are the inventories, not new
parallel lists.305 rows represent302 distinct SHA-256 identities totaling30,863,605,820 bytes, excluding
the upstream snapshot and environments. Duplicate basenames across prediction generations are distinct.

| Artifact / role | Exact size and identity / current location | Provider, rights and proposed access | Necessity |
|---|---|---|---|
| General plant checkpoint | `models/athaliana/full176/model.pth`;1,007,316,143 bytes; SHA `52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4` | Verified local; private owner deposit proposed, URL null; adaptation of CC BY upstream, author terms pending | Inference + manuscript |
| Scratch comparator | `models/manuscript/best_model.pth`;1,007,336,270 bytes; SHA `5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e` | Verified local; owner approval/versioned research-data record | Fig. 2a/ED5 reproduction, not ordinary inference |
| Upstream weights | `pytorch_model.bin`;1,005,149,571 bytes; SHA `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c` | Public EleutherAI model at revision `affe5713ae9017460706a44108289b13c5fee16c`; CC BY4.0; exact URLs in existing inventory | Architecture/checkpoint construction and pretrained/fine-tuning workflows |
| Upstream config |439 bytes; SHA `ad7a0e07b2fe40fd4c93a8528416406b4429f303946f5a93209ef26f160a034f` | Same public pinned snapshot; fresh local hash + public metadata checked | Compatible model construction |
| A. thaliana training data |7 files193,728,008 bytes: targets,sequences,statistics,2 train TFRecords,valid,test | SRA/GEO-derived; local verified inventory; provider/accession-to-target review before deposit | Fine-tuning/full study; targets also inference |
| Full selected models/datasets/reference set |65 files28,537,702,352 bytes, including above overlaps, A. lyrata TFRecords,21 subset models,21 probe heads,3 H2A.Z checkpoints,2 additional full176 seeds | Exact destination/hash per row; owner-controlled Zenodo20388787 scope/version/access unverified | Full manuscript, not minimum inference |
| Original Fig. 3a/b BWs |178 files1,625,244,479 bytes; original predictions+observations | Author-derived/NCBI-source records; original hashes sealed, local8 rehashed in prior phase; permanent download pending | Whole Fig. 3a;8-file subset for Fig. 3b |
| Corrected Fig. 3c inputs |62 files722,065,477 bytes, including 49 predictions, observed signals, peaks,TAIR targets,A. lyrata FASTA/GFF | All 62 previously verified; JGI/Phytozome/reference and derived-data obligations need approval or provider acquisition links | Fig. 3c numerical reproduction |
| Approved artwork / compact numerical source data | Git `figures/*/reference`, `figures/*/data`, `data/`, reviewed `analysis_records`; per-file SHA256SUMS | Author artwork/data permission pending; do not infer software license covers them | Saved-source reproduction/review |
| Model SIF |7,459,897,344 bytes; SHA `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c` | Fresh verified local image; no distributable OCI digest/download certified; dependency image licenses need review if shipped | Scientific runtime |
| Figure / preprocess environments | Exact SIF hashes and additional libraries in [execution guide](../docs/CONTAINER_EXECUTION.md) | Local historical environments; no self-contained public R counterpart; preprocess raw aligner recipe incomplete | Figure/full preprocessing stages respectively |

Fresh2026-11-17 checks cover plant/scratch/upstream/config and the model SIF. The65-artifact/62-input
and local8-track checks above reuse inspected earlier receipts; they were not all rehashed again here.
Raw SRA reads should remain authoritative accession downloads. Do not republish full JGI genome/GFF or
uncleared provider tracks merely because they can be downloaded. The root Apache-2.0 license, bundled
Basenji Apache notices, installed enformer-pytorch MIT text and separate CC BY model attribution remain
appropriate; an image’s full installed license inventory is an additional distribution boundary.

Reuse the owner’s existing Zenodo record if it has the intended research-data scope; confirm whether
20388787 is draft, concept or version before assigning anything. NG requires a DOI software snapshot
by publication; link software and data records without duplicate deposits. Optional Hugging Face mirrors
are P2. [Zenodo’s documented limits](https://help.zenodo.org/docs/deposit/manage-files/) are100 files/50GB
by default: lossless workflow archives with member+archive checksums suit these catalogs; compressed
sizes are unmeasured. Keep about2×payload free if retaining archive and extracted data, plus environment
and computational outputs. No large package or upload was created.

## 6. External usability

| Task | Current capability | External gap |
|---|---|---|
| Install/inspect | Clone + native source checks; exact-SIF imports and prediction/training/evaluation help freshly pass | No published pip package is claimed/required; matched runtime not publicly obtainable yet |
| Infer | Maintained CLI and prior H200; fresh CPU held-out context and clean-recipient comparison `(1,896,176)` | See reviewer follow-up for fresh inference; authorized delivery of plant/upstream weights, inputs and matched image remains pending |
| Interpret | BigWig ordered targets,128-bp bins, inverse RC and terminal coverage documented | Do not interpret target-normalized signals as calibrated expression or causal activity |
| Fine-tune | Real TFRecord/base snapshot CLI; frozen paper protocol retained separately | CUDA and data required; no fresh optimizer/training smoke here |
| Reproduce a manuscript analysis | Saved-source checks run now; Fig. 3c raw-input workflow ran previously on 1 CPU (~69s, peakRSS688MiB) | Private input access must become reviewer-accessible/public; exact figure environment separate |

Freshly tested commands, from repository root with the identified model SIF:

```bash
python -B tools/check_release_source.py
python -B tools/validate_repository_structure.py
singularity exec --cleanenv --env PYTHONNOUSERSITE=1 \
  --bind "$PWD:/repo:ro" --pwd /repo "$MODEL_SIF" \
  python -B zero_shot/docker/check_release_runtime.py \
  --expected zero_shot/docker/frozen-runtime-packages.json --imports
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo "$MODEL_SIF" \
  python -B zero_shot/run_zero_shot.py --help
singularity exec --cleanenv --bind "$PWD:/repo:ro" --pwd /repo "$MODEL_SIF" \
  python -B reproducibility/validate_saved_results.py
```

These perform source/import/record checks, not inference. Actual inference, input preparation, outputs
and new-data fine-tuning commands are in the existing [prediction](../zero_shot/README.md),
[preprocessing](../preprocess/README.md) and [training](../finetune/README.md) guides. Their help interfaces
were checked, not their GPU commands. No PyPI release, plant download URL, image digest or successful
external-user installation is invented. Docker/Podman/GPU access are unavailable here. pytest is a test
layer, h5py is an optional HDF5 workflow dependency, and production PyYAML6.0.3 legitimately differs
from source CI6.0.2. The frozen model lacks Liberation Sans; supply the openly licensed font in a plotting
environment, not a numerical-dependency upgrade. It does not block saved numerical or model evaluation.

## 7. Manuscript-support checklist and draft statements

The existing submission package and the newly uploaded Word version were inspected read-only. The
upload adds Fig. 3c AP values to the abstract, updates author details and refines wording; the s.e.m.
and availability sentences remain unchanged. Neither Word file was modified or replaced. No matching
PDF was verified, but initial Word submission is allowed. The package has 3 main and 6 Extended Data
figures, a QC inventory and source assets. Its ready-to-submit directory still contains the earlier
Word version; the current upload must be reconciled and promoted by the author before submission.
Cover letter, author editorial approval, applicable completed
reporting/code forms, table-number reconciliation and final availability decisions remain outstanding.
Do not fabricate these author documents or duplicate the experimental workspace into submission files.

**Data Availability — author-review draft, not a deposition claim:**
“Public sequencing inputs are identified by the SRA/GEO accessions and reference identifiers in the
ordered target and preprocessing records. Numerical source records for the manuscript figures accompany
the Phytoformer source distribution. Processed TFRecords, selected plant checkpoints and frozen prediction
inputs are staged for archival distribution; the versioned accession, file inventory, provider permissions
and reviewer-access route must be finalized before claiming public availability.”

**Code Availability — author-review draft:**
“Phytoformer is an Enformer-based computational framework. Original source, configurations and manuscript
reproduction workflows are maintained at https://github.com/Scrumpis/phytoformer. The repository is currently
private; editor/referee access must be arranged. Before publication, an exact software snapshot will be
archived with a verified version-specific DOI. Upstream architecture, implementation and weight attribution
are described in the accompanying notices.” Replace staged language with verified identifiers at release.

**Checkpoint/version statement — author-review draft:**
“The validation-selected A. thaliana full176 checkpoint (seed 42, epoch66; SHA-256 52a66b1b…d9eecb4)
is distinct from the original mammalian initialization and scratch comparison. Its exact artifact identity,
input geometry, ordered targets and initialization revision are specified in the distribution inventory;
public deposit and adapted-weight terms await author approval.” Use the full hash from section 5 in records.

**Checklist completion:** code/software materials should identify OS/runtime, dependencies/hardware,
installation and example commands, expected outputs and measured timings; a CLI help receipt is not the
demo. Report full-context partitions, target order, randomization/seeds, exclusions, selection rules and
actual replication units. Existing AI assistance disclosure is present; no AI authorship is invented.
Use current editor-provided forms. Editors may request the ML checklist; applicability remains unverified.
Human/clinical and new wet-lab entries must not be fabricated for this public-data analysis.

**Methods-to-code navigation:** preprocessing→`preprocess/`; full-model→`finetune/` plus frozen full176
configuration; scratch/subsets/probe→`reproducibility/protocols/`; inference→`zero_shot/`; regional metrics→
`analyses/fig3c/`; canonical renderers/source tables→`figures/` and manifest. Original Fig. 3a/b inference
is retained separately. Cite software commit, adapted checkpoint, dataset version and upstream sources;
CITATION.cff remains provisional pending real creator list, release version/date, publication citation and
verified DOI. No invented contributor identity or DOI was added.

## 8. Changes and validation

Local commit `ee89033` corrects runtime metadata/constraints and adds 3 source regressions. This report
and targeted README, provenance, training, distribution, environment and testing updates form the
subsequent documentation commit; obtain its exact ID with `git log -2 --oneline` after completion.
The existing manifest receives descriptive assessment metadata only; 43 stale artifact authority pointers
are directed to current Figure2/ED5 entries while their historical pointers are retained explicitly; all previous scientific fields,
figures, sources, numerical claims and original paths are preserved. Only changed runtime/authority metadata
entries are updated in SHA256SUMS; scientific source/reference hashes are not redefined.

Freshly executed on 2026-11-17:

- `python -B -m unittest discover -s tests/release_checks -v`: **42 passed** (3 inventory regressions plus 1 current-authority pointer regression).
- `python -B -m unittest discover -s tests/integration -v`: **3 passed**.
- `python -B tools/check_release_source.py`: syntax, Bash, maintained links and bounded current-source screen.
- `python -B tools/verify_release_artifacts.py --validate-manifest`: artifact contract only, not a download.
- `python -B tools/validate_repository_structure.py`: **383 hashes/103 dependency paths/305 catalog rows**.
- `python -B reproducibility/records/20261022/verify_record.py`: reviewed saved-record identity.
- Exact-SIF `python -B tools/validate_release_metadata.py`: YAML/workflow/CFF contracts (not full actionlint/CFF schema).
- Exact-SIF `check_release_runtime.py --expected ... --imports`: **85 active identities/imports pass**;
  eight vendored-only entries separated, two actual active metadata versions corrected. No environment change.
- Exact-SIF `reproducibility/validate_saved_results.py`: saved numerical calculations pass.
- Exact-SIF prediction, training and zero-shot evaluation `--help`: startup succeeds without weights/network.
- Fresh SHA verification of model SIF, plant/scratch/upstream checkpoint files/config; baseline protection
  guard for all retained scientific sources, artwork, numerical references and canonical Word; Git diff checks.

Previously executed and inspected, **not rerun**:265 scientific CPU tests with no failures/skips; primary
Fig. 3c numerical recomputation, donor and Fig. 3b checks, all 9 figure renders, all 65 external artifact hashes,
prior strict H200 checkpoint loading/one-context inference. Those receipts establish their bounded scopes
in section 4. No new GPU, preprocessing/training, whole-genome inference, container build/pull or hosted
Actions run was performed. No public upload or external setting changed. Detailed command/output and
private history receipts are retained outside source; they are not public runtime dependencies.

## 9. One recommended next task

**Owner-controlled reviewer-access completion**, rather than another software audit. Confirm the existing
Zenodo record/version, approve per-artifact redistribution, and provide a restricted reviewer download
route for the plant checkpoint, exact upstream snapshot reference, small validated input/expected output,
ordered targets and matched runtime. Use the existing prediction CLI and H200 smoke fixture/evidence;
do not invent another inference implementation. Acceptance: an unfamiliar researcher can obtain the
approved bytes, verify checksums and run the documented bounded example with recorded timing/output
shape; update the existing inventory URLs and availability statements with facts. No retraining, artwork
changes, public visibility or duplicate DOI record. If permission/deposition is not complete, finish that
author action before assigning new implementation work.
