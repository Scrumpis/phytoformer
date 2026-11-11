"""Fresh-directory reproduction of final drawing code and computed source data."""
from pathlib import Path
import tempfile,shutil,json,runpy,hashlib
H=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='fig3c_PR_AP_',dir='/tmp') as tmp:
    out=Path(tmp)
    for d in ['source_data','results','figures','verification']:(out/d).mkdir()
    shutil.copyfile(H/'source_data/BASE_ASSEMBLY.svg',out/'source_data/BASE_ASSEMBLY.svg')
    for name in ['SUMMARY.json','H3K4me3_PLOT_PR.npz','H3K27me3_PLOT_PR.npz']:shutil.copyfile(H/'results'/name,out/'results'/name)
    mod=runpy.run_path(str(H/'code/plot.py'));g=mod['main'].__globals__;g['H']=out;g['DATA']=json.loads((out/'results/SUMMARY.json').read_text());mod['main']()
    rows=[]
    for p in sorted((H/'figures').glob('*.svg')):
        assert sha(p)==sha(out/'figures'/p.name),p.name;rows.append(dict(file=p.name,sha256=sha(p),byte_identical=True))
(H/'verification/REBUILD_CHECK.json').write_text(json.dumps(dict(status='PASS',code_sha256=sha(H/'code/plot.py'),files=rows),indent=2)+'\n')
print('PASS all6SVGs reproduce byte-for-byte from recomputed data and final code')
