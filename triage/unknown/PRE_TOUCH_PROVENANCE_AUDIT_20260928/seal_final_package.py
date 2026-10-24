from pathlib import Path
import hashlib,tarfile,json,datetime
O=Path(__file__).resolve().parent
archive=O/'PRE_TOUCH_PROVENANCE_AUDIT_20260928_FINAL.tar.gz'
exclude={'FINAL_SHA256SUMS','FINAL_ARCHIVE_SHA256.txt','FINAL_PACKAGE_VALIDATION.json','sealing_final_run.log'}
files=sorted(p for p in O.rglob('*') if p.is_file() and not (p.parent==O and (p.name in exclude or p.suffix=='.gz')))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
hashes={str(p.relative_to(O)):sha(p) for p in files}
(O/'FINAL_SHA256SUMS').write_text(''.join(h+'  '+p+'\n' for p,h in hashes.items()))
assert not archive.exists()
with tarfile.open(archive,'w:gz',compresslevel=6) as tf:
 for p in files+[O/'FINAL_SHA256SUMS']:tf.add(p,arcname=O.name+'/'+str(p.relative_to(O)),recursive=False)
checks=0
with tarfile.open(archive,'r:gz') as tf:
 for member in tf:
  rel=member.name.removeprefix(O.name+'/')
  with tf.extractfile(member) as f:h=hashlib.sha256(f.read()).hexdigest()
  assert h==(sha(O/'FINAL_SHA256SUMS') if rel=='FINAL_SHA256SUMS' else hashes[rel]),rel
  checks+=1
archivehash=sha(archive)
(O/'FINAL_ARCHIVE_SHA256.txt').write_text(archivehash+'  '+archive.name+'\n')
result={'status':'PASS','payload_files':len(files),'archive_members_verified':checks,'archive_path':str(archive),'archive_size_bytes':archive.stat().st_size,'archive_sha256':archivehash,'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'copied_off_scratch':False,'supersedes':'PRE_TOUCH_PROVENANCE_AUDIT_20260928.tar.gz'}
(O/'FINAL_PACKAGE_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
