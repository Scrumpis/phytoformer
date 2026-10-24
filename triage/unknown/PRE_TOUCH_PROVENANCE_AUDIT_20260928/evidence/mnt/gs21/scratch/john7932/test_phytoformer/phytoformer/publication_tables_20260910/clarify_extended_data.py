"""Clarify only the Extended Data display; immutable comparison results are read-only."""
import csv,hashlib,html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STEM='Extended_Data_Table_scratch_vs_pretraining'
TITLE='Effect of mammalian pretraining on A. thaliana regulatory prediction'
LEGEND="""A. thaliana; 176 tracks, 46 held-out windows × 896 bins. One seed-42 model per condition; track summaries are descriptive, not independent training or biological replicates. Random-initialization LR was selected using validation full Poisson NLL only. Both conditions use BF16 evaluation, forward/reverse-complement averaging and retained FP32 arrays.

Condition-summary rows contain no comparison value. Per-track delta rows contain no condition summaries. For each track i, delta_i = (mammalian pretrained → fine-tuned)_i − (random initialization)_i. Mean per-track delta = mean_i(delta_i); median per-track delta = median_i(delta_i). Difference between condition medians = median_i(mammalian pretrained → fine-tuned) − median_i(random initialization). These are separately labelled statistics: the median of per-track deltas must not be read as subtraction of the condition medians. Overall summaries use all 176 tracks; assay summaries use the indicated 64 ATAC, 109 ChIP or 3 CAGE tracks.

Positive delta r/rho and negative delta Poisson NLL favor pretraining. Poisson NLL includes the full term and is averaged over bins/windows per track before summarizing across tracks. No across-seed statistical test or error bar is reported. TSV and CSV preserve full source precision; displayed values are rounded to six decimals."""

def build_rows(summary):
    result=[]
    for group in ['overall','ATAC','CHIP','CAGE']:
        s=summary[group]
        for metric,label,delta,delta_label in ([('pearson',"Pearson's r",'delta_r','delta r'),('spearman',"Spearman's rho",'delta_rho','delta rho'),('poisson_nll','Poisson NLL','delta_nll','delta Poisson NLL')] if group=='overall' else [('pearson',"Pearson's r",'delta_r','delta r')]):
            def row(stat):
                return {'Scope':{'overall':'Overall','CHIP':'ChIP'}.get(group,group),'Statistic':stat,'Tracks':s['tracks'],'Random initialization':'','Mammalian pretrained → fine-tuned':'','Comparison value':'','Count':''}
            for stat in ['mean','median']:
                r=row(stat.capitalize()+' '+label)
                r['Random initialization']=s['scratch_'+metric][stat]
                r['Mammalian pretrained → fine-tuned']=s['finetuned_'+metric][stat]
                result.append(r)
            for stat in ['mean','median']:
                r=row(stat.capitalize()+' per-track '+delta_label)
                r['Comparison value']=s[delta][stat];result.append(r)
            r=row('Difference between condition medians ('+label+')')
            r['Comparison value']=s['finetuned_'+metric]['median']-s['scratch_'+metric]['median'];result.append(r)
    for key,title in [('better',"Higher Pearson's r after mammalian pretraining"),('equal',"Equal Pearson's r"),('worse',"Lower Pearson's r after mammalian pretraining")]:
        result.append({'Scope':'Overall','Statistic':title,'Tracks':summary['overall']['tracks'],'Random initialization':'','Mammalian pretrained → fine-tuned':'','Comparison value':'','Count':summary['overall']['finetuned_better_equal_worse'][key]})
    assert len(result)==33
    return result

def formatted(data):
    return [{k:(f'{v:.6f}' if isinstance(v,float) else str(v)) for k,v in r.items()} for r in data]

def markdown(data):
    p=formatted(data);keys=list(p[0])
    return '# '+TITLE+'\n\n'+LEGEND+'\n\n'+'\n'.join(['| '+' | '.join(keys)+' |','| '+' | '.join(['---']*len(keys))+' |']+['| '+' | '.join(r.values())+' |' for r in p])+f'\n\nRows: {len(data)}.\n'

def html_document(data):
    p=formatted(data)
    esc=lambda x:html.escape(x,quote=False)
    return '<!doctype html><meta charset="utf-8"><title>'+TITLE+'</title><style>body{font-family:Arial,sans-serif;color:#000;max-width:1100px;margin:2em auto}table{border-collapse:collapse;width:100%;font-size:11px}th{text-align:left;border-top:1px solid;border-bottom:1px solid}td,th{padding:4px}table{border-bottom:1px solid}p{font-size:11px}h1{font-size:16px}thead{display:table-header-group}tr{break-inside:avoid}@media print{body{margin:0}}</style><h1>'+TITLE+'</h1>'+''.join('<p>'+esc(t)+'</p>' for t in LEGEND.split('\n\n'))+'<table><thead><tr>'+''.join('<th>'+esc(k)+'</th>' for k in p[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in r.values())+'</tr>' for r in p)+'</tbody></table>'

def main():
    source=ROOT.parent/'publication_controls/canonical_scratch_20260909/comparison_selected/summary.json'
    expected=json.loads((ROOT/'source_files.json').read_text())[str(source)]['sha256']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
    protected={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('Supplementary_Table_*') if p.is_file()}
    baseline=ROOT/'clarification_baseline.json'
    if not baseline.exists():baseline.write_text(json.dumps({'protected_supplementary_files':protected,'summary_source':str(source),'summary_sha256':expected},indent=2)+'\n')
    else:assert protected==json.loads(baseline.read_text())['protected_supplementary_files']
    data=build_rows(json.loads(source.read_text()))
    for ext,sep in [('tsv','\t'),('csv',',')]:
        with (ROOT/f'{STEM}.{ext}').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]),delimiter=sep,lineterminator='\n');w.writeheader();w.writerows(data)
    (ROOT/f'{STEM}.md').write_text(markdown(data))
    (ROOT/f'{STEM}.html').write_text(html_document(data))
    assert protected=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('Supplementary_Table_*') if p.is_file()}
    print('Updated only Extended Data TSV/CSV/MD/HTML; supplementary files byte-identical')
if __name__=='__main__':main()
