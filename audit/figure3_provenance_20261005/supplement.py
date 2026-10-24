from pathlib import Path
exec(Path('audit/figure3_provenance_20261005/audit.py').read_text().split('files=set(); summaries=[]')[0])
import xml.etree.ElementTree as ET
inv=read(OUT/'file_inventory.tsv'); paths={r['path'] for r in inv}; checks=[]
def add(p):
 if p.is_file() and str(p) not in paths:
  st=p.stat();inv.append(dict(path=str(p),bytes=st.st_size,mtime_utc=datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat(),sha256=sha(p)));paths.add(str(p))
# Record all local/copy implementations, all input fields, and extra enrichment result formats.
implementations=[];extra=[];candidates=[]
for root in [REPO/'annotation',REPO/'plots',REPO/'revalidation',AL]:
 for p in root.rglob('*'):
  if not p.is_file():continue
  if p.suffix in ['.py','.R','.sh']:
   try:s=p.read_text()
   except Exception:continue
   if any(x in s for x in ['fold_enrichment','expected_overlap','compute_peak_metrics']):
    implementations.append(dict(path=str(p),sha256=sha(p),role='plot/assembly' if p.suffix=='.R' else 'calculation/wrapper/audit'));add(p)
  elif p.suffix in ['.tsv','.csv'] and ('rank' in p.name or 'metric' in p.name or 'summary' in p.name or 'enrich' in p.name):
   try:
    with open(p) as f:header=f.readline()
    if 'enrichment' in header and not p.name.endswith('.summary.tsv'):
     add(p);extra.append(dict(path=str(p),columns=header.strip()))
   except Exception:pass
write('enrichment_implementations.tsv',list({r['path']:r for r in implementations}.values()));write('other_enrichment_tables.tsv',extra)
# Verify independent BED membership/counts for both plotted result sets.
for root in [OLD/'retrieval',NEW/'retrieval_test']:
 for p in sorted(root.glob('*.summary.tsv')):
  r=read(p)[0];prefix=str(p)[:-len('.summary.tsv')]
  sets=[]
  for suffix in ['true_peak_bins','predicted_peak_bins','overlapping_peak_bins']:
   bp=Path(prefix+'.'+suffix+'.bed');add(bp)
   with open(bp) as f:sets.append(set(tuple(line.split()[:3]) for line in f if line.strip() and not line.startswith('#')))
  a,b,o=sets
  checks.append(dict(file=str(p),true_count=len(a),predicted_count=len(b),overlap_count=len(o),true_matches=len(a)==int(r['n_true_peak_bins']),predicted_matches=len(b)==int(r['n_predicted_peak_bins']),intersection_matches=(a&b)==o,overlap_matches=len(o)==int(r['n_overlap_bins'])))
assert all(r[k] for r in checks for k in ['true_matches','predicted_matches','intersection_matches','overlap_matches'])
write('enrichment_bed_validation.tsv',checks)
# Check inherited lower artwork structurally, without rendering or executing builders.
orig=ET.parse(HEAT/'inputs/current_Fig3.svg').getroot();composite=ET.parse(HEAT/'Fig3_heatmap_candidate.svg').getroot()
embedded=[x for x in composite.iter() if x is not composite and x.tag.endswith('svg')][-1]
assert [ET.tostring(x) for x in orig]==[ET.tostring(x) for x in embedded]
checks2={'lower_svg_children_identical_to_archived_Sept4':True,'archived_svg_matches_Sept4_source':sha(HEAT/'inputs/current_Fig3.svg')==sha(NEW/'figure/Fig3.svg'),'c_summary_bed_checks':len(checks),'all_bed_checks_pass':True}
assert checks2['archived_svg_matches_Sept4_source']
for root in [NEW/'figure',REPO/'revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831']:
 for p in root.iterdir():
  if p.is_file():add(p)
for p in [HEAT/'Fig3_heatmap_candidate.svg',HEAT/'provenance.json',REPO/'publication_figures_20261004_fig3a_metadata_heatmap_v1/provenance.json',OLD/'retrieval/track_contract.tsv',NEW/'channel_selection_validation.tsv',AL/'revalidation/figure3_target_preprocessing_20260831/canonical_observed_bigwigs_exact_extremeclip/canonical_observed_targets.tsv']:add(p)
# Validate expected hashes for source BWs actually read; distinguish provenance claims from direct matches.
for manifest in [AL/'revalidation/figure3_canonical_20260826/provenance/prediction_bigwigs.sha256',NEW/'provenance/prediction_bigwigs.sha256']:
 for line in manifest.read_text().splitlines():
  h,p=line.split(maxsplit=1);p=p.strip()
  if p in paths:checks2[p]={'recorded_sha256':h,'current_sha256':next(x['sha256'] for x in inv if x['path']==p),'match':h==next(x['sha256'] for x in inv if x['path']==p)}
write('file_inventory.tsv',sorted(inv,key=lambda r:r['path']));(OUT/'supplemental_checks.json').write_text(json.dumps(checks2,indent=2));print(json.dumps(checks2,indent=2));print('implementations',len(implementations),'extra tables',len(extra),'inventory',len(inv))
