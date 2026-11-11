"""Native document inspection and optional actual-PDF preview rasterization."""
from pathlib import Path
import subprocess,sys,json
H=Path(__file__).resolve().parents[1]
def main():
    records=[]
    for stem in ['Fig3_A','Fig3c_A','Fig3_B','Fig3c_B']:
        p=H/'figures'/(stem+'.pdf');entry={'file':str(p.relative_to(H))}
        for name,args in [('pdfinfo',['pdfinfo',str(p)]),('pdffonts',['pdffonts',str(p)]),('pdfimages',['pdfimages','-list',str(p)]),('pdftotext',['pdftotext','-layout',str(p),'-'])]:
            r=subprocess.run(args,capture_output=True);assert r.returncode==0,r.stderr
            (H/'verification'/f'{stem}_{name}.bin').write_bytes(r.stdout)
            output=r.stdout.decode('utf-8',errors='backslashreplace')
            (H/'verification'/f'{stem}_{name}.txt').write_text(output)
            if name=='pdftotext':
                assert all(v in output for v in ['0.8756','0.6853','0.6382','0.6163','0.6246','0.1781','0.2122'])
            entry[name]='PASS'
        records.append(entry)
    if '--rasters' in sys.argv:
        for p,target in [(H/'source_data/BASE_ASSEMBLY.pdf','source'),(H/'figures/Fig3_A.pdf','Fig3_A'),(H/'figures/Fig3_B.pdf','Fig3_B'),(H/'figures/Fig3c_A.pdf','Fig3c_A'),(H/'figures/Fig3c_B.pdf','Fig3c_B')]:
            for dpi,suffix in [(150,'pdf150'),(72,'print72')]:
                prefix=H/'verification'/f'{target}_{suffix}';assert not prefix.with_suffix('.png').exists()
                r=subprocess.run(['pdftoppm','-singlefile','-r',str(dpi),'-png',str(p),str(prefix)],capture_output=True,text=True);assert r.returncode==0,r.stderr
    (H/'verification/PDF_DOCUMENT_CHECK.json').write_text(json.dumps(dict(status='PASS',files=records),indent=2)+'\n')
    print('PASS actual PDF document inspection and all displayed AP values as extractable text')
if __name__=='__main__':main()
