import os,json,csv,hashlib,datetime,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;repo=O.parent

def read(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOATIME|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as f:return f.read()
cache={}
def sha(p):
 p=Path(p);s=p.stat();key=(str(p),s.st_size,s.st_mtime_ns)
 if key not in cache:cache[key]=hashlib.sha256(read(p)).hexdigest()
 return cache[key]
def preserve(p):
 p=Path(p);q=O/'evidence'/str(p).lstrip('/');q.parent.mkdir(parents=True,exist_ok=True)
 if not q.exists():q.write_bytes(read(p))
 return str(q.relative_to(O))
roots=list(repo.glob('publication_figures_*fig1*'))
roots=[p for p in roots if p.is_dir()]
roots+=list((repo/'publication_figures_20260923_fig1c_comparison_v1').glob('*'))
roots=[p for p in roots if p.is_dir() and (p/'Fig1.svg').exists()]
roots+=list(Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation').glob('figure1*'))
roots=[p for p in roots if p.is_dir()]
results=[];checks=[]
canonical=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7')
for root in sorted(set(roots)):
 rec={'path':str(root),'version':root.name,'directory_mtime_ns':root.stat().st_mtime_ns,'outputs':[],'scripts':[],'sources':[],'docs':[],'validation_files':[],'manifest_checks':[]}
 for p in sorted(root.rglob('*')):
  if not p.is_file() or p.is_symlink() or p.name=='.uuid':continue
  rel=str(p.relative_to(root));s=p.stat();item={'path':str(p),'relative':rel,'mtime_ns':s.st_mtime_ns,'mtime_iso_utc':datetime.datetime.fromtimestamp(s.st_mtime,datetime.timezone.utc).isoformat(),'size':s.st_size}
  # Large prediction arrays remain in the metadata inventory, not read again.
  if s.st_size<=128*1024**2 and (p.suffix.lower() in ['.md','.r','.py','.sh','.json','.svg','.pdf','.png','.tsv'] or p.name in ['SHA256SUMS','OUTPUT_SHA256SUMS.txt']):item['sha256']=sha(p)
  if p.suffix.lower() in ['.svg','.pdf','.png']:rec['outputs'].append(item)
  if p.suffix.lower() in ['.py','.r','.sh']:rec['scripts'].append(item)
  if 'source_data' in p.parts:rec['sources'].append(item)
  if p.suffix.lower()=='.md':rec['docs'].append(item)
  if 'validation' in p.name:rec['validation_files'].append(item)
  if p.suffix.lower() in ['.md','.r','.py','.sh','.json'] and s.st_size<16*1024**2:preserve(p)
  if root.name.startswith('publication_figures') or 'comparison_v1' in str(root):
   if p.suffix.lower() in ['.svg','.pdf','.png'] and ('Fig1' in p.name):preserve(p)
  if p.name in ['SHA256SUMS','OUTPUT_SHA256SUMS.txt']:
   for line in read(p).decode(errors='replace').splitlines():
    if len(line)<66:continue
    expected=line[:64];name=line[64:].strip().lstrip('*')
    if any(c not in '0123456789abcdefABCDEF' for c in expected):continue
    target=Path(name) if name.startswith('/') else root/name
    result={'manifest':str(p),'recorded_path':name,'target':str(target),'expected_sha256':expected}
    if not target.exists():result['result']='missing'
    elif target.stat().st_size>128*1024**2:result['result']='not_rehashed_gt128MiB'
    else:
     try:result['actual_sha256']=sha(target);result['result']='match' if result['actual_sha256']==expected else 'MISMATCH'
     except Exception as e:result['result']='read_error:'+str(e)
    checks.append(result)
 # candidate science/source identity against named canonical parent (no model rerun).
 if 'publication_figures_' in root.name or 'comparison_v1' in str(root):
  rec['canonical_source_checks']=[]
  for p in (canonical/'source_data').iterdir():
   if p.name=='.uuid' or not p.is_file():continue
   dest=root/'source_data'/p.name
   rec['canonical_source_checks'].append({'name':p.name,'result':'match' if dest.exists() and sha(dest)==sha(p) else 'DIFFERENT_OR_MISSING'})
  rec['panel_abd_checks']=[{'panel':x,'result':'match' if sha(root/'panels'/f'Fig1{x}.svg')==sha(canonical/'panels'/f'Fig1{x}.svg') else 'DIFFERENT'} for x in 'abd']
 results.append(rec)
(O/'fig1_versions_evidence.json').write_text(json.dumps(results,indent=2));(O/'fig1_checksum_verification.json').write_text(json.dumps(checks,indent=2))
(O/'targeted_content_hashes.json').write_text(json.dumps([{'path':k[0],'size':k[1],'mtime_ns':k[2],'sha256':v} for k,v in cache.items()],indent=2))
print('Version roots',len(results),'manifest entries',len(checks),'mismatches',sum(c['result']=='MISMATCH' for c in checks),'missing',sum(c['result']=='missing' for c in checks),flush=True)
for c in checks:
 if c['result'] not in ['match','not_rehashed_gt128MiB']:print(c)
