"""Verify Git-tracked reviewed records on any checkout; optionally check HPC originals."""
from pathlib import Path
import argparse,hashlib,json
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check-originals',action='store_true');ap.add_argument('--original-root',type=Path,help='Original retained execution checkout; recorded paths are relative to it');a=ap.parse_args()
    here=Path(__file__).resolve().parent;root=here.parents[1]
    m=json.loads((here/'RECORD_MANIFEST.json').read_text())
    if a.check_originals and a.original_root is None:ap.error('--check-originals requires --original-root; historical execution paths are not current source paths')
    if a.original_root is not None:root=a.original_root.resolve()
    for dest,r in m['files'].items():
        p=here/dest;assert p.stat().st_size==r['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],str(p)
        if a.check_originals:assert hashlib.sha256((root/r['original']).read_bytes()).hexdigest()==r['sha256'],r['original']
    print(f"PASS: {len(m['files'])} reviewed result/provenance files"+(' and all HPC originals' if a.check_originals else ' (HPC files not required)'))
if __name__=='__main__':main()
