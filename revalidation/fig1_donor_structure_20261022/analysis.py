#!/usr/bin/env python3
"""Descriptive donor specificity using frozen Fig1 matrices; never runs models.

Only one genomic null exists: subsampling intervals describe candidate-set
sensitivity, NOT genomic uncertainty or empirical significance.
"""
from pathlib import Path
import argparse, hashlib, importlib.util, json, platform, subprocess, sys
import numpy as np
import pandas as pd
from scipy.stats import pearsonr

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
FROZEN=ROOT/'manuscript/figure1_canonical_20261004'
ZERO=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826')
ORDER=['Active histone','H2A.Z','Accessibility','Repressive histone','CAGE','Total H3']
DONORS=['Active histone','H2A.Z','H3.3','Accessibility','Repressive histone','CAGE','Chromatin regulators','Architectural','Transcription machinery','RNA processing','Other protein ChIP','Unclassified ChIP']
HMAP={'Active-associated histone PTM':'Active histone','Repressive-associated histone PTM':'Repressive histone','Accessibility':'Accessibility','Transcription / CAGE':'CAGE','Chromatin remodeler / epigenetic regulator':'Chromatin regulators','Architectural / cohesin':'Architectural','RNA polymerase / transcription machinery':'Transcription machinery','RNA-binding / splicing':'RNA processing','TF / cofactor':'Other protein ChIP','Other / unclassified':'Unclassified ChIP'}
PMAP={'Active-associated histone marks':'Active histone','H2A.Z':'H2A.Z','Accessibility':'Accessibility','Repressive-associated histone marks':'Repressive histone','Transcription':'CAGE','Total H3 / nucleosome occupancy':'Total H3'}

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(8<<20),b''): h.update(b)
    return h.hexdigest()

def matrix_from_pairs(t,nh,np_):
    if len(t)!=nh*np_ or t[['pred_idx','targ_idx']].duplicated().any(): raise ValueError('Missing/duplicate matrix cells')
    i=t.pred_idx.to_numpy(); j=t.targ_idx.to_numpy()
    if set(i)!=set(range(nh)) or set(j)!=set(range(np_)): raise ValueError('Matrix indices do not match metadata')
    m=np.full((nh,np_),np.nan); m[i,j]=t.pearson
    if not np.isfinite(m).all(): raise ValueError('Undefined correlations')
    return m

def check_metadata(meta,audit):
    for k,v in [('index','index'),('identifier','identifier'),('description','raw_description')]:
        if not np.array_equal(meta[k].to_numpy(),audit[v].to_numpy()): raise ValueError('Metadata identity/order mismatch: '+k)

def class_maxima(m,groups): return np.column_stack([m[ix].max(0) for ix in groups.values()])

def balanced_draw(obs,null,groups,k,rng):
    if any(len(v)<k for v in groups.values()): raise ValueError('Insufficient candidates')
    sampled={c:rng.choice(ix,k,replace=False) for c,ix in groups.items()}
    return class_maxima(obs,sampled),class_maxima(null,sampled)

def pearson(x,y): return float(pearsonr(np.asarray(x,dtype=float),np.asarray(y,dtype=float)).statistic)

def save(t,out,name): t.to_csv(out/(name+'.tsv'),sep='\t',index=False)

