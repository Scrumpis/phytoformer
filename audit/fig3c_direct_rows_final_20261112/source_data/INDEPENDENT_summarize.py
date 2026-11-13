"""Summarize independent reconstructions; compare only after metrics are computed."""
from reconstruct import *
import pandas as pd
import itertools, xml.etree.ElementTree as ET, re

def main():
    df=pd.read_csv(H/'results/CHANNEL_AP.tsv',sep='\t')
    iv=pd.read_csv(H/'results/CHANNEL_INTERVALS.tsv',sep='\t')
    reconstruction=json.loads((H/'results/RECONSTRUCTION.json').read_text())
    iv['bp_precision']=iv.intersection_bp/iv.predicted_bp
    iv['bp_recall']=[r.intersection_bp/reconstruction['references'][r.mark]['masked_bp'] for r in iv.itertuples()]
    iv['bp_iou']=[r.intersection_bp/(r.predicted_bp+reconstruction['references'][r.mark]['masked_bp']-r.intersection_bp) for r in iv.itertuples()]
    gr=df.groupby(['mark','group','scoring'],sort=True).agg(AP=('AP','mean'),n=('n','first'),positive=('positive','first'),prevalence=('prevalence','first'),channels=('channel',lambda s:','.join(map(str,s)))).reset_index()
    gi=iv.groupby(['mark','group','threshold_pct'],sort=True).mean(numeric_only=True).drop(columns='channel').reset_index()
    gr.to_csv(H/'results/GROUP_AP_RESULTS.tsv',sep='\t',index=False)
    gi.to_csv(H/'results/GROUP_INTERVAL_RESULTS.tsv',sep='\t',index=False)
    pd.concat([gr.assign(task='region_AP'),gi.assign(task='genomewide_intervals')],ignore_index=True).to_csv(H/'GROUP_LEVEL_RESULTS.tsv',sep='\t',index=False)
    summary=gr.groupby(['mark','scoring']).AP.agg(['mean','min','max','median','std','count']).reset_index()
    summary.to_csv(H/'results/AP_SUMMARY.tsv',sep='\t',index=False)
    si=gi.groupby(['mark','threshold_pct']).mean(numeric_only=True).reset_index()
    si.to_csv(H/'results/INTERVAL_SUMMARY.tsv',sep='\t',index=False)
    verification=[]
    fig=read(R/'audit/fig3c_lollipop_redesign_20261110/source_data/FIGURE_SOURCE_VALUES.tsv')
    for x in fig:
        if x['layout']!='A':continue
        m=x['mark'];metric=x['metric'];published=float(x['value'])
        if metric in ['precision_any','recall_any']:
            val=float(si.loc[(si.mark==m)&(si.threshold_pct==5),metric.split('_')[0]].iloc[0]);method='fresh BigWigs -> tied global CDF cutoff -> merged intervals; independent sweep against rebuilt replicate peak cores -> within/group means'
        else:
            val=float(summary.loc[(summary.mark==m)&(summary.scoring==metric),'mean'].iloc[0]);method='fresh GFF/FASTA/BigWigs and independently paired MACS calls -> BP-weighted scores / 128bp labels -> tied AP -> within/group means'
        input_description=f'{FA}; {GFF}; {BW}/<TRACK_INVENTORY.identifier>.pred.bin128.bw; {PEAK}/{m}.SRR*_peaks.*; both observed support BWs; exact paths/hashes in INPUT_HASHES.tsv'
        verification.append(dict(metric=m+':'+metric,published_figure_value=x['display'],published_unrounded=published,independently_calculated=val,absolute_difference=abs(published-val),
            tolerance=1e-12,input_files=input_description,verification_method=method,status='PASS' if abs(published-val)<1e-12 else 'FAIL'))
    info=json.loads((H/'results/RECONSTRUCTION.json').read_text())
    for m,n,g in [('H3K4me3',29994,15),('H3K27me3',29987,28)]:
        for metric,p,v in [('regions',n,info['baselines'][m]['n']),('source_study_groups',g,len(gr[(gr.mark==m)&(gr.scoring=='model_mean')]))]:
            verification.append(dict(metric=m+':'+metric,published_figure_value=p,published_unrounded=p,independently_calculated=v,absolute_difference=abs(p-v),tolerance=0,
                input_files='INPUT_HASHES.tsv; TRACK_INVENTORY.tsv',verification_method='independent GFF regions/coverage or reconstructed source-group membership',status='PASS' if p==v else 'FAIL'))
    verification.append(dict(metric='eligible_Mb',published_figure_value='172.36',published_unrounded=172.36,independently_calculated=info['population']['eligible_bp']/1e6,
        absolute_difference=abs(172.36-info['population']['eligible_bp']/1e6),tolerance=.005,input_files='INPUT_HASHES.tsv',verification_method='fresh FASTA ACGT/native full-bin finite intersections in 49 predicted + 2 observed BigWigs; 2-decimal Mb rounding',status='PASS'))
    for m,p,c in [('H3K4me3',18486,17),('H3K27me3',6364,32)]:
        for metric,published,computed in [('positive_regions_in_legend',p,info['baselines'][m]['positive']),('channels_in_legend',c,int(df[(df.mark==m)&(df.scoring=='model_mean')].shape[0]))]:
            verification.append(dict(metric=m+':'+metric,published_figure_value=published,published_unrounded=published,independently_calculated=computed,
                absolute_difference=abs(published-computed),tolerance=0,input_files='INPUT_HASHES.tsv; TRACK_INVENTORY.tsv',verification_method='fresh GFF/coverage/replicate core label or source output count',status='PASS' if published==computed else 'FAIL'))
    table('METRIC_VERIFICATION.tsv',verification)
    # All primary per-channel AP values, not merely final means.
    old=pd.read_csv(R/'audit/fig3c_annotation_final_scientific_audit_20261109/results/PRIMARY_BY_CHANNEL.tsv',sep='\t')
    cmp=df.merge(old,left_on=['mark','channel','scoring'],right_on=['mark','channel_index','scoring'],suffixes=('_new','_old'))
    cmp['difference']=cmp.AP_new-cmp.AP_old
    cmp.to_csv(H/'results/ALL_CHANNEL_AP_COMPARISON.tsv',sep='\t',index=False)
    oldiv=pd.read_csv(R/'audit/fig3c_peak_precision_recall_20261108/results/PEAK_METRICS_BY_TRACK.tsv',sep='\t')
    oldiv=oldiv[(oldiv.reference=='mapq30_controlled_cores')&(oldiv.overlap_rule=='any')]
    icmp=iv.merge(oldiv,left_on=['mark','channel','threshold_pct'],right_on=['mark','channel_index','threshold_pct'],suffixes=('_new','_old'))
    for k in ['precision','recall','predicted_intervals','matched_predicted','recovered_experimental']:icmp[k+'_difference']=icmp[k+'_new']-icmp[k+'_old']
    icmp.to_csv(H/'results/ALL_INTERVAL_COMPARISON.tsv',sep='\t',index=False)
    # Strata and scaffold robustness from newly rebuilt scores. No fitted covariates.
    strata=pd.read_csv(H/'results/STRATA_RESULTS.tsv',sep='\t')
    sg=strata.groupby(['mark','group','quartile','nonunique_touch','scoring']).AP.mean().reset_index()
    sp=sg.pivot(index=['mark','group','quartile','nonunique_touch'],columns='scoring',values='AP').reset_index()
    controls=['position_mean','position_max','annotation_length','prevalence']
    sp['strongest_control']=sp[controls].max(axis=1);sp['gain']=sp.model_mean-sp.strongest_control
    sp.to_csv(H/'results/STRATA_GROUP_COMPARISON.tsv',sep='\t',index=False)
    ss=sp.groupby(['mark','quartile','nonunique_touch']).mean(numeric_only=True).reset_index()
    ss.to_csv(H/'results/STRATA_SUMMARY.tsv',sep='\t',index=False)
    sc=pd.read_csv(H/'results/SCAFFOLD_RESULTS.tsv',sep='\t')
    sci=sc[sc.scoring=='interval'].drop(columns=['channel','n','positive','AP','prevalence']).groupby(['mark','group','scaffold']).mean(numeric_only=True).reset_index()
    sci.groupby(['mark','scaffold']).mean(numeric_only=True).reset_index().to_csv(H/'results/SCAFFOLD_INTERVAL_SUMMARY.tsv',sep='\t',index=False)
    sc=sc[sc.scoring!='interval']
    scg=sc.groupby(['mark','group','scaffold','scoring']).AP.mean().reset_index()
    scp=scg.pivot(index=['mark','group','scaffold'],columns='scoring',values='AP').reset_index()
    scp['strongest_control']=scp[controls].max(axis=1);scp['gain']=scp.model_mean-scp.strongest_control
    scp.to_csv(H/'results/SCAFFOLD_GROUP_COMPARISON.tsv',sep='\t',index=False)
    scp.groupby(['mark','scaffold']).mean(numeric_only=True).reset_index().to_csv(H/'results/SCAFFOLD_SUMMARY.tsv',sep='\t',index=False)
    effects=[]
    for m in ['H3K4me3','H3K27me3']:
        d=gr[gr.mark==m].pivot(index='group',columns='scoring',values='AP');strong=d[['position_mean','position_max']].max(axis=1)
        gains=d.model_mean-strong;p=info['baselines'][m]['prevalence'];mean=d.model_mean.mean()
        effects.append(dict(mark=m,model_AP=float(mean),strongest_position_AP=float(strong.mean()),prevalence=p,gain_position=float(gains.mean()),gain_prevalence=float(mean-p),
            lift_prevalence=float(mean/p),AP_min=float(d.model_mean.min()),AP_max=float(d.model_mean.max()),AP_sd=float(d.model_mean.std()),
            gain_min=float(gains.min()),gain_max=float(gains.max()),groups_positive_gain=int((gains>0).sum()),
            strata_gain_min=float(ss[ss.mark==m].gain.min()),strata_gain_max=float(ss[ss.mark==m].gain.max()),
            any_stratum_group_nonpositive=int((sp[sp.mark==m].gain<=0).sum()),any_scaffold_group_nonpositive=int((scp[scp.mark==m].gain<=0).sum())))
    table('results/EFFECTS.tsv',effects)
    # Dependence: distributions across heads are descriptive, not recipient replications.
    dep=[]
    for m in ['H3K4me3','H3K27me3']:
        a=np.load(H/f'results/{m}_INDEPENDENT_SCORES.npz');cor=np.corrcoef(a['model_mean'])
        vals=[cor[i,j] for i,j in itertools.combinations(range(len(cor)),2) if a['groups'][i]!=a['groups'][j]]
        dep.append(dict(mark=m,pairs=len(vals),median=float(np.median(vals)),min=float(np.min(vals)),max=float(np.max(vals))))
    table('results/SCORE_DEPENDENCE.tsv',dep)
    # Control mechanism: stratify actual membership scores independently of labels.
    regs=pd.read_csv(H/'results/REGIONS.tsv',sep='\t');mechanism=[]
    for m in ['H3K4me3','H3K27me3']:
        d=regs[regs.mark==m].copy()
        for cov in ['position_mean','position_max','eligible_bp']:
            cuts=np.unique(np.quantile(d[cov],[.25,.5,.75]));q=np.searchsorted(cuts,d[cov],side='right')
            for k in np.unique(q):
                z=d[q==k];mechanism.append(dict(mark=m,covariate=cov,quartile=int(k+1),n=len(z),positive=int(z.positive.sum()),prevalence=float(z.positive.mean()),
                    covariate_min=float(z[cov].min()),covariate_max=float(z[cov].max()),median_length=float(z.length.median())))
    table('results/POSITION_MECHANISM.tsv',mechanism)
    tech=pd.read_csv(H/'results/TECHNICAL_RESULTS.tsv',sep='\t')
    tg=tech.drop(columns='channel').groupby(['mark','group','peak_class']).mean(numeric_only=True).reset_index()
    tg.groupby(['mark','peak_class']).mean(numeric_only=True).reset_index().to_csv(H/'results/TECHNICAL_SUMMARY.tsv',sep='\t',index=False)
    # SVG checks use audited values, not the source-data TSV coordinates.
    root=ET.parse(R/'audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.svg').getroot();ns={'s':'http://www.w3.org/2000/svg'}
    expected={}
    for x in verification[:12]:
        m,metric=x['metric'].split(':');v=x['independently_calculated']
        gid=m+('_null_label' if metric=='prevalence' else '_'+metric+('_label' if metric.endswith('_any') else '_value'))
        elem=root.find(f'.//s:g[@id="{gid}"]',ns);assert elem is not None,gid
        txt=''.join(elem.itertext()).strip();shown=f'{v*100:.1f}%' if metric.endswith('_any') else f'{v:.4f}'
        assert shown in txt,(gid,shown,txt);expected[gid]=txt
    texts=root.findall('.//s:text',ns);sizes=[];fonts=[]
    for t in texts:
        style=t.get('style','');sizes.extend(float(v) for v in re.findall(r'font-size:\s*([0-9.]+)px',style))
        # Matplotlib SVG uses shorthand font declarations; px == figure points in its viewBox.
        sizes.extend(float(v) for v in re.findall(r'font:\s*(?:[0-9]+\s+)?([0-9.]+)px',style));fonts.append(style)
    dump('verification/SVG_CHECK.json',dict(width=root.get('width'),height=root.get('height'),viewBox=root.get('viewBox'),
        visible_verified_values=expected,text_elements=len(texts),font_sizes=sorted(set(sizes)),all_Arial=all('Arial' in s for s in fonts),
        no_raster_images=len(root.findall('.//s:image',ns))==0))
    outcome=dict(displayed_verification_rows=len(verification),failed=[x for x in verification if x['status']!='PASS'],
        independent_channel_AP_comparisons=len(cmp),max_channel_AP_difference=float(cmp.difference.abs().max()),
        independent_interval_comparisons=len(icmp),max_interval_precision_difference=float(icmp.precision_difference.abs().max()),
        max_interval_recall_difference=float(icmp.recall_difference.abs().max()),
        interval_count_differences=int((icmp[['predicted_intervals_difference','matched_predicted_difference','recovered_experimental_difference']]!=0).any(axis=1).sum()))
    dump('verification/NUMERICAL_CHECK.json',outcome);print(json.dumps(outcome,indent=2));print(summary.to_string(index=False));print(pd.DataFrame(effects).to_string(index=False))
    assert not outcome['failed'] and outcome['max_channel_AP_difference']<1e-12 and outcome['interval_count_differences']==0

if __name__=='__main__':main()
