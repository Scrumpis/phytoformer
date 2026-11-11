"""Timestamp-independent candidate integrity inventory (native standard library)."""
from pathlib import Path
import hashlib,sys
H=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seal=H/'SHA256SUMS'
if '--verify' in sys.argv:
    n=0
    for line in seal.read_text().splitlines():
        expected,name=line.split('  ',1);assert sha(H/name)==expected,name;n+=1
    print(f'PASS {n} timestamp-independent candidate content identities')
else:
    assert not seal.exists(),'Preserve existing inventory; never silently rewrite a sealed candidate'
    files=sorted(p for p in H.rglob('*') if p.is_file() and p!=seal)
    seal.write_text(''.join(f'{sha(p)}  {p.relative_to(H)}\n' for p in files))
    print(f'Sealed {len(files)} files without filesystem timestamps')
