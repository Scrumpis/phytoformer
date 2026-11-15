# Final public-release gate

**Supported-HPC startup and bounded CPU/GPU validation: resolved / PASS.**
**Public software release: NO-GO pending the gates below. Manuscript submission is assessed separately.**

| Blocker / gate | Evidence | Resolved? | Next action | User approval/input needed? |
|---|---|---|---|---|
| HPC startup | CPU09kThc/GPUtKA4SS logs: image identities, evaluation, six geometry tests, merge, metadata; strict H200 output(1,896,176) | Yes, supported HPC | Preserve logs; no unchanged repeat | No |
| Scientific protection | Canonical manifest, inference source, frozen images/results/checkpoints and Word preserved | Yes for engineering scope | Keep scientific edits separate | Separate scientific change approval only |
| Restricted standalone fonts | Verified two-font-only update; all 683 commits preserved; main/dev at 13842b5; review export exclusions retained | Yes in cleaned branch histories | Keep originals/private archives outside source release | Final source/publication approval later |
| Font usage in artwork |429SVGs no detected font-data URI; current canonicalPDFs embedded subsets; two historical non-subset flags | Current artwork preserved; two PDFs held | Keep Arial externally licensed for frozen builders; separate public entry point defaults to Liberation Sans | Rights review if held PDFs are later included |
| GitHub retained content/privacy | Old commit still returned by authenticated REST; prior old-SHA fetch recovered both fonts despite clean branch refs | No blanket clearance | Resolve retained-object/cache risk with GitHub or permission; review source privacy; keep PRIVATE | Owner action/rights evidence and separate visibility approval |
| Model release build | Immutable-base wrapper checks98frozenversions; separate optionalHDF5/test layers | Prepared, not built | Obtain matching OCI digest; build and run dependency/fullpytest checks | Supply/recover verified digest; publication later |
| Preprocess/plot release builds |00f954…target versus5b63…metadata image mapping known; historical profiles retained | Partial | Recover aligner provenance/locks; build/test new images | Scientific dependency changes need approval |
| Data access/license/DOI |65artifact manifest,28,537,702,352bytes; owner controls existing private20388787 | Pending owner metadata | Reconcile draft/concept/version DOI, deposited files/licenses/access; no new record | Owner metadata/inventory and opening approval |
| Commit boundaries | 17 initially dirty / 22 recovered tracked edits; 65 selected additions; old checkout/index preserved | Reviewed proposal only | Review preserved five-commit sequence and separate scientific patch on dev; no bulk staging | Commit approval required |
| Source tests | 24 engineering checks, source/metadata/schema, 2083 structure and 72 result identities pass in cleaned dev recovery | Lightweight checks pass | Build/test actual image; complete actionlint/CFF and third-party review | No approval for safe checks; external publication separate |

The HPC passes are bounded contracts, not full pipeline validation. The Codex socket/FUSE restriction is
process-specific, not a scientific software failure. A recipe/export is not a built or published release.
Embedded document subsets, font-family references/outlines and standalone font programs are distinct.

## Manuscript submission readiness — separate from software release

Mechanical package verification passes:234real files =233checksum entries plus SHA256SUMS itself;
`01_READY_TO_SUBMIT/` contains only the current Word, byte-identical to its original source. No submission
file was modified. Current artwork/source packages remain separate from historical99_ARCHIVE material.
Author/editorial sign-off remains for cover letter, final Word/citation/comments/SE wording, applicable
reporting forms, availability/access/version statements and durable backup. Those are manuscript
submission prerequisites; successful HPC tests do not resolve them. A public software release is not
asserted by mechanically valid submission packaging.

See [the short decision](PUBLIC_RELEASE_GATE.md), [fonts](../../plots/FONTS.md),
[distribution checklist](DISTRIBUTION_CHECKLIST.md), [test handoff](HPC_VALIDATION.md),
[container commands](CONTAINER_COMMANDS.md), and [Git review](../../CONTRIBUTING.md).
