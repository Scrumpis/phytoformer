#!/usr/bin/env python3
"""Independently validate canonical Figure 1 sources and rendered outputs."""

import argparse,csv,hashlib,json,re
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from scipy.stats import pearsonr

def sha(path):
 h=hashlib.sha256()
 with open(path,"rb") as f:
  for b in iter(lambda:f.read(8<<20),b""):h.update(b)
 return h.hexdigest()
def rows(path):
 with open(path,newline="") as f:return list(csv.DictReader(f,delimiter="\t"))
def main():
 p=argparse.ArgumentParser();p.add_argument("--canonical-root",required=True);p.add_argument("--figure-root",required=True);a=p.parse_args()
 canonical=Path(a.canonical_root).resolve();root=Path(a.figure_root).resolve();manifest=json.loads((root/"source_data/figure1_source_manifest.json").read_text())
 pair=np.load(canonical/"pearson_matrix.npy");best=rows(root/"source_data/fig1_best_matches_by_plant_category.tsv");track=rows(root/"source_data/fig1d_track_values.tsv")
 if pair.shape!=(5313,176) or len(best)!=176:raise ValueError("Figure 1 canonical dimensions failed")
 if not np.isclose(np.median(pair),manifest["panel_a"]["median_pearson"],atol=1e-15):raise ValueError("Panel a median mismatch")
 if not np.isclose(np.median([float(x["best_pearson"]) for x in best]),manifest["panel_b"]["median_best_pearson"],atol=1e-15):raise ValueError("Panel b median mismatch")
 if sum(manifest["panel_c"]["category_counts"].values())!=176:raise ValueError("Panel c category counts mismatch")
 pred=np.array([float(x["score"]) for x in track if x["role"]=="prediction"])
 displayed={}
 for role in ("high","intermediate","near_zero"):
  rr=[x for x in track if x["role"]==role];obs=pearsonr(pred,np.array([float(x["score"]) for x in rr])).statistic;stored=float(rr[0]["display_pearson"])
  if not np.isclose(obs,stored,atol=5e-12):raise ValueError(f"Panel d {role} R mismatch")
  displayed[role]=float(obs)
 if not(displayed["high"]>displayed["intermediate"]>displayed["near_zero"]):raise ValueError("Panel d ordering failed")
 outputs={}
 for name in ("figure1_canonical.pdf","figure1_canonical.svg","figure1_canonical.png"):
  path=root/name
  if not path.is_file() or path.stat().st_size<1000:raise ValueError(f"Missing rendered output: {path}")
  outputs[name]={"size":path.stat().st_size,"sha256":sha(path)}
 # showtext intentionally stores glyphs as SVG paths, so panel tags cannot be
 # validated by searching for literal text. Validate the SVG document and the
 # exact lowercase-tag contract in the canonical assembler instead.
 ET.parse(root/"figure1_canonical.svg")
 assembler=(Path(__file__).resolve().parents[1]/"plots/assemble_fig1_vector.R").read_text()
 if 'plot_annotation(tag_levels="a",tag_suffix=".")' not in assembler:raise ValueError("Canonical lowercase panel-tag contract is absent")
 legacy_tokens=("/zeroshot/","ENCFF033QAN.pred.bin128.fixed.bw","pairwise_metrics_updated_targets")
 source_text="\n".join((root/"source_data"/x).read_text(errors="replace") for x in ("figure1_source_manifest.json","fig1d_selection.tsv"))
 if any(token in source_text for token in legacy_tokens):raise ValueError("Legacy Figure 1 contamination detected")
 result={"status":"passed","canonical_only":True,"panel_a_median":float(np.median(pair)),"panel_b_median":float(np.median([float(x["best_pearson"]) for x in best])),"panel_d_display_pearson":displayed,"outputs":outputs}
 (root/"figure1_validation.json").write_text(json.dumps(result,indent=2)+"\n")
 checksum=[]
 for path in sorted(root.rglob("*")):
  if path.is_file() and path.name!="OUTPUT_SHA256SUMS.txt":checksum.append(f"{sha(path)}  {path.relative_to(root)}")
 (root/"OUTPUT_SHA256SUMS.txt").write_text("\n".join(checksum)+"\n")
 print(json.dumps(result,indent=2))
if __name__=="__main__":main()
