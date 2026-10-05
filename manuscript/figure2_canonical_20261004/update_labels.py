from pathlib import Path
import hashlib,json
src=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3')
out=Path(__file__).resolve().parent
manifest=json.loads(Path('revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text())
original=(src/'Fig2.svg').read_bytes()
assert hashlib.sha256(original).hexdigest()==manifest['canonical_artifacts']['Fig2.svg']
results=[]
for rel,target in [('Fig2.svg','Fig2.svg'),('panels/Fig2c.svg','Fig2c.svg')]:
 p=src/rel;before=p.read_bytes();n=before.count(b'>Observed</text>');assert n==2,(rel,n)
 after=before.replace(b'>Observed</text>',b'>Measured</text>')
 assert after.replace(b'>Measured</text>',b'>Observed</text>')==before
 (out/target).write_bytes(after)
 assert p.read_bytes()==before
 results.append(dict(source=str(p),output=str(out/target),labels_replaced=n,source_sha256=hashlib.sha256(before).hexdigest(),output_sha256=hashlib.sha256(after).hexdigest()))
(out/'validation.json').write_text(json.dumps(dict(status='PASS',only_change='Observed to Measured in two text elements: visible y-label and existing invisible duplicate; every other SVG byte unchanged',canonical_source_preserved=True,files=results),indent=2)+'\n')
print('PASS: only y-label text changed; all geometry, styles, data and other panels byte-preserved.')
