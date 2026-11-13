"""Bounded read-only implementation check, not a new scientific evaluation.

Rebuild annotation regions/labels/position scores from GFF and primary peak calls;
recalculate existing APs from retained regional scores; inspect six regions/output
against primary prediction BigWigs; reaggregate existing continuous correlations.
No inference, mapping, peak calling, thresholds, or new outcome definitions.
"""
from pathlib import Path
from collections import defaultdict,Counter
import csv,json,hashlib,bisect,sys
import numpy as np
import pyBigWig
H=Path(__file__).resolve().parents[1];R=H.parents[1];S=10**9
OLD=R/'audit/fig3c_independent_publication_audit_20261110'
AN=R/'audit/fig3c_annotation_aware_evaluation_20261109'
GW=R/'audit/fig3c_peak_precision_recall_20261108'
BIN=R/'audit/fig3c_genomewide_metadata_matched_20261108'
CAN=R/'manuscript/figure3_canonical_20261112'
GFF=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v2.1.gene.gff3')
FAI=GFF.parent/'Alyrata_384_v1_scaffolds1_15.fa.fai'
PEAK=R/'revalidation/matched_assay_20261028/symmetric_mapq30/controlled'
BW=Path('/mnt/gs21/scratch/john7932/phytoformer_fig3_boundary_corrected_20261025/corrected_full/predictions')
NS={'s':'http://www.w3.org/2000/svg'}
inputs={}
def read(p):
    with Path(p).open() as f:return list(csv.DictReader(f,delimiter='\t'))
def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for x in iter(lambda:f.read(2**20),b''):h.update(x)
    return h.hexdigest()
expected={x['path']:x['sha256'] for x in read(OLD/'INPUT_HASHES.tsv')}
def record(p):
    p=Path(p);v=digest(p)
    if str(p) in expected:assert v==expected[str(p)],str(p)
    inputs[str(p)]=v
    return p
def arr(a):return np.asarray(a,dtype=np.int64).reshape(-1,2)
def coverage(regions,iv):
    # Exact lengths against disjoint intervals, half-open coordinates.
    starts=iv[:,0];ends=iv[:,1];prefix=np.r_[0,np.cumsum(ends-starts)]
    def F(x):
        k=np.searchsorted(ends,x,side='right')
        return prefix[k]+np.where(k<len(iv),np.maximum(0,x-starts[np.minimum(k,len(iv)-1)]),0)
    return F(regions[:,1])-F(regions[:,0])
def merge(iv):
    out=[]
    for a,b in sorted(map(tuple,iv)):
        if out and a<=out[-1][1]:out[-1][1]=max(b,out[-1][1])
        else:out.append([a,b])
    return arr(out)
def intersect(a,b):
    out=[];i=j=0
    while i<len(a) and j<len(b):
        lo=max(a[i,0],b[j,0]);hi=min(a[i,1],b[j,1])
        if lo<hi:out.append([lo,hi])
        if a[i,1]<b[j,1]:i+=1
        else:j+=1
    return merge(out)
def ap(labels,score):
    ix=np.argsort(score,kind='stable')[::-1];s=score[ix];y=labels[ix].astype(int)
    ends=np.r_[np.flatnonzero(s[:-1]!=s[1:]),len(s)-1]
    cum=np.cumsum(y)[ends];increment=np.diff(np.r_[0,cum])
    return float(np.dot(increment,cum/(ends+1))/labels.sum())
