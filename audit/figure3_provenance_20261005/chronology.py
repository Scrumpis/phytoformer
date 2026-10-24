from pathlib import Path
import csv,json
root=Path(__file__).resolve().parent
with open(root/'file_inventory.tsv') as f:inv=list(csv.DictReader(f,delimiter='\t'))
by={r['path']:r for r in inv};matches=[]
with open('PRE_TOUCH_PROVENANCE_AUDIT_20260928/all_files_pre_touch_20260928.tsv') as f:
 for r in csv.DictReader(f,delimiter='\t'):
  if r['absolute_path'] in by:
   v=by[r['absolute_path']];matches.append({'path':r['absolute_path'],'pre_touch_mtime':r['original_mtime_iso_utc'],'current_mtime':v['mtime_utc'],'pre_touch_bytes':r['size_bytes'],'current_bytes':v['bytes'],'size_same':int(r['size_bytes'])==int(v['bytes']),'pre_touch_sha256':r['sha256'],'current_sha256':v['sha256'],'hash_matches_when_recorded':r['sha256']==v['sha256'] if len(r['sha256'])==64 else 'not recorded'})
with open(root/'pre_touch_comparison.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=matches[0].keys(),delimiter='\t');w.writeheader();w.writerows(matches)
print('matched',len(matches),'recorded hashes',sum(len(r['pre_touch_sha256'])==64 for r in matches),'hash mismatches',sum(r['hash_matches_when_recorded'] is False for r in matches),'size mismatches',sum(not r['size_same'] for r in matches))
for r in matches:
 if r['path'].endswith('rankings.tsv') and ('canonical_targets_20260831' in r['path'] or 'canonical_ath_checkpoint_20260904_v2/evaluation_whole_genome' in r['path']):print(r)
