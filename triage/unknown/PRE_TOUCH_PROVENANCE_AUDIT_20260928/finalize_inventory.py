import sqlite3,csv,json,datetime,collections
from pathlib import Path
O=Path(__file__).resolve().parent
c=sqlite3.connect('file:'+str(O/'snapshot.sqlite')+'?mode=ro',uri=True)
def iso(ns):
 sec,nano=divmod(ns,10**9);return datetime.datetime.fromtimestamp(sec,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S')+f'.{nano:09d}Z'
headers=['absolute_path','relative_path_from_scratch_root','filename','extension','size_bytes','original_mtime_epoch_ns','original_mtime_iso_utc','directory','sha256','checksum_status','inside_git_repository','git_repository_root','git_tracked_status','entry_type','symlink_target','original_atime_epoch_ns','original_ctime_epoch_ns','inode','device','mode','uid','gid']
for directories,name in [(False,'all_files_pre_touch_20260928.tsv'),(True,'directories_pre_touch_20260928.tsv')]:
 with (O/name).open('w') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(headers)
  for row in c.execute('select * from entries where type '+('=' if directories else '!=')+' ? order by path',('directory',)):
   path,rel,n,ext,size,mt,at,ct,di,kind,link,ino,dev,mode,uid,gid,sha,hs,gr,gs=row
   w.writerow([path,rel,n,ext,size,mt,iso(mt),di,sha,hs,bool(gr),gr,gs,kind,link,at,ct,ino,dev,mode,uid,gid])
m=json.loads((O/'scan_metadata.json').read_text());m['files']=c.execute('select count(*) from entries where type!=?',('directory',)).fetchone()[0];m['directories']=c.execute('select count(*) from entries where type=?',('directory',)).fetchone()[0];m['hash_status_counts']=dict(c.execute('select hash_status,count(*) from entries where type!=? group by hash_status',('directory',)))
m['inventory_export_note']='Final exports separate file and directory rows with bound SQL parameters; original metadata database unchanged. Initial export counted directories as files because SQLite resolved a double-quoted directory token as the directory column; final TSVs and counts corrected from original snapshot.'
(O/'scan_metadata.json').write_text(json.dumps(m,indent=2));print(m['files'],m['directories'],m['hash_status_counts'])
