"""Recover saved artwork, changing only the requested text; never replot data."""
from pathlib import Path
import csv, difflib, hashlib, json, shutil, statistics

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'publication_figures_20261012_fig2_recovered_measured_v1'
OLD = ROOT / 'publication_figures_20260910_scratch_comparison'
CURRENT = ROOT / 'manuscript/figure2_canonical_20261004'
AUDIT = Path(__file__).resolve().parent
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))

def main():
    revision = json.loads((OLD / 'FIGURE2_REVISION.json').read_text())
    for rel, h in revision['outputs'].items():
        assert sha(OLD / rel) == h, rel
    original_inputs = json.loads((OLD / 'input_hashes.json').read_text())
    # The authority contract was intentionally replaced at the October freeze.
    checked = {}
    for name, h in original_inputs.items():
        if name.endswith('/CANONICAL_NATURE_PLANTS_FIG2.json'):
            continue
        assert sha(Path(name)) == h, name
        checked[name] = h
    for p in (CURRENT / 'source_data').glob('*.tsv'):
        assert p.read_bytes() == (OLD / 'source_data' / p.name).read_bytes(), p
    parent = Path(json.loads((CURRENT / 'previous_canonical_manifest.json').read_text())['canonical_output_root'])
    for stem in ['Fig2', 'Fig2c']:
        source = parent / ('Fig2.svg' if stem == 'Fig2' else 'panels/Fig2c.svg')
        assert source.read_bytes().replace(b'>Observed</text>', b'>Measured</text>') == (CURRENT / (stem + '.svg')).read_bytes()
    assert (OLD / 'panels/Fig2c.svg').read_bytes().replace(b'>Observed</text>', b'>Measured</text>') == (CURRENT / 'Fig2c.svg').read_bytes()
    paired = rows(OLD / 'source_data/paired_176_tracks.tsv')
    fine = rows(CURRENT / 'source_data/fig2a_per_track_metrics.tsv')
    scratch = rows(ROOT / 'publication_controls/canonical_scratch_20260909/evaluation_selected/per_track_metrics.tsv')
    assert len(paired) == len(fine) == len(scratch) == 176
    for a, b, c in zip(paired, fine, scratch):
        for field in ['index', 'identifier', 'description']:
            assert a[field] == b[field] == c[field]
        assert float(a['finetuned_pearson']) == float(b['pearson_r'])
        assert float(a['scratch_pearson']) == float(c['pearson_r'])
    bins = rows(OLD / 'histogram_bins.tsv')
    for col, count in [('finetuned_pearson','fine_tuning'), ('scratch_pearson','scratch_training')]:
        counts = [0] * len(bins)
        for row in paired:
            hits = [i for i,b in enumerate(bins) if float(b['xmin']) < float(row[col]) <= float(b['xmax'])]
            assert len(hits) == 1
            counts[hits[0]] += 1
        assert counts == [int(b[count]) for b in bins] and sum(counts) == 176
    OUT.mkdir(exist_ok=False)
    (OUT / 'panels').mkdir()
    (OUT / 'code').mkdir()
    for stem, source in [('Fig2', OLD / 'Fig2.svg'), ('Fig2c', OLD / 'panels/Fig2c.svg')]:
        before = source.read_bytes()
        assert before.count(b'>Observed</text>') == 2
        after = before.replace(b'>Observed</text>', b'>Measured</text>')
        assert after.replace(b'>Measured</text>', b'>Observed</text>') == before
        (OUT / (stem + '.svg')).write_bytes(after)
        (AUDIT / (stem + '_approved_label.diff')).write_text(''.join(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True), fromfile=str(source), tofile=str(OUT / (stem + '.svg')))))
    for stem in ['Fig2a','Fig2b']:
        shutil.copy2(OLD / 'panels' / (stem + '.svg'), OUT / 'panels' / (stem + '.svg'))
    shutil.copy2(OUT / 'Fig2c.svg', OUT / 'panels/Fig2c.svg')
    # Small exact plotted tables/code only; no arrays, weights or data duplication.
    shutil.copytree(OLD / 'source_data', OUT / 'source_data')
    for name in ['histogram_bins.tsv','statistics.json','FIGURE2_REVISION.json']:
        shutil.copy2(OLD / name, OUT / name)
    shutil.copy2(OLD / 'code/assemble_fig2_vector.R', OUT / 'code/assemble_fig2_vector.R')
    shutil.copy2(__file__, OUT / 'code/recover.py.snapshot')
    export = (ROOT / 'publication_figures_20261004_fig2c_measured_v1/export_formats.py').read_text()
    (OUT / 'export_formats.py').write_text(export)
    before = (OLD / 'Fig2.svg').read_text(); current = (CURRENT / 'Fig2.svg').read_text()
    (AUDIT / 'finalized_vs_october4.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),current.splitlines(True),fromfile=str(OLD / 'Fig2.svg'),tofile=str(CURRENT / 'Fig2.svg'))))
    result = dict(status='PASS', candidate_status='PROPOSED_NOT_CANONICAL',
        historical_source=str(OLD), regression_source=str(parent), current=str(CURRENT),
        fine_tuned_checkpoint=revision['fine_tuned_checkpoint'],
        scratch_checkpoint_sha256=revision['scratch_checkpoint_sha256'],
        paired_tracks=176, fine_tuned_median=statistics.median(float(r['finetuned_pearson']) for r in paired),
        scratch_median=statistics.median(float(r['scratch_pearson']) for r in paired),
        all_four_original_tables_byte_identical=True, independent_histogram_counts_pass=True,
        old_to_recovered_only_change='Two Observed text nodes to Measured; all other SVG bytes identical',
        october4_to_its_source_only_change='Two Observed text nodes to Measured; wrong historical source chosen',
        original_verified_inputs=checked, historical_artifacts={str(OLD / k):v for k,v in revision['outputs'].items()},
        current_artifacts={str(p):sha(p) for p in CURRENT.glob('Fig2*') if p.suffix in ['.svg','.pdf','.png']},
        unapproved_replacement_forbidden=True)
    (OUT / 'recovery_validation.json').write_text(json.dumps(result, indent=2)+'\n')
    print('PASS: exact artwork recovery, 176 paired tracks, four unchanged input tables, independently counted bins')

if __name__ == '__main__':
    main()
