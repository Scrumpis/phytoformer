"""Independently verify current Fig3b local correlations from original-grid BigWigs.

One-based inclusive scaffold_4:21900000-21950000 becomes [21899999,21950000).
Display bins are 25 bp including a final single bp. These local correlations
are distinct from genome-wide correlations and the corrected Fig3c grid.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import os
import numpy as np
import pyBigWig

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def display_bins(path, chrom='scaffold_4', start=21899999, end=21950000, width=25):
    with pyBigWig.open(str(path)) as bw:
        values=np.asarray(bw.values(chrom,start,end,numpy=True),dtype=float)
    return np.array([np.nanmean(values[i:i+width]) if np.isfinite(values[i:i+width]).any() else 0.
                     for i in range(0,len(values),width)])


def run(data_root,out,path_map=None):
    if os.path.lexists(out): raise FileExistsError(out)
    if out.resolve().is_relative_to(ROOT): raise ValueError('Output must be outside the repository')
    manifest=json.loads((ROOT/'reproducibility/data/fig3ab_inputs.json').read_text())
    records={k:manifest['artifacts'][k] for k in manifest['local_display_inputs']}
    mapping=json.loads(path_map.read_text()) if path_map else {}
    signals={}
    for key,row in records.items():
        path=Path(mapping.get(key,data_root/row['destination']))
        if path.stat().st_size!=row['bytes']: raise ValueError('Input size mismatch: '+key)
        h=hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda:f.read(8<<20),b''):h.update(block)
        if h.hexdigest()!=row['sha256']:raise ValueError('Input checksum mismatch: '+key)
        signals[key]=display_bins(path)
        if len(signals[key])!=2001 or not np.isfinite(signals[key]).all():raise ValueError('Display geometry or nonfinite signal: '+key)
    with (HERE/'local_correlations.tsv').open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
    for row in rows:
        pred=signals[row['prediction_id']];observed=signals[row['observed_id']]
        value=float(np.corrcoef(pred,observed)[0,1])
        if not np.isfinite(value) or abs(value-float(row['window_r']))>=2e-8:raise ValueError('Local correlation differs: '+row['assay'])
        row['independent_r']=value
    out.mkdir(exist_ok=False)
    with (out/'local_correlations.tsv').open('x') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');writer.writeheader();writer.writerows(rows)
    with (out/'display_bins.tsv').open('x') as f:
        writer=csv.writer(f,delimiter='\t');writer.writerow(['start_0based','end_0based']+list(signals))
        for i in range(2001):writer.writerow([21899999+i*25,min(21950000,21899999+(i+1)*25)]+[signals[k][i] for k in signals])
    print('PASS: seven current local correlations, eight original-grid tracks, 2001 display bins including terminal single bp')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,default=Path('.'));p.add_argument('--path-map',type=Path);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    try:run(a.data_root,a.out,a.path_map)
    except (ValueError,OSError) as e:p.exit(2,str(e)+'\n')
