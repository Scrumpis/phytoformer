"""Preserve source snapshots and hash the finished supplement without overwrites."""
import json,shutil
from pathlib import Path
import pandas as pd
from analysis import HERE,DONORS,ORDER,sha

def main():
    dst=HERE/'additional_tables';dst.mkdir(exist_ok=False)
    w=pd.read_csv(HERE/'results_v2/winner_assignments.tsv',sep='\t')
    for tag in ['observed','shuffled']:
        t=pd.crosstab(w['class'],w[tag+'_human_class']).reindex(index=ORDER,columns=DONORS,fill_value=0)
        assert t.to_numpy().sum()==176
        t.to_csv(dst/(tag+'_winner_contingency.tsv'),sep='\t')
    snapshot=HERE/'code_snapshot';snapshot.mkdir(exist_ok=False)
    for f in HERE.glob('*.py'):shutil.copy2(f,snapshot/f.name)
    out=HERE/'PACKAGE_MANIFEST.json'
    if out.exists():raise FileExistsError(out)
    files={str(f.relative_to(HERE)):{'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(HERE.rglob('*')) if f.is_file() and '__pycache__' not in f.parts and f!=out}
    out.write_text(json.dumps({'final_report':'REPORT_final_v2.md','final_figures':'figures_v4','final_results':'results_v2','robustness':'robustness_v1','validation':'validation.json','files':files},indent=2)+'\n')
    print(f'Preserved {len(files)} files and executable snapshots; no originals overwritten.')

if __name__=='__main__':main()