def annotations(h,p,ha,pa):
    check_metadata(h,ha); check_metadata(p,pa)
    h=h.copy();p=p.copy()
    h['fine_category']=ha.biological_category
    h['exact_target']=ha.parsed_target
    h['class']=ha.biological_category.map(HMAP)
    h.loc[ha.parsed_target.eq('H2AFZ'),'class']='H2A.Z'
    h.loc[ha.parsed_target.eq('H3F3A'),'class']='H3.3'
    if h['class'].isna().any(): raise ValueError('Unmapped human category')
    h['technology']=ha.assay_technology
    h['biosample']=h.description.str.split(':',n=2).str[-1]
    h.loc[h.technology.ne('CHIP'),'biosample']=h.description.str.split(':',n=1).str[-1]
    h['annotation_caution']=ha.notes
    h.loc[h['class'].eq('Other protein ChIP'),'annotation_caution']='Residual protein ChIP after conservative allow-lists; not independently verified TF binding'
    h.loc[h['class'].eq('Unclassified ChIP'),'annotation_caution']='Unknown target or histone mark outside active/repressive allow-lists; retained separately'
    p['class']=pa.proposed_biological_category.map(PMAP)
    p['exact_target']=pa.parsed_target_mark
    p['technology']=pa.assay_technology
    if p['class'].isna().any(): raise ValueError('Unmapped plant category')
    return h,p

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--draws',type=int,default=1000)
    args=ap.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    src=FROZEN/'source_data';manifest=json.loads((src/'figure1_source_manifest.json').read_text())
    plantpath=Path(manifest['canonical_dataset_files']['targets.txt']['path'])
    hp=ROOT/'preprocess/targets_human.txt';ha=ROOT/'audit/fig1c/human_track_category_audit.tsv';pa=ROOT/'audit/fig1c/plant_track_category_audit.tsv'
    h,p=annotations(pd.read_csv(hp,sep='\t'),pd.read_csv(plantpath,sep='\t'),pd.read_csv(ha,sep='\t'),pd.read_csv(pa,sep='\t'))
    obs=matrix_from_pairs(pd.read_csv(src/'fig1_pairwise_metrics.tsv',sep='\t'),len(h),len(p))
    null=matrix_from_pairs(pd.read_csv(src/'fig1_shuffled_pairwise_metrics.tsv',sep='\t'),len(h),len(p))
    canonical_matrix=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/fig1_pearson_matrix.npy')
    stored=np.load(canonical_matrix); storednull=np.load(ROOT/'publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy')
    assert np.allclose(obs,stored,rtol=0,atol=5e-16)
    assert np.allclose(null,storednull,rtol=0,atol=5e-16)
    assert sha(plantpath)==manifest['canonical_dataset_files']['targets.txt']['sha256']
    win=obs.argmax(0); nwin=null.argmax(0); best=obs.max(0)
    w=pd.read_csv(src/'fig1_best_matches_by_plant_category.tsv',sep='\t')
    ns=pd.read_csv(src/'fig1_shuffled_best_matches.tsv',sep='\t')
    assert np.array_equal(w.human_pred_index,win)
    assert np.array_equal(w.plant_identifier,p.identifier)
    assert np.array_equal(ns.plant_identifier,p.identifier)
    assert np.allclose(w.best_pearson,best,atol=5e-16,rtol=0)
    assert np.allclose(ns.shuffled_best_pearson,null.max(0),atol=5e-16,rtol=0)
    save(h,out,'human_annotations');save(p,out,'plant_annotations')
    save(h.groupby(['technology','exact_target','class','fine_category'],dropna=False).size().reset_index(name='outputs'),out,'exact_assay_mapping')
    counts=pd.DataFrame({'class':DONORS,'human_outputs':[sum(h['class']==c) for c in DONORS]})
    save(counts,out,'human_class_counts'); save(p.groupby('class').size().reindex(ORDER).reset_index(name='plant_targets'),out,'plant_class_counts')
    # Independently check exact saved prediction/target data and 48 deterministic
    # real-data pairs (winners, nonwinners, and each donor class) using scipy.
    pred=np.load(ZERO/'human_test_predictions.float32.npy',mmap_mode='r')
    arc=Path(manifest['canonical_dataset_files']['canonical_target_archive']['path'])
    assert sha(arc)==manifest['canonical_dataset_files']['canonical_target_archive']['sha256']
    with np.load(arc) as z: target=z['targets']
    assert pred.shape==(46,896,5313) and target.shape==(46,896,176)
    rng=np.random.default_rng(20260903);perm=rng.permutation(46)
    while np.any(perm==np.arange(46)): perm=rng.permutation(46)
    checks=[]
    pairs=[(int(win[j]),j) for j in range(0,176,8)]
    pairs += [(int(h.index[h['class']==c][0]),int(j)) for c,j in zip(DONORS,range(12))]
    pairs += [(int(i),int(j)) for i,j in zip(np.random.default_rng(71).integers(5313,size=14),np.random.default_rng(72).integers(176,size=14))]
    for i,j in pairs:
        ro=pearson(pred[:,:,i].ravel(),target[:,:,j].ravel());rn=pearson(pred[:,:,i].ravel(),target[perm,:,j].ravel())
        checks.append(dict(human_index=i,plant_index=j,observed_error=abs(ro-obs[i,j]),null_error=abs(rn-null[i,j])))
    save(pd.DataFrame(checks),out,'independent_correlation_checks')
    assert max(x['observed_error'] for x in checks)<5e-13
    assert max(x['null_error'] for x in checks)<5e-13
    # Historical omnibus replay: preserve bootstrap RNG consumption exactly.
    eligible=p['class'].ne('Total H3').to_numpy();labels=p['class'].to_numpy()[eligible]; y=best[eligible]
    rng=np.random.default_rng(20260904)
    for c in ORDER[:5]:
        n=sum(labels==c)
        for start in range(0,50000,2000): rng.integers(0,n,(min(2000,50000-start),n))
    def statistic(l): return sum(sum(l==c)*(np.median(y[l==c])-np.median(y))**2 for c in ORDER[:5])
    t=statistic(labels);ge=sum(statistic(rng.permutation(labels))>=t for _ in range(100000))
    reproduction={'pair_count':obs.size,'all_pair_median':float(np.median(obs)),'best_median':float(np.median(best)),'null_best_median':float(np.median(null.max(0))), 'plant_class_best_medians':{c:float(np.median(best[p['class']==c])) for c in ORDER},'category_T':float(t),'category_permutations':100000,'category_exceedances':int(ge),'category_p':(ge+1)/100001,'different_technology_all176':int(sum(p.technology.to_numpy()!=h.technology.to_numpy()[win])),'same_regulatory_class_175':int(sum(p['class'].to_numpy()[eligible]==h['class'].to_numpy()[win][eligible]))}
    assert ge==4 and reproduction['different_technology_all176']==71 and reproduction['same_regulatory_class_175']==30
    (out/'reproduction.json').write_text(json.dumps(reproduction,indent=2)+'\n')
    groups={c:np.flatnonzero(h['class'].to_numpy()==c) for c in DONORS}
    om=class_maxima(obs,groups);nm=class_maxima(null,groups)
    cells=[];targetrows=[]
    for j,pr in p.iterrows():
        for k,c in enumerate(DONORS): targetrows.append(dict(plant_index=j,plant_identifier=pr.identifier,plant_class=pr['class'],human_class=c,outputs=len(groups[c]),observed=om[j,k],shuffled=nm[j,k],delta=om[j,k]-nm[j,k]))
    save(pd.DataFrame(targetrows),out,'per_target_donor_class')
    for pc in ORDER:
        ix=p['class'].eq(pc).to_numpy()
        for k,c in enumerate(DONORS):
            d=om[ix,k]-nm[ix,k]
            cells.append(dict(plant_class=pc,human_class=c,plant_n=int(sum(ix)),human_n=len(groups[c]),observed_median=np.median(om[ix,k]),shuffled_median=np.median(nm[ix,k]),paired_delta_median=np.median(d),positive_target_fraction=np.mean(d>0),target_delta_q25=np.quantile(d,.25),target_delta_q75=np.quantile(d,.75),empirical_p=np.nan,adjusted_p=np.nan,reason='one genomic null realization; descriptive only'))
    save(pd.DataFrame(cells),out,'transfer_matrices')
    # Winner and top-k tables retain same track/null identities, no uniform chance model.
    winners=p[['index','identifier','class','exact_target','technology']].copy()
    for tag,idx,m in [('observed',win,obs),('shuffled',nwin,null)]:
        winners[tag+'_human_index']=idx;winners[tag+'_human_identifier']=h.identifier.to_numpy()[idx]
        winners[tag+'_human_class']=h['class'].to_numpy()[idx];winners[tag+'_human_target']=h.exact_target.to_numpy()[idx]
        winners[tag+'_r']=m.max(0)
    save(winners,out,'winner_assignments')
    composition=[]
    for tag,m in [('observed',obs),('shuffled',null)]:
        ranked=np.argsort(-m,axis=0,kind='stable')
        for top in [1,5,10,50]:
            for pc in ORDER:
                ix=p['class'].eq(pc).to_numpy();don=h['class'].to_numpy()[ranked[:top,ix]].ravel()
                for c in DONORS: composition.append(dict(source=tag,top_k=top,plant_class=pc,human_class=c,count=int(sum(don==c)),fraction=np.mean(don==c)))
    save(pd.DataFrame(composition),out,'topk_composition')
    infl=h[['index','identifier','description','class','exact_target','biosample']].copy()
    infl['observed_wins']=np.bincount(win,minlength=len(h));infl['shuffled_wins']=np.bincount(nwin,minlength=len(h))
    save(infl.sort_values('observed_wins',ascending=False),out,'individual_donor_influence')
    # Balanced candidate-set draws use exactly the same sampled indices for
    # observed and shuffled data. Shared draws across targets retain dependence.
    balanced=[];contrast=[];correspond=[];targetbal=[]
    availability=float(np.mean([len(groups[c])/len(h) for c in p.loc[eligible,'class']]))
    correspondence={'availability_weighted_same_class_expectation':availability,'observed_same_class_fraction':float(np.mean(p['class'].to_numpy()[eligible]==h['class'].to_numpy()[win][eligible])),'shuffled_same_class_fraction':float(np.mean(p['class'].to_numpy()[eligible]==h['class'].to_numpy()[nwin][eligible])),'note':'Availability fraction is descriptive, not a selection-aware null. One shuffled winner table is selection-aware but has no empirical P.'}
    for K in [1,10,16,45,64]:
        g={c:ix for c,ix in groups.items() if len(ix)>=K};cols=list(g); nc=len(g)
        rng=np.random.default_rng(20261022+K)
        oo=np.empty((args.draws,len(p),nc));nn=np.empty_like(oo)
        for b in range(args.draws): oo[b],nn[b]=balanced_draw(obs,null,g,K,rng)
        for k,c in enumerate(cols):
            for j in range(len(p)): targetbal.append(dict(K=K,plant_index=j,plant_class=p.iloc[j]['class'],human_class=c,observed_mean=oo[:,j,k].mean(),shuffled_mean=nn[:,j,k].mean(),paired_delta_mean=(oo[:,j,k]-nn[:,j,k]).mean()))
        for pc in ORDER:
            ix=p['class'].eq(pc).to_numpy();ov=np.median(oo[:,ix,:],axis=1);nv=np.median(nn[:,ix,:],axis=1);dv=np.median((oo-nn)[:,ix,:],axis=1)
            for k,c in enumerate(cols):
                row=dict(K=K,plant_class=pc,human_class=c,draws=args.draws,excluded_classes=';'.join(set(DONORS)-set(cols)))
                for tag,arr in [('observed',ov),('shuffled',nv),('delta',dv)]:
                    row[tag+'_mean']=arr[:,k].mean();row[tag+'_q025']=np.quantile(arr[:,k],.025);row[tag+'_q975']=np.quantile(arr[:,k],.975)
                balanced.append(row)
            for a in range(nc):
                for b in range(a+1,nc):
                    d=dv[:,a]-dv[:,b]
                    contrast.append(dict(K=K,plant_class=pc,donor_a=cols[a],donor_b=cols[b],mean_delta_difference=d.mean(),q025=np.quantile(d,.025),q975=np.quantile(d,.975),fraction_draws_a_greater=np.mean(d>0),meaning='Candidate subsampling stability only; not empirical P or genomic confidence interval'))
        keep=eligible & np.isin(p['class'].to_numpy(),cols)
        for tag,arr in [('observed',oo),('shuffled',nn)]:
            wins=np.asarray(cols)[arr.argmax(2)]
            fr=np.mean(wins[:,keep]==p['class'].to_numpy()[keep],axis=1)
            correspond.append(dict(K=K,source=tag,eligible_targets=int(sum(keep)),donor_classes=nc,mean_same_class_fraction=fr.mean(),q025=np.quantile(fr,.025),q975=np.quantile(fr,.975),excluded_target_classes=';'.join(c for c in ORDER[:5] if c not in cols)))
        if K==16: np.savez_compressed(out/'balanced_K16_draws.npz',observed=oo,shuffled=nn,classes=np.array(cols))
    save(pd.DataFrame(balanced),out,'balanced_transfer');save(pd.DataFrame(contrast),out,'balanced_pairwise_contrasts');save(pd.DataFrame(correspond),out,'balanced_correspondence');save(pd.DataFrame(targetbal),out,'balanced_per_target')
    (out/'correspondence.json').write_text(json.dumps(correspondence,indent=2)+'\n')
    # Shared-profile summary: donor relationships and additive decomposition are
    # descriptive, weighted by plant target count; no track independence claim.
    d=om-nm;save(pd.DataFrame(d,columns=DONORS).corr(method='spearman').rename_axis('human_class').reset_index(),out,'donor_profile_similarity')
    cell=np.array([[np.mean(d[p['class'].eq(c)],axis=0)[k] for k in range(len(DONORS))] for c in ORDER[:5]])
    wt=np.array([sum(p['class']==c) for c in ORDER[:5]])[:,None];grand=np.sum(cell*wt)/(wt.sum()*cell.shape[1])
    row=cell.mean(1,keepdims=True);col=np.sum(cell*wt,axis=0,keepdims=True)/wt.sum()
    total=np.sum(wt*(cell-grand)**2)
    decomposition={'plant_class_fraction':float(np.sum(wt*(row-grand)**2)*cell.shape[1]/total),'donor_class_fraction':float(np.sum(wt)*np.sum((col-grand)**2)/total),'interaction_fraction':float(np.sum(wt*(cell-row-col+grand)**2)/total),'meaning':'Weighted descriptive decomposition of unbalanced mean paired-delta cell matrix; not inference or causal variance partition'}
    (out/'descriptive_decomposition.json').write_text(json.dumps(decomposition,indent=2)+'\n')
    files=[src/'fig1_pairwise_metrics.tsv',src/'fig1_shuffled_pairwise_metrics.tsv',src/'fig1_best_matches_by_plant_category.tsv',src/'fig1_shuffled_best_matches.tsv',src/'figure1_source_manifest.json',hp,plantpath,ha,pa,canonical_matrix,ROOT/'publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy',arc,ZERO/'human_test_predictions.float32.npy',HERE/'analysis.py',HERE/'test_analysis.py']
    provenance={'inputs':{str(f):{'sha256':sha(f),'bytes':f.stat().st_size} for f in files},'seed':20261022,'draws':args.draws,'K':[1,10,16,45,64],'primary_K':16,'genomic_nulls':1,'null_seed':20260903,'null_permutation':perm.tolist(),'python':sys.version,'numpy':np.__version__,'pandas':pd.__version__,'platform':platform.platform(),'command':sys.argv,'git_branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'new_inference':False,'independent_pairs_checked':len(checks)}
    (out/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print(json.dumps(reproduction,indent=2),flush=True)

if __name__=='__main__': main()
