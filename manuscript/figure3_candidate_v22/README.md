# Figure 3 v22 — A. thaliana track-count labels

Continuation from v21. All ten A. thaliana track-count labels now use parentheses, for example
`(n=11)`. Track names and count values are unchanged. The darker Leaf tissue color (`#873F50`) and
all other v21 content are retained. Panels 3b and 3c are exact v21 copies.

Rebuild and validate with:

```bash
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf \
  python -B manuscript/figure3_candidate_v22/code/build.py
python -B manuscript/figure3_candidate_v22/code/validate.py
```
