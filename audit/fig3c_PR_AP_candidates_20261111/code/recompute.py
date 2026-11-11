"""Independent region-score-level AP/PR reproduction; no old metric functions imported."""
from pathlib import Path
import csv,json,hashlib,collections
import numpy as np
from sklearn.metrics import average_precision_score,precision_recall_curve,roc_auc_score
H=Path(__file__).resolve().parents[1];R=H.parents[1];S=H/'source_data';O=H/'results';MARKS=['H3K4me3','H3K27me3']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def table(p,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with p.open('w') as f:
        w=csv.DictWriter(f,keys,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def curve(y,s):
    assert y.dtype==bool and np.isfinite(s).all() and y.any() and (~y).any()
    ix=np.argsort(-s,kind='stable');v=s[ix];stops=np.r_[np.flatnonzero(v[:-1]!=v[1:])+1,len(y)]
    tp=np.cumsum(y[ix],dtype=np.int64)[stops-1];rec=tp/y.sum();prec=tp/stops
    ap=float(np.dot(np.diff(np.r_[0.,rec]),prec))
    return dict(recall=rec,precision=prec,threshold=v[stops-1],AP=ap)
def auroc(y,s):
    ix=np.argsort(s,kind='stable');v=s[ix];ends=np.r_[np.flatnonzero(v[:-1]!=v[1:])+1,len(y)];starts=np.r_[0,ends[:-1]]
    positives=np.add.reduceat(y[ix].astype(np.int64),starts);mean_rank=(starts+1+ends)/2
    p=int(y.sum());n=len(y)-p
    return float((np.dot(positives,mean_rank)-p*(p+1)/2)/(p*n))
def exact_values(c,grid):return c['precision'][np.searchsorted(c['recall'],grid[1:],side='left')]
def fixture_checks():
    fixtures=[(np.array([1,0,1,0],bool),np.array([4,3,2,1.]),5/6),
        (np.array([1,0,1,0],bool),np.array([2,2,1,0.]),7/12),
        (np.array([1,0,1,0],bool),np.ones(4),.5),
        (np.array([1,0,1,0],bool),np.array([1,0,1,0.]),1.)]
    for y,s,expected in fixtures:
        c=curve(y,s);assert abs(c['AP']-expected)<1e-14
        assert abs(c['AP']-average_precision_score(y,s))<1e-14
        grid=np.unique(np.r_[0.,c['recall']]);assert abs(np.dot(np.diff(grid),exact_values(c,grid))-c['AP'])<1e-14
    assert np.mean([np.mean([.5,.5]),1.])==.75 and np.mean([.5,.5,1.])!=.75
    return dict(status='PASS',tied_score_AP=True,constant_score_prevalence=True,AP_step_area=True,equal_group_not_channel_weights=True)
def main():
    assert not (O/'SUMMARY.json').exists(),'Preserve prior recomputations'
    old_summary=read(S/'AP_SUMMARY.tsv');old_channels=read(S/'CHANNEL_AP.tsv');old_groups=read(S/'GROUP_AP_RESULTS.tsv')
    regions=read(S/'REGIONS.tsv');inventory=read(S/'TRACK_INVENTORY.tsv')
    channels=[];groups=[];verification=[];summaries={};curve_diagnostics=[];input_rows=[]
    for p in sorted(S.iterdir()):
        if p.is_file():input_rows.append(dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)))
    fixture=fixture_checks()
    for mark in MARKS:
        with np.load(S/f'{mark}_INDEPENDENT_SCORES.npz',allow_pickle=False) as z:data={k:z[k] for k in z.files}
        y=data['y'];model=data['model_mean'];chs=data['channels'];gids=data['groups'];N=len(y);P=int(y.sum());prev=P/N
        rr=[r for r in regions if r['mark']==mark];assert len(rr)==N and model.shape==(len(chs),N)
        assert y.dtype==bool and np.isfinite(model).all() and (data['eligible_bp']>=128).all()
        assert np.array_equal(y,np.array([r['positive']=='True' for r in rr]))
        assert np.array_equal(y,np.array([int(r['positive_overlap_bp'])>=128 for r in rr]))
        assert np.array_equal(data['eligible_bp'],[int(r['eligible_bp']) for r in rr])
        enc=np.array([[int(r['chrom'].split('_')[1])*10**9+int(r['start']),int(r['chrom'].split('_')[1])*10**9+int(r['end'])] for r in rr])
        assert np.array_equal(data['regions'],enc)
        for key in ['position_mean','position_max']:np.testing.assert_allclose(data[key],[float(r[key]) for r in rr],rtol=0,atol=1e-12)
        for ch,gid in zip(chs,gids):
            meta=next(r for r in inventory if int(r['channel_index'])==ch);assert meta['histone_mark']==mark and meta['independent_group']==gid and meta['eligible']=='true'
        assert len(chs)==len(set(map(int,chs)))
        unique_groups=sorted(set(gids));weights=np.array([1/len(unique_groups)/sum(gids==g) for g in gids]);assert abs(weights.sum()-1)<1e-14
        controls={k:curve(y,data[k]) for k in ['position_mean','position_max']}
        controls['prevalence']=curve(y,np.zeros(N));model_curves=[];raw={};scores={}
        for i,ch in enumerate(chs):
            c=curve(y,model[i]);model_curves.append(c)
            raw[f'recall_ch{ch}']=c['recall'];raw[f'precision_ch{ch}']=c['precision'];raw[f'threshold_ch{ch}']=c['threshold']
            scores[(int(ch),'model_mean')]=(c['AP'],auroc(y,model[i]))
        for key,c in controls.items():
            s=np.zeros(N) if key=='prevalence' else data[key]
            raw[key+'_recall']=c['recall'];raw[key+'_precision']=c['precision'];raw[key+'_threshold']=c['threshold']
            for ch in chs:scores[(int(ch),key)]=(c['AP'],auroc(y,s))
        max_library_error=0.
        for i,ch in enumerate(chs):
            for key in ['model_mean','position_mean','position_max','prevalence']:
                score=model[i] if key=='model_mean' else (np.zeros(N) if key=='prevalence' else data[key]);c=model_curves[i] if key=='model_mean' else controls[key]
                pa,ra,ta=precision_recall_curve(y,score,drop_intermediate=False)
                np.testing.assert_allclose(np.r_[1.,c['precision']],pa[::-1],rtol=0,atol=1e-14)
                np.testing.assert_allclose(np.r_[0.,c['recall']],ra[::-1],rtol=0,atol=1e-14)
                np.testing.assert_allclose(c['threshold'],ta[::-1],rtol=0,atol=0)
                ap,roc=scores[(int(ch),key)];err=abs(ap-average_precision_score(y,score));assert err<2e-12
                assert abs(roc-roc_auc_score(y,score))<2e-12;max_library_error=max(max_library_error,err)
                old=next(r for r in old_channels if r['mark']==mark and int(r['channel'])==ch and r['scoring']==key)
                assert abs(ap-float(old['AP']))<2e-12
                channels.append(dict(mark=mark,channel=int(ch),group=str(gids[i]),scoring=key,n=N,positive=P,prevalence=prev,AP=ap,AUROC=roc))
        np.savez_compressed(O/f'{mark}_FULL_THRESHOLD_PR.npz',**raw)
        method_means={};method_roc={}
        for key in ['model_mean','position_mean','position_max','prevalence']:
            vals=[];rocs=[]
            for gid in unique_groups:
                members=[int(ch) for ch,g in zip(chs,gids) if g==gid]
                value=float(np.mean([scores[(ch,key)][0] for ch in members]));roc=float(np.mean([scores[(ch,key)][1] for ch in members]))
                old=next(r for r in old_groups if r['mark']==mark and r['group']==gid and r['scoring']==key);assert abs(value-float(old['AP']))<2e-12
                groups.append(dict(mark=mark,group=str(gid),channels=','.join(map(str,members)),scoring=key,n=N,positive=P,AP=value,AUROC=roc))
                vals.append(value);rocs.append(roc)
            mean=float(np.mean(vals));method_means[key]=mean;method_roc[key]=float(np.mean(rocs))
            expected=float(next(r['mean'] for r in old_summary if r['mark']==mark and r['scoring']==key))
            verification.append(dict(mark=mark,metric=key,previous_audit=expected,recomputed=mean,absolute_difference=abs(mean-expected),tolerance=2e-12,status='PASS' if abs(mean-expected)<2e-12 else 'FAIL'))
            assert abs(mean-expected)<2e-12
        selected=max(['position_mean','position_max'],key=lambda k:method_means[k])
        # Exact union of observed recall changes, not a regular interpolated grid.
        grid=np.unique(np.concatenate([np.r_[0.,c['recall']] for c in model_curves+list(controls.values())]));dr=np.diff(grid)
        model_step=np.zeros(len(dr));group_steps={g:[] for g in unique_groups}
        for i,c in enumerate(model_curves):
            q=exact_values(c,grid);assert abs(float(np.dot(dr,q))-c['AP'])<2e-12
            model_step+=weights[i]*q;group_steps[gids[i]].append(q)
        control_step=exact_values(controls[selected],grid)
        assert abs(float(np.dot(dr,model_step))-method_means['model_mean'])<2e-12
        assert abs(float(np.dot(dr,control_step))-method_means[selected])<2e-12
        np.savez_compressed(O/f'{mark}_PLOT_PR.npz',recall_edges=grid,model_precision=model_step,control_precision=control_step,prevalence=prev)
        difference=model_step-control_step;tol=1e-12;sign=np.where(difference>tol,1,np.where(difference<-tol,-1,0))
        runs=[];start=0
        for end in list(np.flatnonzero(sign[1:]!=sign[:-1])+1)+[len(sign)]:
            runs.append(dict(direction=int(sign[start]),recall_start=float(grid[start]),recall_end=float(grid[end]),width=float(grid[end]-grid[start])));start=end
        below=[r for r in runs if r['direction']==-1]
        group_above=[]
        for gid,qs in group_steps.items():group_above.append(float(dr[(np.mean(qs,axis=0)-control_step)>tol].sum()))
        diagnostics=dict(mark=mark,mean_curve_recall_fraction_above=float(dr[sign==1].sum()),below=float(dr[sign==-1].sum()),tied=float(dr[sign==0].sum()),
            strict_sign_switches=int(np.count_nonzero(sign[1:]!=sign[:-1])),below_intervals=below,below_max_width=max([r['width'] for r in below],default=0),
            max_control_precision_advantage=float(max(0,-difference.min())),group_above_fraction_min=min(group_above),group_above_fraction_max=max(group_above))
        curve_diagnostics.append(diagnostics)
        gaps=[r['AP']-method_means[selected] for r in groups if r['mark']==mark and r['scoring']=='model_mean']
        summaries[mark]=dict(n=N,positive=P,prevalence=prev,channels=len(chs),groups=len(unique_groups),AP=method_means,AUROC=method_roc,
            selected_control=selected,AP_gain_over_control=method_means['model_mean']-method_means[selected],AP_gain_over_prevalence=method_means['model_mean']-prev,
            group_AP_gain_min=min(gaps),group_AP_gain_max=max(gaps),groups_above_control=sum(g>0 for g in gaps),
            model_curve_integral=float(np.dot(dr,model_step)),control_curve_integral=float(np.dot(dr,control_step)),curve_knots=len(grid),
            mean_score_aggregation='per-output AP, within donor BioProject mean, then equal donor-group mean; no score averaging or pooling',
            sklearn_max_AP_difference=max_library_error)
        print(mark,selected,method_means,'curve dominance',diagnostics,flush=True)
    table(O/'CHANNEL_RESULTS.tsv',channels);table(O/'GROUP_RESULTS.tsv',groups);table(O/'METRIC_VERIFICATION.tsv',verification);table(S/'INPUT_HASHES.tsv',input_rows)
    (O/'SUMMARY.json').write_text(json.dumps(summaries,indent=2)+'\n');(O/'CURVE_DIAGNOSTICS.json').write_text(json.dumps(curve_diagnostics,indent=2)+'\n')
    (H/'verification/NUMERICAL_CHECK.json').write_text(json.dumps(dict(status='PASS',fixtures=fixture,AP_checks=len(verification),independent_region_score_level_recomputation=True,
        full_PR_curves_match_sklearn=True,macro_step_area_matches_macro_AP=True,old_audit_functions_imported=False),indent=2)+'\n')
    print('PASS independent metrics, raw PR, exact group-macro step summary, endpoints and all input unit joins')
if __name__=='__main__':main()
