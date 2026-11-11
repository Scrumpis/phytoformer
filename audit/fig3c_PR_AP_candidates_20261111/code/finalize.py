"""Bounded PDF-font/preservation checks for the new presentation candidates."""
from pathlib import Path
from io import BytesIO
import csv,hashlib,json,re,zlib
import numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
H=Path(__file__).resolve().parents[1];R=H.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def outlines(font,names):
    gs=font.getGlyphSet();out=set()
    for name in names:
        pen=DecomposingRecordingPen(gs);gs[name].draw(pen)
        if pen.value:out.add(repr(pen.value))
    return out
def font_identity(path):
    expected={}
    # All source glyphs, rather than trusting PDF subset-font alias names.
    for name in ['arial.ttf','ArialBold.ttf']:
        ft=TTFont(R/'plots'/name);expected[name]=outlines(ft,set(ft.getBestCmap().values())|{ft.getGlyphOrder()[0]})
    data=path.read_bytes();objects={int(m[1]):m[2] for m in re.finditer(rb'(\d+) 0 obj\s*(.*?)\s*endobj',data,re.S)}
    refs=sorted(set(map(int,re.findall(rb'/FontFile2\s+(\d+) 0 R',data))));assert refs
    rows=[]
    for ref in refs:
        obj=objects[ref];body=re.search(rb'stream\r?\n(.*?)\r?\nendstream',obj,re.S)[1]
        if b'/FlateDecode' in obj:body=zlib.decompress(body)
        ft=TTFont(BytesIO(body));actual=outlines(ft,ft.getGlyphOrder())
        matches={name:len(actual&forms) for name,forms in expected.items()};best=max(matches,key=matches.get)
        assert actual and matches[best]==len(actual),(path,ref,matches,len(actual))
        rows.append(dict(font_stream=ref,matched_source=best,nonempty_glyphs=len(actual),all_outlines_identical=True))
    return rows
def main():
    assert json.loads((H/'verification/NUMERICAL_CHECK.json').read_text())['status']=='PASS'
    assert json.loads((H/'verification/FIGURE_CHECK.json').read_text())['status']=='PASS'
    with (H/'source_data/TRACK_INVENTORY.tsv').open(newline='') as f:inventory=list(csv.DictReader(f,delimiter='\t'))
    cohorts=[]
    for m in ['H3K4me3','H3K27me3']:
        z=np.load(H/f'source_data/{m}_INDEPENDENT_SCORES.npz')
        expected={int(r['channel_index']) for r in inventory if r['histone_mark']==m and r['eligible']=='true'}
        assert set(map(int,z['channels']))==expected
        cohorts.append(dict(mark=m,all_eligible_channels_present=True,channels=len(expected),groups=len(set(z['groups']))))
    ref=np.asarray(Image.open(H/'verification/source_pdf150.png').convert('RGBA'))
    y=(np.arange(ref.shape[0])+.5)/(150/72);x=(np.arange(ref.shape[1])+.5)/(150/72);outside=(x[None,:]<354)|(y[:,None]<140)
    rows=[]
    for kind in ['PR','AP']:
        a=np.asarray(Image.open(H/f'verification/Fig3_{kind}_pdf150.png').convert('RGBA'));assert a.shape==ref.shape
        changed=int(np.any(a!=ref,axis=2)[outside].sum());assert changed==0,(kind,changed)
        for stem in [f'Fig3_{kind}',f'Fig3c_{kind}',f'Fig3c_{kind}_inset']:
            p=H/'figures'/(stem+'.pdf');rows.append(dict(file=p.name,font_identity=font_identity(p),sha256=sha(p),pixels_changed_outside_c=changed))
    seals=[]
    for rel in ['revalidation/fig3c_enrichment_frozen_style_v26_20261107','audit/fig3c_lollipop_redesign_20261110','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22','audit/fig3c_annotation_enrichment_layout_20261110','audit/fig3c_regional_schematic_AP_20261111','audit/fig3c_genomic_minischematics_AP_20261111','audit/fig3c_track_style_refinement_20261111','audit/fig3c_paired_tracks_AP_20261111','audit/fig3c_minimal_layout_comparison_20261111']:
        folder=R/rel;n=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected,(folder,name);n+=1
        seals.append(dict(package=rel,files=n,status='PASS'))
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(dict(status='PASS',cohorts=cohorts,PDFs=rows,protected_seals=seals,
        native_alias_quirk='Inherited Cairo subset-name alias issue; actual glyph contours independently match Arial'),indent=2)+'\n')
    print('PASS all6PDFs exact Arial; a/b pixel-identical; complete donor cohorts; ten prior seals intact')
if __name__=='__main__':main()
