# Bounded final Fig3c annotation-claim audit

Start with REPORT.md for the decisive QUALIFIED GO and stopping point.
No figure, manuscript, historical output, scientific definition, threshold or cohort
was modified. New-only audit code/results/logs plus required publication-status entry.

Fresh: GFF/peak-based regions/labels/positional scores,49output APs,294regional
means from49primaryBigWigs,6displayed scalar values,4existing correlation macro
aggregations. Existing mask and regional score arrays retained; neither genomewide
inference nor new correlation evaluation was launched. Code imports no earlier
metric functions. Exact new inputs and SHA256 identities are recorded in results/.
Code/result evidence routing is EVIDENCE.tsv. Frozen canonical artwork remains exact.

Executed at repository root, all exit0:

```sh
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
python -B manuscript/figure3_canonical_20261112/code/verify_freeze.py
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_final_annotation_claim_audit_20261112/code/check.py > audit/fig3c_final_annotation_claim_audit_20261112/logs/check.log 2>&1
```

SIF SHA256c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c.
Preflight72reviewedfiles/2083structuralhashes,958localnotrequested/33cachesexcluded;
canonical freeze16sealed files/6copies/current pointers PASS. Computational check
runs only in the verified SIF; native Python used for standard-library file/hash/
CSV/JSON/document checks. AP tolerance2e-12; sampled regional means1e-10.
No mapping, peak calling, training, installation, job or extra parameter selection.
Previous scientific upstream reconstruction/audit and frozen packages remain intact.

For a fresh verification copy, put this package directly under audit/, preserve
code and access to the recorded dependencies, then run check.py only into that
new package. It writes only its own results/logs; do not rerun inside a sealed copy.
No public raw-input download/retraining reproducibility claim is made.

Suggested next action: retain locked artwork, incorporate narrow wording into caption/
Methods and proceed to manuscript finalization. No further scientific analysis needed.

Final preservation checks PASS canonical16files, independent prior audit110,
annotation-aware evaluation408and approved source59. No historical bytes changed.
Read-only integrity check: `python -B audit/fig3c_final_annotation_claim_audit_20261112/code/verify_integrity.py`.
