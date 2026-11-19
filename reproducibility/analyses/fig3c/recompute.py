"""Recompute primary Fig3c region AP from frozen BigWigs, FASTA, GFF and controlled peaks.

Independent raw-input primitives and the original producing AP/weighted-mean
functions must agree before reference values are read. No fitting or inference.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import tempfile
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
import independent_math as im
from production_math import pr_curve, gene_summaries

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def read(path):
    with Path(path).open() as stream: return list(csv.DictReader(stream,delimiter='\t'))


def run(data_root,out,path_map=None,check_inputs=False):
    if os.path.lexists(out): raise FileExistsError(out)
    out=out.resolve()
    if out.is_relative_to(ROOT): raise ValueError('Outputs must be outside the repository')
    manifest=json.loads((ROOT/'reproducibility/data/fig3c_inputs.json').read_text())
    rows=manifest['artifacts'];mapping=json.loads(path_map.read_text()) if path_map else {}
    paths={r['id']:Path(mapping.get(r['id'],data_root/r['destination'])) for r in rows}
    expected={str(paths[r['id']].resolve()):r for r in rows}
    for row in rows:
        p=paths[row['id']]
        if not p.is_file() or p.stat().st_size!=row['bytes']: raise ValueError('Missing/size-mismatched input: '+row['id'])
    verified={}
    def record(path,role):
        p=Path(path);key=str(p.resolve())
        if key not in expected: raise ValueError('Unspecified scientific input: '+str(p))
        if key not in verified:
            h=hashlib.sha256()
            with p.open('rb') as f:
                for block in iter(lambda:f.read(8<<20),b''):h.update(block)
            if h.hexdigest()!=expected[key]['sha256']: raise ValueError('Input checksum mismatch: '+expected[key]['id'])
            verified[key]=expected[key]['sha256']
    im.record=record
    if check_inputs:
        for row in rows:record(paths[row['id']],'input preflight')
        print('PASS',len(rows),'external identities; no numerical calculation');return
    S=im.S
    for key in ['fasta','gff','targets']:record(paths[key],key)
    seqs={};name=None
    for line in paths['fasta'].open():
        if line.startswith('>'): name=line[1:].split()[0];seqs[name]=[]
        else:seqs[name].append(line.strip().upper())
    seqs={k:''.join(v) for k,v in seqs.items()};lengths={k:len(v) for k,v in seqs.items()}
    coords=np.concatenate([im.enc(c)+np.arange(L//128)*128 for c,L in lengths.items()])
    acgt=np.concatenate([np.isin(np.frombuffer(s[:len(s)//128*128].encode(),np.uint8).reshape(-1,128),[65,67,71,84]).all(1) for s in seqs.values()])
    major=coords//S<=8;del seqs
    tracks=[t for t in read(HERE/'TRACK_INVENTORY.tsv') if t['eligible']=='true'];targets=read(paths['targets'])
    arrays=[];valid=np.ones(len(coords),bool)
    for t in tracks:
        target=targets[int(t['channel_index'])]
        assert t['identifier']==target['identifier'] and t['histone_mark'] in target['description']
        v=im.read_bw(paths['prediction:'+t['channel_index']],lengths);arrays.append(v);valid&=np.isfinite(v)
        print('Read channel',t['channel_index'],flush=True)
    for mark in ['H3K4me3','H3K27me3']:valid&=np.isfinite(im.read_bw(paths['observed:'+mark],lengths))
    use=major&valid&acgt;coords=coords[use];runs=im.make_calls(coords,np.ones(len(coords),bool));bins=np.c_[coords,coords+128]
    assert len(coords)==1346562 and np.diff(runs).sum()==172359936
    genes={}
    for line in paths['gff'].open():
        if line.startswith('#') or not line.strip():continue
        f=line.rstrip().split('\t')
        if f[2]!='gene' or f[0] not in lengths:continue
        start,end=int(f[3])-1,int(f[4]);assert 0<=start<end<=lengths[f[0]] and f[6] in ['+','-']
        genes.setdefault((im.enc(f[0])+start,im.enc(f[0])+end,f[6]),[])
    keys=sorted(genes);body=im.arr([k[:2] for k in keys]);tss=np.asarray([s if strand=='+' else e-1 for s,e,strand in keys]);unique=np.unique(tss)
    promoter=im.arr([[max(s//S*S,t-2000),min(s//S*S+lengths[f'scaffold_{s//S}'],t+2000)] for (s,e,st),t in zip(keys,tss)])
    mid=coords+63.5;j=np.searchsorted(unique,mid)
    proximity=-np.minimum(abs(mid-unique[np.maximum(0,j-1)]),abs(mid-unique[np.minimum(j,len(unique)-1)]))
    membership=im.cover(bins,im.merge(body))/128
    metrics=[]
    for mark,regions,position,reps in [('H3K4me3',promoter,proximity,['SRR1162929','SRR1162930']),('H3K27me3',body,membership,['SRR1162931','SRR1162932'])]:
        ref,_=im.consensus(*[im.peaks(paths['peak:'+rep]) for rep in reps]);ref=ref[im.cover(ref,runs)>0];visible=im.intersection(ref,runs)
        matrix=im.weights(regions,coords);bp=np.asarray(matrix.sum(1)).ravel();keep=bp>=128;matrix=matrix[keep];kept=regions[keep]
        pm,px=im.summaries(matrix,position);labels=im.cover(kept,visible)>=128
        controls={'position_mean':pm,'position_max':px,'annotation_length':np.log1p(bp[keep]),'prevalence':np.zeros(len(labels))}
        for t,full in zip(tracks,arrays):
            if t['histone_mark']!=mark:continue
            values=full[use].astype(np.float64);mean,maximum=im.summaries(matrix,values)
            producing_mean,producing_max,producing_bp=gene_summaries(coords,values,regions,runs)
            np.testing.assert_allclose(mean,producing_mean[keep],rtol=1e-12,atol=1e-12)
            np.testing.assert_array_equal(maximum,producing_max[keep])
            for scoring,score in dict(controls,model_mean=mean,model_max=maximum).items():
                value=im.ap(labels,score);old,*_=pr_curve(labels,score)
                assert abs(value-old)<2e-12 and abs(value-average_precision_score(labels,score))<2e-12
                metrics.append(dict(mark=mark,channel=int(t['channel_index']),group=t['independent_group'],scoring=scoring,
                                    n=len(labels),positive=int(labels.sum()),AP=value,prevalence=float(labels.mean())))
            print('Computed',mark,t['channel_index'],flush=True)
    # Read reference results only after all scientific calculations are complete.
    frame=pd.DataFrame(metrics);reference=pd.read_csv(HERE/'reference/CHANNEL_AP.tsv',sep='\t')
    compared=frame.merge(reference,on=['mark','channel','group','scoring'],suffixes=('_new','_reference'),validate='one_to_one')
    assert len(compared)==len(frame)==len(reference)
    assert np.max(abs(compared.AP_new-compared.AP_reference))<1e-12
    groups=frame.groupby(['mark','group','scoring'],sort=True).AP.mean().reset_index()
    summary=groups.groupby(['mark','scoring']).AP.mean().reset_index()
    expected_summary=pd.read_csv(HERE/'reference/AP_SUMMARY.tsv',sep='\t')
    c=summary.merge(expected_summary,on=['mark','scoring'],validate='one_to_one');assert np.max(abs(c.AP-c['mean']))<1e-12
    out.mkdir(parents=True,exist_ok=False)
    frame.to_csv(out/'CHANNEL_AP.tsv',sep='\t',index=False);groups.to_csv(out/'GROUP_AP.tsv',sep='\t',index=False)
    summary.to_csv(out/'AP_SUMMARY.tsv',sep='\t',index=False)
    (out/'verification.json').write_text(json.dumps({'status':'PASS','inputs_verified':len(verified),'eligible_bins':len(coords),
        'channels':len(tracks),'metric_rows':len(frame),'maximum_reference_difference':float(np.max(abs(compared.AP_new-compared.AP_reference))),
        'scope':'Fresh FASTA/GFF/BigWig/replicate-core reconstruction; producer math and independent AP/sklearn agree; equal source-study groups; no inference'},indent=2)+'\n')
    print(summary.to_string(index=False));print('PASS: independent raw-input primary AP reproduction',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,default=Path('.'))
    p.add_argument('--path-map',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--check-inputs',action='store_true')
    a=p.parse_args();run(a.data_root,a.out,a.path_map,a.check_inputs)
