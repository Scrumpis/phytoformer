import os,csv,sqlite3,json,datetime,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent
c=sqlite3.connect('file:'+str(O/'snapshot.sqlite')+'?mode=ro',uri=True)
entries=c.execute('select path,type,size,mtime_ns,ctime_ns,atime_ns from entries').fetchall();changes=[];atime=[]
for path,kind,size,mt,ct,at in entries:
 try:
  s=os.lstat(path)
  if s.st_size!=size or s.st_mtime_ns!=mt or s.st_ctime_ns!=ct:changes.append({'path':path,'type':kind,'old_size':size,'new_size':s.st_size,'old_mtime_ns':mt,'new_mtime_ns':s.st_mtime_ns,'old_ctime_ns':ct,'new_ctime_ns':s.st_ctime_ns})
  if s.st_atime_ns!=at:atime.append({'path':path,'old_atime_ns':at,'new_atime_ns':s.st_atime_ns})
 except Exception as e:changes.append({'path':path,'error':str(e)})
# Repeat discovery to expose concurrent additions/deletions, excluding only this audit.
meta=json.loads((O/'scan_metadata.json').read_text());paths=set();stack=[Path(p) for p in meta['included_roots']];errors=[]
while stack:
 p=stack.pop()
 if p==O:continue
 paths.add(str(p))
 try:
  if p.is_dir() and not p.is_symlink():
   with os.scandir(p) as it:stack.extend(Path(e.path) for e in it)
 except Exception as e:errors.append({'path':str(p),'error':str(e)})
baseline={e[0] for e in entries};added=sorted(paths-baseline);missing=sorted(baseline-paths)
# Validate TSV metadata exactness/uniqueness, including separate directory inventory.
lookup={e[0]:e for e in entries};counts={}
for name,kind in [('all_files_pre_touch_20260928.tsv','file'),('directories_pre_touch_20260928.tsv','directory')]:
 with (O/name).open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
 assert len(rows)==len({r['absolute_path'] for r in rows})
 for row in rows:
  ref=lookup[row['absolute_path']]
  assert ref[1]==kind and int(row['original_mtime_epoch_ns'])==ref[3] and int(row['size_bytes'])==ref[2]
  assert row['original_mtime_iso_utc'].endswith('Z')
 counts[name]=len(rows)
# Git status equality outside the newly created audit directory.
recs=json.loads((O/'git_repositories.json').read_text());git=[]
for i,rec in enumerate(recs):
 q=subprocess.run(['git','--no-optional-locks','-C',rec['root'],'status','--short','--untracked-files=all'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0'))
 now=q.stdout.decode('utf-8','backslashreplace');before=rec['commands']['status']['stdout']
 def clean(txt):return [l for l in txt.splitlines() if 'PRE_TOUCH_PROVENANCE_AUDIT_20260928/' not in l]
 same=clean(now)==clean(before);git.append({'root':rec['root'],'same_status_outside_audit':same,'returncode':q.returncode})
 (O/f'git_{i:02d}_status_final_outside_audit.txt').write_text('\n'.join(clean(now))+'\n')
required=['all_files_pre_touch_20260928.tsv','PROJECT_VERSION_SNAPSHOT_PRE_TOUCH_20260928.md','FIG1C_VERSION_HISTORY_PRE_TOUCH_20260928.md','git_state_pre_touch_20260928.txt','EXISTING_AUDITS_AND_LOGS_INDEX_20260928.md']
assert all((O/p).is_file() and (O/p).stat().st_size>0 for p in required)
result={'status':'PASS' if not changes and not added and not missing and not errors and all(g['same_status_outside_audit'] for g in git) else 'REVIEW','checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'file_count':counts['all_files_pre_touch_20260928.tsv'],'directory_count':counts['directories_pre_touch_20260928.tsv'],'original_mtimes_captured':True,'mtime_size_ctime_changes':changes,'new_paths_outside_audit':added,'missing_paths':missing,'rescan_errors':errors,'atime_change_count':len(atime),'git_checks':git,'required_outputs_present':True,'scope':meta['included_roots']}
(O/'atime_observations.json').write_text(json.dumps(atime,indent=2));(O/'final_validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
