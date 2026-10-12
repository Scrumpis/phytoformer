from pathlib import Path
import hashlib, json, importlib.util
p=Path(__file__).resolve().parent
for line in (p/'SHA256SUMS').read_text().splitlines():
    h,rel=line.split('  ',1)
    assert hashlib.sha256((p/rel).read_bytes()).hexdigest()==h,rel
spec=importlib.util.spec_from_file_location('qc',p/'code/check_artwork.py')
qc=importlib.util.module_from_spec(spec);spec.loader.exec_module(qc)
data=(p/'Fig2.svg').read_bytes();qc.check(data,data,figure2=True)
assert json.loads((p/'FREEZE.json').read_text())['status']=='FROZEN_USER_APPROVED'
print('PASS: frozen hashes, mandatory panels/series/medians, user approval')
