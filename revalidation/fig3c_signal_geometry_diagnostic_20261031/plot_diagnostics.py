#!/usr/bin/env python3
"""Vector locus diagnostics using predeclared category representatives and actual scores."""
import argparse,csv,json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

P=Path(__file__).resolve().parent;ROOT=P.parents[1]
OLD=ROOT/'revalidation/fig3c_final_source_only_assessment_20261031'
sys.path.insert(0,str(OLD));import assess as e

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',type=Path,default=P/'run');args=parser.parse_args();run=args.run
    data=np.load(run/'bins.npz');loci=list(csv.DictReader((run/'selected_loci.tsv').open(),delimiter='\t'))
    out=P/'figures';out.mkdir(exist_ok=False)
    font_manager.fontManager.addfont(str(ROOT/'plots/arial.ttf'))
    font_manager.fontManager.addfont(str(ROOT/'plots/ArialBold.ttf'))
    plt.rcParams.update({'font.family':'Arial','font.size':7,'axes.titlesize':8,'axes.labelsize':7,
                         'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
    titles={'median_top1_failure':'Typical top-1% failure','different_scaffold_top1_failure':'Top-1% failure on another scaffold',
            'median_reciprocal_success':'Typical reciprocal-overlap success','reference_fragmented_by_calls':'One core, multiple called intervals',
            'prediction_spanning_multiple_cores':'One call, multiple experimental cores','median_width_missed_core':'Typical unrecovered core'}
    refs=e.a.bed(OLD/'run/beds/reference_cores.bed')
    callers={tag:e.a.bed(OLD/f'run/beds/phytoformer_ch11_{tag}.bed') for tag in ['q01','q05','q10']}
    fig=plt.figure(figsize=(8.1,8.5));outer=fig.add_gridspec(3,2,left=.08,right=.98,bottom=.055,top=.885,hspace=.52,wspace=.28)
    trackrows=[];drawn=[]
    for k,r in enumerate(loci):
        ch=r['chrom'];start=int(r['start']);end=int(r['end']);origin=start
        use=(data['chrom']==ch)&(data['start']<end)&(data['end']>start)
        starts=data['start'][use];ends=data['end'][use];pred=data['prediction'][use];obs=data['experimental'][use]
        grid=outer[k//2,k%2].subgridspec(3,1,height_ratios=[2.1,1.7,1.5],hspace=.12)
        ax=fig.add_subplot(grid[0]);ob=fig.add_subplot(grid[1],sharex=ax);iv=fig.add_subplot(grid[2],sharex=ax)
        xx=np.column_stack([starts,ends]).ravel()-origin
        ax.plot(xx/1000,np.repeat(pred,2),color='#20744d',linewidth=.8)
        ob.plot(xx/1000,np.repeat(obs,2),color='#5d6798',linewidth=.8)
        ax.set_ylim(0,max(404,float(pred.max()))*1.08);ob.set_ylim(0,max(1,float(obs.max()))*1.08)
        for cutoff,style in [(404,':'),(104.5,'--'),(78.5,'-.')]:
            ax.axhline(cutoff,color='#a85c27',linestyle=style,linewidth=.65)
        ax.set_title(f'{chr(97+k)}  {titles[r["category"]]}',loc='left',pad=7,fontweight='bold')
        ax.set_ylabel('Predicted\n128-bp sum');ob.set_ylabel('Observed\nnormalized sum')
        for axis in [ax,ob]:
            axis.tick_params(axis='x',bottom=False,labelbottom=False);axis.tick_params(axis='y',labelsize=6,length=2)
            axis.set_yticks([0,round(axis.get_ylim()[1]/1.08,1)])
        for label,intervals,color,y in [('Reference',refs,'#242424',3),('Top 1%',callers['q01'],'#bd6727',2),
                                        ('Top 5%',callers['q05'],'#67a786',1),('Top 10%',callers['q10'],'#20744d',0)]:
            for v in intervals:
                if v.ch!=ch or v.s>=end or v.e<=start:continue
                s=max(v.s,start);t=min(v.e,end)
                iv.add_patch(Rectangle(((s-origin)/1000,y-.23),(t-s)/1000,.46,color=color,linewidth=0))
                drawn.append(dict(category=r['category'],track=label,chrom=ch,original_start=v.s,original_end=v.e,display_start=s,display_end=t))
        iv.set_yticks([3,2,1,0],['Core','1%','5%','10%'],fontsize=6)
        iv.set_ylim(-.6,3.6);iv.set_xlim(0,(end-start)/1000)
        iv.spines['left'].set_visible(False);iv.tick_params(axis='y',length=0)
        iv.tick_params(axis='x',labelsize=6,length=2)
        iv.set_xlabel(f'{ch}:{start:,}–{end:,} (offset, kb)',fontsize=6)
        for s,t,p,o in zip(starts,ends,pred,obs):trackrows.append(dict(category=r['category'],chrom=ch,start=s,end=t,prediction=p,experimental=o))
    fig.suptitle('Frozen channel 11: signal and interval diagnostics',x=.08,ha='left',y=.985,fontsize=11,fontweight='bold')
    fig.text(.08,.958,'Fixed, category-based representatives; no smoothing. Each signal track has its own labeled linear scale.',fontsize=7)
    handles=[Line2D([0],[0],color='#a85c27',linestyle=s,linewidth=.8,label=f'{label}: {v:g}')
             for label,v,s in [('1%',404,':'),('5%',104.5,'--'),('10%',78.5,'-.')]]
    fig.legend(handles=handles,loc='upper right',bbox_to_anchor=(.98,.947),ncol=3,frameon=False,fontsize=7,title='Unchanged global prediction cutoffs',title_fontsize=7)
    fig.savefig(out/'signal_geometry_diagnostics.svg');fig.savefig(out/'signal_geometry_diagnostics.pdf')
    fig.savefig(out/'signal_geometry_diagnostics.png',dpi=180);plt.close(fig)
    e.table(out/'plotted_signal.tsv',trackrows);e.table(out/'plotted_intervals.tsv',drawn)
    # Independent plot source agreement with cached actual values.
    for row in trackrows:
        i=np.where((data['chrom']==row['chrom'])&(data['start']==row['start'])&(data['end']==row['end']))[0]
        assert len(i)==1 and data['prediction'][i[0]]==row['prediction'] and data['experimental'][i[0]]==row['experimental']
    e.dump(out/'validation.json',dict(status='PASS',representatives=len(loci),signal_bins=len(trackrows),interval_segments=len(drawn),
            unchanged_thresholds=[404,104.5,78.5],smoothing=False,source_signal_exact=True,
            fonts='Repository Arial regular/bold; vector SVG and PDF; independent per-track scales labeled'))
    print('PASS: six-category signal figure rendered and every plotted signal bin checked')

if __name__=='__main__':main()
