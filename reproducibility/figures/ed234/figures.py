#!/usr/bin/env python3
"""Vector supplementary figures from analysis tables only; frozen Fig1 untouched."""
import os
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager
import sys
ROOT = next(p for p in Path(__file__).resolve().parents if (p/'plots/fig1_theme.R').is_file())
sys.path.insert(0,str(ROOT/'reproducibility/analyses'))
from donor_structure import ORDER, DONORS, sha
from formatting import export

SHORT=['Active\nhistone','H2A.Z','H3.3','Access.','Repressive\nhistone','CAGE','Chromatin\nregulators','Archit.','Transcription\nmachinery','RNA\nprocessing','Other\nprotein ChIP','Unclassified\nChIP']
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    font=Path(os.environ['PHYTOFORMER_ARIAL_DIR'])/'arial.ttf';font_manager.fontManager.addfont(str(font))
    plt.rcParams.update({'font.family':font_manager.FontProperties(fname=str(font)).get_name(),'font.size':7,'axes.titlesize':8,'axes.labelsize':7,'xtick.labelsize':6,'ytick.labelsize':7,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180})
    def read(n):return pd.read_csv(a.source/(n+'.tsv'),sep='\t')
    m=read('transfer_matrices');hc=read('human_class_counts').set_index('class').human_outputs;pc=read('plant_class_counts').set_index('class').plant_targets
    def matrix(field):return m.pivot(index='plant_class',columns='human_class',values=field).reindex(index=ORDER,columns=DONORS).to_numpy()
    def save(fig,name):
        numbers={'Figure_S1_transfer_matrices':2,'Figure_S2_balanced_candidates':3,'Figure_S3_winners_specificity':4}
        export(fig,a.out,numbers[name],dpi=180)
    fig,axes=plt.subplots(2,1,figsize=(7.2,5.6),layout='constrained')
    # Shared correlation units and fixed positive scales; differences include
    # negatives on a symmetric scale, never independently normalized per cell.
    for ax,field,title in zip(axes,['observed_median','paired_delta_median'],['a  Observed within-donor-class maximum Pearson r','b  Paired observed minus shuffled maximum r']):
        x=matrix(field)
        lim=max(abs(x.min()),abs(x.max()))
        im=ax.pcolormesh(np.arange(13)-.5,np.arange(7)-.5,x,cmap='YlGnBu' if field=='observed_median' else 'RdBu_r',vmin=min(0,x.min()) if field=='observed_median' else -lim,vmax=lim,shading='flat',rasterized=False)
        ax.set_ylim(5.5,-.5)
        ax.set_xticks(range(12),[f'{s}\n(n={hc[c]})' for s,c in zip(SHORT,DONORS)],fontsize=5.5)
        ax.set_yticks(range(6),[f'{c} (n={pc[c]})' for c in ORDER]);ax.set_title(title,loc='left')
        for j in range(6):
            for k in range(12): ax.text(k,j,f'{x[j,k]:.2f}',ha='center',va='center',fontsize=5.7,color='white' if x[j,k]>.70*lim else 'black')
        cb=fig.colorbar(im,ax=ax,fraction=.025,pad=.012,label='Pearson r' if field=='observed_median' else 'Δr')
        cb.solids.set_rasterized(False)
    fig.supxlabel('Human donor class; cells summarize plant targets. One genomic shuffle; no significance tests.',fontsize=6)
    save(fig,'Figure_S1_transfer_matrices')
    b=read('balanced_transfer');q=b[b.K.eq(16)]
    fig,axes=plt.subplots(3,2,figsize=(7.2,6.5),layout='constrained',sharex=True,sharey=True)
    for ax,c in zip(axes.ravel(),ORDER):
        t=q[q.plant_class.eq(c)].set_index('human_class').reindex(DONORS)
        for dx,tag,color in [(-.12,'observed','#146589'),(.12,'shuffled','#999999')]:
            v=t[tag+'_mean'].to_numpy();lo=t[tag+'_q025'].to_numpy();hi=t[tag+'_q975'].to_numpy()
            xx=np.arange(12)+dx
            ax.vlines(xx,lo,hi,lw=.7,color=color)
            ax.scatter(xx,v,s=7,color=color,label=tag.capitalize())
        ax.axhline(0,lw=.5,color='#bbbbbb');ax.set_title(f'{c} (n={pc[c]})',loc='left');ax.set_xticks(range(12),SHORT,rotation=75,ha='right',fontsize=5.5)
        ax.tick_params(axis='x',labelbottom=True)
    axes[0,0].legend(frameon=False,fontsize=6)
    fig.supylabel('Median within-class maximum Pearson r',fontsize=7)
    fig.supxlabel('K=16 human outputs per class; 1,000 paired draws. Bars: 95% candidate-subsampling ranges, not genomic confidence intervals.',fontsize=6)
    save(fig,'Figure_S2_balanced_candidates')
    comp=read('topk_composition');infl=read('individual_donor_influence');corr=read('balanced_correspondence')
    colors=['#d47b22','#b4529a','#b9a1cb','#278fb0','#58619e','#4c9468','#97734b','#93975a','#cd9f77','#6f8f88','#777777','#cccccc']
    fig=plt.figure(figsize=(7.2,5.8),layout='constrained');gs=fig.add_gridspec(2,2,height_ratios=[1.25,1])
    ax=fig.add_subplot(gs[0,:]);loc=np.arange(6)
    for offset,tag in [(-.19,'observed'),(.19,'shuffled')]:
        baseline=np.zeros(6)
        for c,color in zip(DONORS,colors):
            v=comp[(comp.source==tag)&(comp.top_k==1)&(comp.human_class==c)].set_index('plant_class').reindex(ORDER).fraction.to_numpy()
            ax.bar(loc+offset,v,.34,bottom=baseline,color=color,label=c if tag=='observed' else None);baseline+=v
    ax.set(ylim=(0,1),ylabel='Fraction of winning outputs');ax.set_xticks(loc,ORDER,fontsize=6)
    ax.set_title('a  Global winner composition: observed (left) and shuffled (right)',loc='left')
    ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,-.12),frameon=False,fontsize=5.8,columnspacing=.9,handlelength=1)
    ax=fig.add_subplot(gs[1,0]);v=infl.head(8).iloc[::-1]
    ax.barh(range(len(v)),v.observed_wins,color=[colors[DONORS.index(c)] for c in v['class']])
    ax.set_yticks(range(len(v)),v.identifier+' '+v.exact_target,fontsize=5.8);ax.set_xlabel('Plant targets selecting this output');ax.set_title('b  Most frequent individual winners',loc='left')
    ax=fig.add_subplot(gs[1,1]);cr=corr[corr.K==16].set_index('source').reindex(['observed','shuffled'])
    v=cr.mean_same_class_fraction.to_numpy();ax.bar([0,1],v,color=['#146589','#999999'],width=.55)
    ax.vlines([0,1],cr.q025.to_numpy(),cr.q975.to_numpy(),color='black',lw=.7)
    ax.set_xticks([0,1],['Observed','Shuffled']);ax.set_ylabel('Same broad class: fraction of 175 targets');ax.set_ylim(0,max(.3,cr.q975.max()+.04));ax.set_title('c  Class correspondence after balancing',loc='left')
    fig.supxlabel('Panel c: K=16; ranges reflect donor subsampling only. Neither shuffle nor output availability supplies a formal enrichment P value.',fontsize=6)
    save(fig,'Figure_S3_winners_specificity')
    provenance={'source':str(a.source.resolve()),'font':str(font),'font_sha256':sha(font),'matplotlib':matplotlib.__version__,'script_sha256':sha(Path(__file__)),'tables':{str(p):sha(p) for p in a.source.glob('*.tsv')}}
    (a.out/'figure_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')

if __name__=='__main__':main()
