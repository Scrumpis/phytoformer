"""Read-only content verification; native standard library, no scientific compute."""
from pathlib import Path
import hashlib
H=Path(__file__).resolve().parents[1]
n=0
for line in (H/'SHA256SUMS').read_text().splitlines():
    expected,name=line.split('  ',1)
    assert hashlib.sha256((H/name).read_bytes()).hexdigest()==expected,name;n+=1
print(f'PASS {n} timestamp-independent audit identities')
