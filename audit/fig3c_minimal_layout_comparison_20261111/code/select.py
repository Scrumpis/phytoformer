"""Export selected layout within this new candidate, without promoting manuscript artwork."""
from pathlib import Path
import sys,json,hashlib,shutil
H=Path(__file__).resolve().parents[1];choice=sys.argv[1];assert choice in ['A','B']
assert json.loads((H/'verification/VALIDATION.json').read_text())['status']=='PASS'
rows=[]
for stem in ['Fig3','Fig3c']:
    for ext in ['svg','pdf','png']:
        src=H/f'figures/{stem}_{choice}.{ext}';dst=H/f'figures/{stem}.{ext}';assert not dst.exists()
        shutil.copyfile(src,dst);assert src.read_bytes()==dst.read_bytes()
        rows.append(dict(file=dst.name,source=src.name,sha256=hashlib.sha256(dst.read_bytes()).hexdigest()))
(H/'verification/SELECTION.json').write_text(json.dumps(dict(status='PASS',selected=choice,
    basis='Actual print-size A/B comparison: wider coherent tracks and AP axes, direct numeric labels, less fragmented reading order',
    alternative_retained=True,manuscript_promotion=False,files=rows),indent=2)+'\n')
print('PASS selected',choice,'aliases match original candidate bytes; alternative preserved')
