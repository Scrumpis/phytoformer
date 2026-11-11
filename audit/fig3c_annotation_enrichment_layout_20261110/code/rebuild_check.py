"""Rebuild with final code in disposable directories; compare actual SVG bytes.

Also tests reconstruction from the retained assembly/table snapshots without v26.
"""
from pathlib import Path
import runpy,tempfile,shutil,json,hashlib
H=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    rows=[]
    for mode in ['retained_originals','local_snapshots']:
        with tempfile.TemporaryDirectory(prefix='fig3c_layout_rebuild_',dir='/tmp') as tmp:
            out=Path(tmp)
            for name in ['figures','source_data','verification']:(out/name).mkdir()
            module=runpy.run_path(str(H/'code/build.py'));g=module['main'].__globals__;g['H']=out
            if mode=='local_snapshots':
                g['OLD']=out/'absent_historical_presentation'
                for name in ['BASE_ASSEMBLY.svg','BASE_ASSEMBLY.pdf','BASE_ASSEMBLY.png','CURVE_PRIMARY.tsv','AP_PRIMARY_SUMMARY.tsv']:
                    shutil.copyfile(H/'source_data'/name,out/'source_data'/name)
            module['main']()
            for name in ['Fig3_A.svg','Fig3_B.svg','Fig3c_A.svg','Fig3c_B.svg']:
                assert sha(out/'figures'/name)==sha(H/'figures'/name),(mode,name)
                rows.append(dict(mode=mode,file=name,sha256=sha(out/'figures'/name),byte_identical=True))
    (H/'verification/REBUILD_CHECK.json').write_text(json.dumps(dict(status='PASS',final_builder_sha256=sha(H/'code/build.py'),comparisons=rows),indent=2)+'\n')
    print('PASS: final code reproduces all4SVGs byte-for-byte using originals and local snapshots')
if __name__=='__main__':main()
