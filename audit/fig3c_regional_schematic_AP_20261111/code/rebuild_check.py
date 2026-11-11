"""Rebuild layout-only SVGs from retained snapshots in a disposable directory."""
from pathlib import Path
import hashlib,json,runpy,tempfile,shutil
H=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    results=[]
    with tempfile.TemporaryDirectory(prefix='fig3c_region_schematic_',dir='/tmp') as tmp:
        out=Path(tmp)
        for folder in ['figures','source_data','verification']:(out/folder).mkdir()
        for p in (H/'source_data').glob('BASE_ASSEMBLY.*'):shutil.copyfile(p,out/'source_data'/p.name)
        for name in ['AP_PRIMARY_SUMMARY.tsv','RECONSTRUCTION.json','ANALYSIS_COMMON.py','ANALYSIS_ANALYZE.py']:
            shutil.copyfile(H/'source_data'/name,out/'source_data'/name)
        mod=runpy.run_path(str(H/'code/build.py'));mod['main'].__globals__['H']=out;mod['main']()
        for name in ['Fig3_A.svg','Fig3_B.svg','Fig3c_A.svg','Fig3c_B.svg']:
            assert sha(out/'figures'/name)==sha(H/'figures'/name),name
            results.append(dict(file=name,sha256=sha(out/'figures'/name),byte_identical=True))
    (H/'verification/REBUILD_CHECK.json').write_text(json.dumps(dict(status='PASS',builder_sha256=sha(H/'code/build.py'),comparisons=results),indent=2)+'\n')
    print('PASS all4SVGs reproduce byte-for-byte from final code and local source snapshots')
if __name__=='__main__':main()
