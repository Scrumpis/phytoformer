"""Native document inspection and optional actual-PDF preview rasterization."""
from pathlib import Path
import subprocess,sys,json
H=Path(__file__).resolve().parents[1]
def main():
    records=[]
    metrics=json.loads((H/'results/SUMMARY.json').read_text())
    expected={f'{value:.4f}' for d in metrics.values() for value in [d['AP']['model_mean'],d['AP'][d['selected_control']],d['prevalence']]}
    for stem in ['Fig3_PR','Fig3c_PR','Fig3c_PR_inset','Fig3_AP','Fig3c_AP','Fig3c_AP_inset']:
        p=H/'figures'/(stem+'.pdf');entry={'file':str(p.relative_to(H))}
        for name,args in [('pdfinfo',['pdfinfo',str(p)]),('pdffonts',['pdffonts',str(p)]),('pdfimages',['pdfimages','-list',str(p)]),('pdftotext',['pdftotext','-layout',str(p),'-'])]:
            r=subprocess.run(args,capture_output=True);assert r.returncode==0,r.stderr
            (H/'verification'/f'{stem}_{name}.bin').write_bytes(r.stdout)
            output=r.stdout.decode('utf-8',errors='backslashreplace')
            (H/'verification'/f'{stem}_{name}.txt').write_text(output)
            if name=='pdftotext':
                assert all(v in output for v in expected)
            entry[name]='PASS'
        records.append(entry)
    if '--rasters' in sys.argv:
        for p,target in [(H/'source_data/BASE_ASSEMBLY.pdf','source'),(H/'figures/Fig3_PR.pdf','Fig3_PR'),(H/'figures/Fig3_AP.pdf','Fig3_AP'),(H/'figures/Fig3c_PR.pdf','Fig3c_PR'),(H/'figures/Fig3c_AP.pdf','Fig3c_AP'),(H/'figures/Fig3c_PR_inset.pdf','Fig3c_PR_inset'),(H/'figures/Fig3c_AP_inset.pdf','Fig3c_AP_inset')]:
            for dpi,suffix in [(150,'pdf150'),(72,'print72')]:
                prefix=H/'verification'/f'{target}_{suffix}';assert not prefix.with_suffix('.png').exists()
                r=subprocess.run(['pdftoppm','-singlefile','-r',str(dpi),'-png',str(p),str(prefix)],capture_output=True,text=True);assert r.returncode==0,r.stderr
    (H/'verification/PDF_DOCUMENT_CHECK.json').write_text(json.dumps(dict(status='PASS',files=records),indent=2)+'\n')
    print('PASS actual PDF document inspection and all displayed AP values as extractable text')
if __name__=='__main__':main()
