"""Reproduce final A/B SVG bytes in a disposable directory."""
from pathlib import Path
import hashlib,json,runpy,tempfile,shutil
H=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='fig3c_minimal_',dir='/tmp') as tmp:
    out=Path(tmp)
    for d in ['figures','source_data','verification']:(out/d).mkdir()
    for p in (H/'source_data').iterdir():
        if p.name.startswith('BASE_ASSEMBLY.') or p.name in ['AP_PRIMARY_SUMMARY.tsv','ANALYSIS_COMMON.py','ANALYSIS_ANALYZE.py','RECONSTRUCTION.json']:shutil.copyfile(p,out/'source_data'/p.name)
    mod=runpy.run_path(str(H/'code/build.py'));mod['main'].__globals__['H']=out;mod['main']()
    rows=[]
    for name in ['Fig3_A.svg','Fig3c_A.svg','Fig3_B.svg','Fig3c_B.svg']:
        assert sha(out/'figures'/name)==sha(H/'figures'/name),name;rows.append(dict(file=name,sha256=sha(H/'figures'/name),byte_identical=True))
(H/'verification/REBUILD_CHECK.json').write_text(json.dumps(dict(status='PASS',builder_sha256=sha(H/'code/build.py'),files=rows),indent=2)+'\n')
print('PASS all4final SVGs reproduce byte-for-byte')