def write(name,rows):
    rows=list(rows)
    with (H/'results'/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
lengths={x[0]:int(x[1]) for line in record(FAI).read_text().splitlines() if (x:=line.split())}
genes={};outside=0
for line in record(GFF).open():
    if line.startswith('#'):continue
    f=line.rstrip().split('\t')
    if len(f)<9 or f[2]!='gene':continue
    if f[0] not in lengths:outside+=1;continue
    s,e=int(f[3])-1,int(f[4]);assert 0<=s<e<=lengths[f[0]] and f[6] in ['+','-']
    base=int(f[0].split('_')[1])*S;key=(base+s,base+e,f[6])
    genes.setdefault(key,[]).append(f[8])
keys=sorted(genes);bodies=arr([k[:2] for k in keys]);tss=np.sort(np.asarray([s if st=='+' else e-1 for s,e,st in keys]))
coords=np.load(record(GW/'inputs/coords.npy'));runs=np.load(record(GW/'inputs/runs.npy'));assert len(coords)==1346562
bins=np.c_[coords,coords+128];bodyunion=merge(bodies)
mid=coords+63.5;which=np.searchsorted(tss,mid)
proximity=-np.minimum(abs(mid-tss[np.maximum(0,which-1)]),abs(mid-tss[np.minimum(len(tss)-1,which)]))
membership=coverage(bins,bodyunion)/128
inventory=read(record(OLD/'TRACK_INVENTORY.tsv'));result=[];numeric=[];lengthfindings=[];sample_count=0
canonical={x['mark']:x for x in read(record(CAN/'source_data/VERIFIED_PRIMARY_METRICS.tsv'))}
for mark,pos,runs2,ext in [('H3K4me3',proximity,['SRR1162929','SRR1162930'],'narrowPeak'),('H3K27me3',membership,['SRR1162931','SRR1162932'],'broadPeak')]:
    reps=[]
    for run in runs2:
        p=record(PEAK/f'{mark}.{run}_peaks.{ext}');record(p.with_suffix('.xls'))
        aa=[]
        for line in p.open():
            if line.startswith('#') or not line.strip():continue
            c,s,e,*_=line.split();base=int(c.split('_')[1])*S;aa.append([base+int(s),base+int(e)])
        reps.append(arr(sorted(aa)))
    a,b=reps;ends=b[:,1];starts=b[:,0];pairs=[];used=set()
    for i,(s,e) in enumerate(a):
        hits=[]
        for j in range(np.searchsorted(ends,s,side='right'),np.searchsorted(starts,e,side='left')):
            ov=min(e,b[j,1])-max(s,b[j,0])
            if 2*ov>=e-s and 2*ov>=b[j,1]-b[j,0]:hits.append(j)
        assert len(hits)<=1,'Ambiguous pair needs matching algorithm'
        if hits:
            j=hits[0];assert j not in used;used.add(j);pairs.append([max(s,b[j,0]),min(e,b[j,1])])
    cores=arr(pairs);cores=cores[coverage(cores,runs)>0]
    np.testing.assert_array_equal(cores,np.load(record(GW/'inputs/references'/f'{mark}.mapq30_controlled_cores.npy')))
    visible=intersect(cores,runs)
    if mark=='H3K4me3':
        regs=arr([[max(s//S*S,(s if st=='+' else e-1)-2000),min(s//S*S+lengths[f'scaffold_{s//S}'],(s if st=='+' else e-1)+2000)] for s,e,st in keys])
    else:regs=bodies.copy()
    bp=coverage(regs,runs);keep=bp>=128;regs=regs[keep];bp=bp[keep]
    positive_bp=coverage(regs,visible);y=positive_bp>=128
    z=np.load(record(OLD/'results'/f'{mark}_INDEPENDENT_SCORES.npz'))
    np.testing.assert_array_equal(regs,z['regions']);np.testing.assert_array_equal(y,z['y']);np.testing.assert_array_equal(bp,z['eligible_bp'])
    pmean=[];pmax=[];region_weights=[]
    for s,e in regs:
        lo=np.searchsorted(coords,s-127);hi=np.searchsorted(coords,e);ww=np.minimum(e,coords[lo:hi]+128)-np.maximum(s,coords[lo:hi])
        region_weights.append((lo,hi,ww));pmean.append(float(np.dot(pos[lo:hi],ww)/ww.sum()));pmax.append(float(pos[lo:hi].max()))
    np.testing.assert_allclose(pmean,z['position_mean'],rtol=0,atol=1e-9);np.testing.assert_array_equal(pmax,z['position_max'])
    groups=defaultdict(list);selected='position_mean' if mark=='H3K4me3' else 'position_max'
    for ii,ch in enumerate(z['channels']):
        value=ap(y,z['model_mean'][ii]);groups[str(z['groups'][ii])].append(value)
        tr=next(t for t in inventory if int(t['channel_index'])==ch);path=record(BW/(tr['identifier']+'.pred.bin128.bw'))
        bw=pyBigWig.open(str(path))
        for k in np.linspace(0,len(y)-1,6,dtype=int):
            s,e=regs[k];lo,hi,w=region_weights[k];cs=coords[lo:hi];chrom=f'scaffold_{s//S}';base=s//S*S
            data={base+bs:v for bs,be,v in bw.intervals(chrom,int(cs[0]-base),int(cs[-1]-base+128)) if be-bs==128}
            vals=np.asarray([data[int(q)] for q in cs]);fresh=float(np.dot(vals,w)/w.sum())
            assert abs(fresh-z['model_mean'][ii,k])<1e-10,(mark,int(ch),k,fresh,z['model_mean'][ii,k]);sample_count+=1
        bw.close()
        result.append(dict(mark=mark,channel=int(ch),group=str(z['groups'][ii]),AP=value))
    model=float(np.mean([np.mean(v) for v in groups.values()]));control=ap(y,z[selected]);preval=float(y.mean())
    for name,v,col in [('model_AP',model,'model_AP'),('control_AP',control,'control_AP'),('prevalence',preval,'prevalence')]:
        expectedv=float(canonical[mark][col]);assert abs(v-expectedv)<2e-12
        numeric.append(dict(mark=mark,metric=name,verified=v,frozen=expectedv,absolute_difference=abs(v-expectedv),display=f'{v:.3f}',status='PASS'))
    frac=positive_bp[y]/bp[y];length=np.diff(regs,axis=1).ravel()
    lengthfindings.append(dict(mark=mark,n=len(y),positive=int(y.sum()),groups=len(groups),model_AP=model,control_AP=control,prevalence=preval,
        model_group_min=min(np.mean(v) for v in groups.values()),model_group_max=max(np.mean(v) for v in groups.values()),
        positive_full_length_median=float(np.median(length[y])),negative_full_length_median=float(np.median(length[~y])),
        minimum_positive_eligible_fraction=float(frac.min()),median_positive_eligible_fraction=float(np.median(frac)),positive_under10percent=int((frac<.1).sum()),
        retained_concordant_cores=len(cores),position_max_below1=int((z['position_max']<1).sum()),partial_regions=int((bp<length).sum())))
write('CHANNEL_AP.tsv',result);write('METRIC_CHECK.tsv',numeric);write('REGIONAL_LABEL_DIAGNOSTICS.tsv',lengthfindings)
# Existing continuous diagnostics: verify macro aggregation, not fresh binwise evaluation.
continuous=[]
raw=read(record(AN/'results/BIN_BY_TRACK.tsv'));summ=read(record(AN/'results/BIN_SUMMARY.tsv'))
for mark,region in [('H3K4me3','tss_pm2kb'),('H3K27me3','gene_body')]:
    for metric in ['signal_Pearson','signal_Spearman']:
        by=defaultdict(list)
        for row in raw:
            if row['mark']==mark and row['region']==region and row['method']=='phytoformer':by[row['independent_group']].append(float(row[metric]))
        value=float(np.mean([np.mean(v) for v in by.values()]))
        saved=next(float(x['mean']) for x in summ if x['mark']==mark and x['region']==region and x['method']=='phytoformer' and x['metric']==metric)
        assert abs(value-saved)<1e-12
        continuous.append(dict(mark=mark,region=region,metric=metric,value=value,groups=len(by),verification='Existing per-track values reaggregated; no signal-array recomputation'))
write('EXISTING_CONTINUOUS_RESULTS.tsv',continuous)
# Actual frozen rendering: endpoint metadata/display text match recomputed values.
import xml.etree.ElementTree as E
root=E.parse(record(CAN/'Fig3c.svg')).getroot()
for row in numeric:
    key={'model_AP':'model','control_AP':'control','prevalence':'random'}[row['metric']]
    node=root.find(f'.//*[@id="{row["mark"]}_{key}"]')
    assert abs(float(node.get('data-value'))-row['verified'])<2e-12
    label=root.find(f'.//*[@id="{row["mark"]}_{key}_value"]');assert row['display'] in label.text
for mark,text in [('H3K4me3','TSS ±2 kb'),('H3K27me3','Gene body')]:assert root.find(f'.//*[@id="{mark}_region_label"]').text==text
write('INPUT_IDENTITIES.tsv',[dict(path=k,sha256=v) for k,v in inputs.items()])
(H/'results/CHECK.json').write_text(json.dumps(dict(status='PASS',scope='Existing definitions/results only; no new genomewide evaluation',genes=len(keys),annotation_outside_reference=outside,
    primary_bigwig_region_mean_checks=sample_count,numerical_tolerance=2e-12,region_mean_sample_tolerance=1e-10,figure_values='PASS',
    label_construction='PASS all regions freshly reconstructed from GFF/replicate peak calls/retained eligible mask',continuous='Existing correlations reaggregated, not recomputed from raw reads',software=dict(python=sys.version,numpy=np.__version__,pyBigWig=pyBigWig.__version__)),indent=2)+'\n')
print('PASS all primary regions/labels/position scores;49output APs;294regional means from primary BigWigs;6figure values;4existing continuous summaries')
