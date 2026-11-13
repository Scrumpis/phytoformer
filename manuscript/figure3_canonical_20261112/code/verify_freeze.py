"""Read-only standard-library verification of the explicitly approved freeze."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parents[1];R=H.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    n=0
    for line in (H/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1);assert sha(H/name)==digest,name;n+=1
    f=json.loads((H/'FREEZE.json').read_text())
    assert f['status']=='FROZEN_USER_APPROVED_CURRENT_CANONICAL'
    assert len(f['figure_artifacts'])==6
    for row in f['copied_content']:
        src,dest=R/row['source']['path'],R/row['frozen']['path']
        assert sha(dest)==row['frozen']['sha256']==row['source']['sha256']
        if src.exists():assert src.read_bytes()==dest.read_bytes()
    m=json.loads((R/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    assert m['figure3_artwork_decision']['candidate_root']==str(H.relative_to(R))
    assert m['figure3_artwork_decision']['freeze_record']['sha256']==sha(H/'FREEZE.json')
    assert m['artwork_freeze_holds']['Figure 3']['active_candidate']==str(H.relative_to(R))
    assert m['panels']['3c']['analysis'].startswith('Annotation-aware')
    for row in f['figure_artifacts']:assert m['artifact_inventory'][row['path']]==row
    print(f'PASS {n} frozen content hashes;6exact approved artwork copies; current canonical pointers/AP identity')
if __name__=='__main__':main()
