"""Run final renderer in a temporary output root and compare actual SVG bytes."""
from pathlib import Path
import tempfile,shutil
import build
H=build.H
with tempfile.TemporaryDirectory(prefix='fig3-micro-') as tmp:
    build.H=Path(tmp)
    shutil.copytree(H/'source_data',build.H/'source_data')
    (build.H/'figures').mkdir();(build.H/'verification').mkdir()
    build.main()
    for name in ['Fig3.svg','Fig3c.svg']:
        assert (H/'figures'/name).read_bytes()==(build.H/'figures'/name).read_bytes(),name
print('PASS exact final-code independent-output-directory rebuild of both SVGs')
