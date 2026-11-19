# Annotation-aware evaluation and signal retrieval

[Project](../README.md) · [Installation](../docs/INSTALLATION.md) · [Manuscript reproduction](../reproducibility/README.md)

Score predicted BigWigs against experimental signal or inspect candidate regulatory regions.
These utilities are research methods, not a calibrated genome annotation service.

Inputs are predicted and observed BigWigs with compatible genome names, binning and evaluation regions.
Optional gene annotations must use the same assembly and coordinates. Use the model runtime described
in [installation](../docs/INSTALLATION.md); scientific evaluation requires the recorded environment.

`regulatory_retrieval_metrics.py` computes top-fraction bin overlap and enrichment.
## Run

From repository root, with `MODEL_SIF`, `INPUTS` and `OUTPUTS` set:

```bash
singularity exec --cleanenv \
  --bind "$PWD:/repo:ro,$INPUTS:/inputs:ro,$OUTPUTS:/outputs" --pwd /repo \
  "${MODEL_SIF:?set the identified model SIF}" \
  python annotation/regulatory_retrieval_metrics.py \
  --pred-bw /inputs/predicted.bw --true-bw /inputs/observed.bw \
  --out-prefix /outputs/retrieval --bin-size 128 --peak-quantile 0.001 --scale rank --write-bed
```

It writes summary CSV and JSON files and optional BED outputs beside the prefix. Ranking here
uses the stated bin population and top-fraction definition; it does not establish independently
called ChIP-seq peaks, regional average precision, causal function or calibrated uncertainty.
Outputs can support diagnostic comparisons or later figure preparation.

`ranked_bin_analysis.py` supplies related ranked-bin analyses. Additional locally developed annotation utilities have separate validation histories and are not
part of the engineering source selection or manuscript/general-use defaults.

The primary current manuscript Fig.3c uses **annotation-aware regional AP**, not the top-q retrieval
example above. Its frozen metrics, producer, corrected prediction grid, GFF/peak labels, common mask,
position controls and equal BioProject weighting are routed in
[manuscript reproduction](../reproducibility/README.md) and the canonical manifest.
Historical output selections and enrichment workflows remain preserved as provenance.
