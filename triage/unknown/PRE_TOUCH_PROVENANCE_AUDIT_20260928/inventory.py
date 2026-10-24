import os,sys,stat,sqlite3,json,time,datetime,hashlib,subprocess,csv,collections
from pathlib import Path
OUT=Path(__file__).resolve().parent;BASE=Path('/mnt/gs21/scratch/john7932')
names=['enformer','phytoformer','test_phytoformer','npz_alyrata_track0','npz_alyrata_track1','npz_athaliana_zeroshot_alyrata','npz_human_athaliana_zeroshot','old_cache','codex_audit_runs','logs']
roots=[BASE/n for n in names if (BASE/n).exists()]
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
db=sqlite3.connect(OUT/'snapshot.sqlite');db.execute('create table entries(path text primary key, relative text, name text, extension text, size integer, mtime_ns integer, atime_ns integer, ctime_ns integer, directory text, type text, link_target text, inode integer, device integer, mode text, uid integer, gid integer, sha256 text default "", hash_status text default "pending", git_root text default "", git_status text default "not_in_repository")')
errors=[];repos=set();count=0
stack=list(roots)
while stack:
 p=stack.pop()
 if p==OUT:continue
 try:
  s=p.lstat();kind='directory' if stat.S_ISDIR(s.st_mode) else 'file' if stat.S_ISREG(s.st_mode) else 'symlink' if stat.S_ISLNK(s.st_mode) else 'special'
  target=os.readlink(p) if kind=='symlink' else ''
  db.execute('insert into entries(path,relative,name,extension,size,mtime_ns,atime_ns,ctime_ns,directory,type,link_target,inode,device,mode,uid,gid) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(str(p),str(p.relative_to(BASE)),p.name,p.suffix,s.st_size,s.st_mtime_ns,s.st_atime_ns,s.st_ctime_ns,str(p.parent),kind,target,s.st_ino,s.st_dev,oct(s.st_mode),s.st_uid,s.st_gid));count+=1
  if p.name=='.git':repos.add(str(p.parent))
  if kind=='directory':
   with os.scandir(p) as it:stack.extend(Path(e.path) for e in it)
 except Exception as e:errors.append({'path':str(p),'operation':'lstat/scandir','error':str(e)})
 if count%10000==0:db.commit();print('Metadata entries:',count,flush=True)
db.commit();print('Metadata complete:',count,'repositories:',len(repos),flush=True)
meta={'started_utc':start,'metadata_finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scratch_root':str(BASE),'included_roots':[str(p) for p in roots],'excluded_audit_root':str(OUT),'other_top_level_entries_excluded':[str(p) for p in BASE.iterdir() if p.name not in names],'symlink_policy':'lstat links; do not follow/recurse targets','scan_errors':errors,'repositories':sorted(repos),'entries':count}
(OUT/'scan_metadata.json').write_text(json.dumps(meta,indent=2));(OUT/'scan_errors.json').write_text(json.dumps(errors,indent=2))
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0');gitrecords=[]
def git(root,args):
 q=subprocess.run(['git','-C',root,'--no-optional-locks']+args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 return q.returncode,q.stdout,q.stderr
with (OUT/'git_state_pre_touch_20260928.txt').open('w') as log:
 for n,root in enumerate(sorted(repos,key=len)):
  record={'root':root,'commands':{}}
  log.write('\n'+'='*80+'\nREPOSITORY '+root+'\n')
  for name,args in [('branch',['branch','--show-current']),('commit',['rev-parse','HEAD']),('latest',['log','-1','--format=%H%n%aI%n%cI%n%s']),('status',['status','--short','--untracked-files=all']),('history',['log','-100','--date=iso-strict','--format=%H%x09%aI%x09%cI%x09%s'])]:
   code,o,e=git(root,args);txt=o.decode('utf-8','backslashreplace');err=e.decode('utf-8','backslashreplace');record['commands'][name]={'returncode':code,'stdout':txt,'stderr':err};log.write('\n$ git '+' '.join(args)+'\n'+txt+err)
  code,o,e=git(root,['ls-files','-z']);tracked=set(os.fsdecode(v) for v in o.split(b'\0') if v)
  code,un,e=git(root,['ls-files','--others','--exclude-standard','-z']);untracked=set(os.fsdecode(v) for v in un.split(b'\0') if v)
  code,ig,e=git(root,['ls-files','--others','--ignored','--exclude-standard','-z']);ignored=set(os.fsdecode(v) for v in ig.split(b'\0') if v)
  record.update(tracked_count=len(tracked),untracked_count=len(untracked),ignored_count=len(ignored))
  with (OUT/f'git_{n:02d}_file_status.tsv').open('w') as f:
   w=csv.writer(f,delimiter='\t');w.writerow(['repository','relative_path','status'])
   for status,paths in [('tracked',tracked),('untracked',untracked),('ignored_untracked',ignored)]:
    for rel in sorted(paths):w.writerow([root,rel,status])
  paths=db.execute('select path,type from entries where path=? or path like ?',(root,root+'/%')).fetchall()
  for path,kind in paths:
   rel=os.path.relpath(path,root)
   status='git_internal' if rel=='.git' or rel.startswith('.git/') else 'tracked' if rel in tracked else 'untracked' if rel in untracked else 'ignored_untracked' if rel in ignored else 'directory' if kind=='directory' else 'unclassified'
   db.execute('update entries set git_root=?,git_status=? where path=?',(root,status,path))
  gitrecords.append(record);db.commit()
(OUT/'git_repositories.json').write_text(json.dumps(gitrecords,indent=2))
print('Git snapshots complete',flush=True)
# Read content with O_NOATIME. Do not fall back to reads that may update access time.
MAX=16*1024**2;BUDGET=8*1024**3;used=0;hashed=0
priority=lambda p: 0 if any(k in p.lower() for k in ['fig1','figure1','publication_status','canonical','audit.md']) else 1 if Path(p).suffix.lower() in ['.md','.json','.yaml','.yml','.py','.r','.sh','.txt','.svg','.pdf'] else 2
files=db.execute('select path,size,mtime_ns,type from entries where type != "directory"').fetchall();files.sort(key=lambda r:(priority(r[0]),r[1]))
cache={}
for path,size,mtime,kind in files:
 if kind!='file':db.execute('update entries set hash_status=? where path=?',('not_regular_file',path));continue
 if size>MAX:db.execute('update entries set hash_status=? where path=?',('skipped_due_to_size_gt_16MiB',path));continue
 if used+size>BUDGET:db.execute('update entries set hash_status=? where path=?',('skipped_total_hash_budget_8GiB',path));continue
 try:
  fd=os.open(path,os.O_RDONLY|os.O_NOATIME|os.O_NOFOLLOW)
  with os.fdopen(fd,'rb') as f:
   before=os.fstat(f.fileno());h=hashlib.sha256()
   while True:
    chunk=f.read(1024*1024)
    if not chunk:break
    h.update(chunk)
   after=os.fstat(f.fileno())
  stable=before.st_mtime_ns==mtime==after.st_mtime_ns and before.st_size==size==after.st_size
  status='hashed_sha256' if stable else 'changed_during_scan_or_hash'
  db.execute('update entries set sha256=?,hash_status=? where path=?',(h.hexdigest(),status,path));used+=size;hashed+=1
 except Exception as e:db.execute('update entries set hash_status=? where path=?',('read_error_noatime:'+str(e),path))
 if hashed%5000==0:db.commit();print('Hashed:',hashed,'bytes:',used,flush=True)
db.commit()
def iso(ns):
 sec,nano=divmod(ns,10**9);return datetime.datetime.fromtimestamp(sec,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S')+f'.{nano:09d}Z'
headers=['absolute_path','relative_path_from_scratch_root','filename','extension','size_bytes','original_mtime_epoch_ns','original_mtime_iso_utc','directory','sha256','checksum_status','inside_git_repository','git_repository_root','git_tracked_status','entry_type','symlink_target','original_atime_epoch_ns','original_ctime_epoch_ns','inode','device','mode','uid','gid']
for directories,name in [(False,'all_files_pre_touch_20260928.tsv'),(True,'directories_pre_touch_20260928.tsv')]:
 with (OUT/name).open('w') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(headers)
  for row in db.execute('select * from entries where type '+('=' if directories else '!=')+' "directory" order by path'):
   path,rel,n,ext,size,mt,at,ct,di,kind,link,ino,dev,mode,uid,gid,sha,hs,gr,gs=row
   w.writerow([path,rel,n,ext,size,mt,iso(mt),di,sha,hs,bool(gr),gr,gs,kind,link,at,ct,ino,dev,mode,uid,gid])
meta.update(finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=db.execute('select count(*) from entries where type!="directory"').fetchone()[0],directories=db.execute('select count(*) from entries where type="directory"').fetchone()[0],hashed_files=hashed,hashed_bytes=used,hash_policy={'max_per_file':MAX,'max_total':BUDGET,'noatime':True},hash_status_counts=dict(db.execute('select hash_status,count(*) from entries where type!="directory" group by hash_status')))
(OUT/'scan_metadata.json').write_text(json.dumps(meta,indent=2));db.close();print(json.dumps(meta,indent=2),flush=True)
