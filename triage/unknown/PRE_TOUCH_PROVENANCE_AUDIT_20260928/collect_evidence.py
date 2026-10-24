import os,json,hashlib,subprocess,csv,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;repo=O.parent

def read(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOATIME|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb') as f:return f.read()

def preserve(p):
 p=Path(p);data=read(p);dest=O/'evidence'/str(p).lstrip('/');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 return {'source':str(p),'snapshot':str(dest.relative_to(O)),'sha256':hashlib.sha256(data).hexdigest(),'original_mtime_ns':p.stat().st_mtime_ns}
records=[]
for p in repo.glob('PUBLICATION*'):
 if p.is_file():records.append(preserve(p))
for root in list(repo.glob('publication_figures*'))+list(repo.glob('publication_tables*')):
 for p in root.rglob('*'):
  if p.is_file() and p.name!='.uuid' and (p.suffix.lower() in ['.md','.r','.py','.sh','.json','.yaml'] or p.name in ['SHA256SUMS','OUTPUT_SHA256SUMS.txt']) and p.stat().st_size<16*1024**2:records.append(preserve(p))
for rel in ['audit/FIG1_NULL_OVERLAY_AND_LABEL_REFINEMENT_20260904.md','audit/fig1c/AUDIT_FIG1C.md','audit/fig1c_stats/MANUSCRIPT_FIG1C_AMENDMENTS.md','plots/README.md','revalidation/FIGURE_PRODUCTION_STANDARD.md','revalidation/run_fig1_canonical_figure.sh','revalidation/prepare_fig1_canonical_panels.py','plots/assemble_fig1_vector.R','plots/fig1c_best_match_categories.R','revalidation/run_fig3_final_canonical_checkpoint.sh']:
 p=repo/rel
 if p.exists():records.append(preserve(p))
for root in [repo/'revalidation/figure2_publication',repo/'revalidation/figure3_target_preprocessing',repo/'publication_audit/tfr_cross_figure_audit']:
 for p in root.iterdir():
  if p.is_file() and p.suffix.lower() in ['.md','.json'] and p.stat().st_size<16*1024**2:records.append(preserve(p))
# Git content records: read-only, optional index refresh disabled.
repos=json.loads(read(O/'git_repositories.json'))
for i,rec in enumerate(repos):
 root=rec['root'];env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0')
 cmds={'all_history':['log','--all','--date=iso-strict','--format=%H%x09%aI%x09%cI%x09%an%x09%s','--name-status'],'refs':['show-ref','--head'],'reflog':['reflog','show','--all','--date=iso-strict'],'tracked_changes':['diff','--no-ext-diff','--no-textconv','--binary','HEAD'],'staged_changes':['diff','--no-ext-diff','--no-textconv','--binary','--cached'],'fig1_history':['log','--all','--date=iso-strict','--format=%H%x09%aI%x09%cI%x09%s','--name-status','--','plots/*fig1*','revalidation/*fig1*','audit/*fig1*','PUBLICATION_STATUS.md']}
 for name,args in cmds.items():
  p=subprocess.run(['git','--no-optional-locks','-C',root]+args,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  (O/f'git_{i:02d}_{name}.txt').write_bytes(p.stdout+b'\nSTDERR\n'+p.stderr)
(O/'evidence_index.json').write_text(json.dumps(records,indent=2));print('Preserved evidence files:',len(records))
# Relevant text excerpts for inspection, no guessed source authority.
for p in [repo/'PUBLICATION_STATUS.md',repo/'revalidation/run_fig3_final_canonical_checkpoint.sh']:
 txt=read(p).decode(errors='replace');lines=txt.splitlines()
 for i,l in enumerate(lines):
  if (p.suffix=='.sh' and any(k in l for k in ['ROOT=','root=','checkpoint','canonical'])) or (p.suffix=='.md' and l.startswith('## ') and any(k in l.lower() for k in ['figure 1','figure 2','figure 3','manuscript','canonical','scratch'])):print(str(p),i+1,l)
