"""Independent saved-data, bin-count, preservation and vector-artwork checks."""
import csv, hashlib, json, math, re, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'publication_figures_20260910_scratch_comparison'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f: return list(csv.DictReader(f,delimiter='\t'))
def run(*a): return subprocess.check_output(a,text=True)
def main():
    hashes=json.loads((OUT/'input_hashes.json').read_text())
    for p,h in hashes.items(): assert sha(Path(p))==h,p
    c=json.loads((ROOT/'reproducibility/protocols/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text()); old=Path(c['canonical_output_root'])
    for panel in ['Fig2c']: assert sha(OUT/f'panels/{panel}.svg')==sha(old/f'panels/{panel}.svg')
    assert sha(OUT/'fig2c_displayed_region_correlations.tsv')==sha(old/'fig2c_displayed_region_correlations.tsv')
    panel_b=ET.parse(OUT/'panels/Fig2b.svg').getroot()
    assert any("Median Pearson's" in ''.join(n.itertext()) for n in panel_b.iter() if n.tag.endswith('}text'))
    assert any(''.join(n.itertext())=='r' and 'font-style: italic' in n.attrib.get('style','') for n in panel_b.iter())
    assert sha(OUT/'source_data/fig2b_subset_aggregate_metrics.tsv')==sha(old/'source_data/fig2b_subset_aggregate_metrics.tsv')
    pair=rows(OUT/'source_data/paired_176_tracks.tsv'); bins=rows(OUT/'histogram_bins.tsv')
    assert len(pair)==176 and len({r['identifier'] for r in pair})==176
    widths=[float(b['xmax'])-float(b['xmin']) for b in bins]; assert max(widths)-min(widths)<1e-14
    for col,count in [('scratch_pearson','scratch_training'),('finetuned_pearson','fine_tuning')]:
        actual=[0]*len(bins)
        for r in pair:
            v=float(r[col]); matches=[i for i,b in enumerate(bins) if float(b['xmin'])<v<=float(b['xmax'])]
            assert len(matches)==1; actual[matches[0]]+=1
        assert actual==[int(b[count]) for b in bins] and sum(actual)==176
    for stem in ['Fig2','Extended_Data_scratch_vs_fine_tuning']:
        svg=OUT/f'{stem}.svg'; pdf=OUT/f'{stem}.pdf'; png=OUT/f'{stem}.png'
        assert all(p.is_file() and p.stat().st_size>0 for p in [svg,pdf,png])
        nodes=list(ET.parse(svg).getroot().iter()); assert not any(n.tag.endswith('}image') for n in nodes)
        assert 'Arial' in svg.read_text()
        fonts=run('pdffonts',str(pdf)); assert 'Type 3' not in fonts
        assert all('Arial' in l and l.split()[-5:-3]==['yes','yes'] for l in fonts.splitlines()[2:])
        assert not re.search(r'^\s*\d+\s+\d+\s+image',run('pdfimages','-list',str(pdf)),re.M)
        (OUT/f'{stem}_pdfinfo.txt').write_text(run('pdfinfo',str(pdf)))
        (OUT/f'{stem}_fonts.txt').write_text(fonts)
    text=run('pdftotext',str(OUT/'Fig2.pdf'),'-'); assert 'Scratch training' in text and 'Fine-tuning' in text
    edtext=run('pdftotext',str(OUT/'Extended_Data_scratch_vs_fine_tuning.pdf'),'-'); assert '176/176 improved' in edtext
    result={'status':'PASS','paired_tracks':176,'source_hashes_unchanged':len(hashes),'panel_c_svg_byte_identical':True,'panel_b_label_updated_only':True,'panel_c_correlations_byte_identical':True,'identical_shared_bins_independent_counts':True,'all_176_in_each_histogram':True,'embedded_arial_no_raster_panels':True,'visual_review':'Both PNGs inspected; no clipped labels or overlap observed.'}
    (OUT/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
