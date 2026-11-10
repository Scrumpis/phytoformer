"""Verify all six existing fractions via raw order statistics, inclusive boundary ties.

This targeted recheck corrects an ulp issue in the first verifier's interpolation
at repeated ranks. The headline 5% metrics were unchanged; original data untouched.
"""
from reconstruct import *

def main():
    info=json.loads((H/'results/RECONSTRUCTION.json').read_text());lengths=info['population']['lengths']
    allcoords=np.concatenate([enc(c)+np.arange(L//128)*128 for c,L in lengths.items()])
    rr=read(H/'results/ELIGIBLE_RUNS.tsv');runs=arr([[enc(r['scaffold'])+int(r['start']),enc(r['scaffold'])+int(r['end'])] for r in rr])
    use=cover(np.c_[allcoords,allcoords+128],runs)==128;coords=allcoords[use];assert len(coords)==1346562
    refs={}
    for mark,ids,ext in [('H3K4me3',['SRR1162929','SRR1162930'],'narrowPeak'),('H3K27me3',['SRR1162931','SRR1162932'],'broadPeak')]:
        ref,_=consensus(*[peaks(PEAK/f'{mark}.{run}_peaks.{ext}') for run in ids]);refs[mark]=ref[cover(ref,runs)>0]
    rows=[]
    for t in read(H/'TRACK_INVENTORY.tsv'):
        v=read_bw(BW/(t['identifier']+'.pred.bin128.bw'),lengths)[use].astype(np.float64);N=len(v)
        for q in [.1,.5,1,2,5,10]:
            h=(N-1)*(1-q/100);lo=int(np.floor(h));hi=int(np.ceil(h));frac=h-lo
            part=np.partition(v,[lo,hi]);a,b=part[lo],part[hi];raw=b
            ra=((v<a).sum()+((v==a).sum()+1)/2)/N;rb=((v<b).sum()+((v==b).sum()+1)/2)/N
            rankcut=ra+(rb-ra)*frac if frac<.5 else rb-(rb-ra)*(1-frac)
            sel=v>=raw;pred=make_calls(coords,sel)
            rows.append(dict(mark=t['histone_mark'],channel=int(t['channel_index']),group=t['independent_group'],threshold_pct=q,
                raw_cutoff=float(raw),rank_cutoff=float(rankcut),selected_bins=int(sel.sum()),actual_fraction=float(sel.mean()),boundary_tied_bins=int((v==raw).sum()),**match_metrics(pred,refs[t['histone_mark']])))
        print('independent order statistics',t['channel_index'],flush=True)
    table('results/CHANNEL_INTERVALS.tsv',rows)
    print('All threshold order statistics completed')

if __name__=='__main__':main()
