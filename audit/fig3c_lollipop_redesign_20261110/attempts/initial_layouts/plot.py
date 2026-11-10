"""Two layouts from frozen means; no prediction, calling, fitting or significance tests."""
import os
from prepare import H,R,MARKS,read,table,dump,sha
os.environ['MPLCONFIGDIR']=str(H/'render_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch
import numpy as np

C={'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}
WMM,HMM=183,132

def main():
    assert (H/'verification/PREPARATION.json').exists()
    for f in ['arial.ttf','ArialBold.ttf']:font_manager.fontManager.addfont(str(R/'plots'/f))
    plt.rcParams.update({'font.family':'Arial','font.size':5.5,'axes.labelsize':6,'axes.titlesize':6,
        'xtick.labelsize':5,'ytick.labelsize':5.5,'legend.fontsize':5.5,'axes.linewidth':.5,
        'xtick.major.size':2.5,'ytick.major.size':0,'xtick.major.width':.5,'ytick.major.width':.5,
        'pdf.fonttype':42,'svg.fonttype':'none','path.simplify':False})
    data=read(H/'source_data/PLOT_DATA.tsv');sources=[];geometry=[];texts=[];bars=[]
    def get(mark,task,metric):return next(r for r in data if r['mark']==mark and r['task']==task and r['metric']==metric)
    for layout in ['A','B']:
        stem=f'Fig3c_{layout}';assert not (H/'figures'/f'{stem}.svg').exists(),'Preserve existing render before rebuilding.'
        fig=plt.figure(figsize=(WMM/25.4,HMM/25.4));fig.patch.set_facecolor('white')
        fig.text(.015,.985,'c',ha='left',va='top',fontsize=8,fontweight='bold',gid='panel_c')
        fig.text(.06,.965,'Gene-associated chromatin ranking',fontsize=7,va='top')
        seq=[('model_mean','Phytoformer, region mean')]
        if layout=='B':seq.append(('model_max','Phytoformer, region maximum'))
        seq += [('position_mean','Position-only, region mean'),('position_max','Position-only, region maximum')]
        def line_record(ax,artist,gid,x,y,row,kind):
            artist.set_gid(gid)
            geometry.append(dict(layout=layout,gid=gid,kind=kind,x=list(map(float,x)),y=list(map(float,y)),axis=ax,
                mark=row['mark'],metric=row['metric'],source_value=float(row['value'])))
        for i,mark in enumerate(MARKS):
            region='TSS ±2 kb' if i==0 else 'Gene bodies';role='active chromatin' if i==0 else 'repressive chromatin'
            count=int(get(mark,'region_AP','model_mean')['genes']);groups=int(get(mark,'region_AP','model_mean')['groups'])
            left=.215+i*.50
            fig.text(.06+i*.50,.908,f'{mark} — {role}',fontsize=6,color=C[mark])
            fig.text(.06+i*.50,.875,f'{region}; {count:,} regions; {groups} source-study groups',fontsize=5)
            ax=fig.add_axes([left,.61,.255,.20]);ax.set_xlim(0,1);ax.set_ylim(-.5,len(seq)-.5)
            ax.spines[['top','right','left']].set_visible(False)
            ax.set_xticks([0,.25,.5,.75,1],['0','0.25','0.50','0.75','1.00']);ax.set_xlabel('Average precision (AP)',labelpad=4)
            ys=np.arange(len(seq))[::-1];ax.set_yticks(ys,[label for _,label in seq]);ax.tick_params(axis='y',length=0,pad=5)
            null=get(mark,'region_AP','prevalence');prev=float(null['value'])
            artist=ax.axvline(prev,color='#999999',lw=.5,ls=(0,(3,2)),zorder=0)
            line_record(ax,artist,f'{mark}_random_AP',[prev,prev],[-.5,len(seq)-.5],null,'reference_line')
            text=ax.text(prev,1.10,f'Random-ranking AP = {prev:.4f}',transform=ax.get_xaxis_transform(),
                ha='center',va='bottom',fontsize=5.5,color='#555555',gid=f'{mark}_null_label')
            texts.append(dict(layout=layout,text=text.get_text(),kind='null_annotation',value=prev))
            sources.append(dict(layout=layout,graphic='AP_reference',mark=mark,metric='prevalence',value=prev,display=f'{prev:.4f}',
                source_file=null['source_file'],source_selector=null['source_selector']))
            for y,(metric,label) in zip(ys,seq):
                row=get(mark,'region_AP',metric);value=float(row['value']);is_model=metric.startswith('model')
                color=C[mark] if is_model else '#858585';alpha=.65 if metric=='model_max' else 1
                line=ax.plot([0,value],[y,y],color=color,lw=.5,alpha=alpha,zorder=1)[0]
                line_record(ax,line,f'{mark}_{metric}_stem',[0,value],[y,y],row,'stem')
                dot=ax.plot([value],[y],ls='none',marker='o',ms=3.3,color=color,alpha=alpha,zorder=3,
                    markerfacecolor='white' if metric=='model_max' else color,markeredgewidth=.6)[0]
                line_record(ax,dot,f'{mark}_{metric}_dot',[value],[y],row,'dot')
                # Keep the low H3K27me3 mean-control label clear of its nearby null line.
                to_left=value<prev and prev-value<.10
                x=value-.025 if to_left else value+.025
                t=ax.text(x,y,f'{value:.4f}',ha='right' if to_left else 'left',va='center',fontsize=5.5,
                    clip_on=False,gid=f'{mark}_{metric}_value')
                texts.append(dict(layout=layout,text=t.get_text(),kind='AP_value',value=value))
                sources.append(dict(layout=layout,graphic='AP_lollipop',mark=mark,metric=metric,value=value,display=f'{value:.4f}',
                    source_file=row['source_file'],source_selector=row['source_selector']))
        fig.text(.06,.522,'Position-only scores: nearest-TSS proximity (H3K4me3); gene-body membership (H3K27me3).',fontsize=5)
        fig.text(.06,.45,'Genome-wide interval localization',fontsize=7)
        fig.text(.06,.415,'Fixed global top-5% predictions; any overlap ≥1 bp; 172.36 Mb eligible sequence',fontsize=5.5)
        ax=fig.add_axes([.22,.115,.57,.265]);ax.set_ylim(0,100);ax.set_xlim(-.7,2.3)
        ax.set_yticks([0,25,50,75,100]);ax.tick_params(axis='y',length=2.5)
        ax.spines[['top','right']].set_visible(False);ax.set_ylabel('Interval precision / recall (%)')
        ax.set_xticks([0,1.6],MARKS);ax.tick_params(axis='x',length=0,labelsize=6,pad=6)
        for center,mark in zip([0,1.6],MARKS):
            for delta,metric,fill in [(-.22,'precision_any',True),(.22,'recall_any',False)]:
                row=get(mark,'genomewide_interval',metric);value=float(row['value'])*100;x=center+delta
                p=ax.bar([x],[value],width=.35,facecolor=C[mark] if fill else 'white',edgecolor=C[mark],linewidth=.75)[0]
                gid=f'{mark}_{metric}_bar';p.set_gid(gid)
                bars.append(dict(layout=layout,gid=gid,mark=mark,metric=metric,value=value,patch=p,axis=ax))
                ax.text(x,value+2.6,f'{value:.1f}%',ha='center',va='bottom',fontsize=5.5,gid=f'{mark}_{metric}_label')
                texts.append(dict(layout=layout,text=f'{value:.1f}%',kind='interval_value',value=value))
                sources.append(dict(layout=layout,graphic='interval_bar',mark=mark,metric=metric,value=float(row['value']),display=f'{value:.1f}%',
                    source_file=row['source_file'],source_selector=row['source_selector']))
        ax.legend(handles=[Patch(facecolor='#777777',edgecolor='#777777',label='Precision'),Patch(facecolor='white',edgecolor='#777777',label='Recall')],
            frameon=False,loc='upper left',bbox_to_anchor=(1.02,.90),borderaxespad=0,handlelength=1.4,labelspacing=.7)
        fig.text(.06,.032,'Equal source-study-group means; shared model and one recipient study; no inferential error bars.',fontsize=5)
        fig.canvas.draw()
        for item in geometry:
            if item['layout']!=layout:continue
            axis=item.pop('axis');xy=axis.transData.transform(np.c_[item['x'],item['y']])*72/fig.dpi
            item['svg_xy']=[[float(x),float(HMM/25.4*72-y)] for x,y in xy]
        for item in bars:
            if item['layout']!=layout:continue
            p=item.pop('patch');axis=item.pop('axis')
            a=axis.transData.transform([[p.get_x(),0],[p.get_x()+p.get_width(),item['value']]])*72/fig.dpi
            item['svg_bounds']=dict(left=float(a[0,0]),right=float(a[1,0]),bottom=float(HMM/25.4*72-a[0,1]),top=float(HMM/25.4*72-a[1,1]))
        # Quantitative, final-size text-bound inspection; no font smaller than 5pt.
        renderer=fig.canvas.get_renderer();bounds=[]
        for t in fig.findobj(matplotlib.text.Text):
            if not t.get_visible() or not t.get_text():continue
            b=t.get_window_extent(renderer);bounds.append(dict(text=t.get_text(),size_pt=t.get_fontsize(),
                x0_pt=float(b.x0*72/fig.dpi),x1_pt=float(b.x1*72/fig.dpi),y0_pt=float(b.y0*72/fig.dpi),y1_pt=float(b.y1*72/fig.dpi)))
        dump(H/'verification'/f'{layout}_TEXT_BOUNDS.json',bounds)
        for ext in ['svg','pdf','png']:fig.savefig(H/'figures'/f'{stem}.{ext}',dpi=450)
        plt.close(fig)
        print('Rendered',layout,WMM,'×',HMM,'mm',flush=True)
    table(H/'source_data/FIGURE_SOURCE_VALUES.tsv',sources)
    dump(H/'verification/FIGURE_GEOMETRY.json',geometry);dump(H/'verification/BAR_GEOMETRY.json',bars);dump(H/'verification/PRINTED_VALUES.json',texts)
    dump(H/'verification/BUILD.json',dict(status='PASS',width_mm=WMM,height_mm=HMM,layouts=['A','B'],
        matplotlib=matplotlib.__version__,theme_sha256=sha(R/'plots/fig1_theme.R'),Arial_sha256=sha(R/'plots/arial.ttf'),
        error_bars=False,significance_tests=False,source_table_sha256=sha(H/'source_data/PLOT_DATA.tsv')))

if __name__=='__main__':main()
