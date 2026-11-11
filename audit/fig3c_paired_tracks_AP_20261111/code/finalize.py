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
    assert json.loads((H/'verification/VALIDATION.json').read_text())['status']=='PASS'
    ref=np.asarray(Image.open(H/'verification/source_pdf150.png').convert('RGBA'))
    actual=np.asarray(Image.open(H/'verification/Fig3_pdf150.png').convert('RGBA'));assert actual.shape==ref.shape
    y=(np.arange(ref.shape[0])+.5)/(150/72);x=(np.arange(ref.shape[1])+.5)/(150/72);outside=(x[None,:]<354)|(y[:,None]<140)
    changed=int(np.any(actual!=ref,axis=2)[outside].sum());assert changed==0,changed
    pdfs=[]
    for stem in ['Fig3','Fig3c']:
        path=H/'figures'/(stem+'.pdf');pdfs.append(dict(file=path.name,sha256=sha(path),font_identity=font_identity(path)))
    seals=[]
    for rel in ['revalidation/fig3c_enrichment_frozen_style_v26_20261107','audit/fig3c_lollipop_redesign_20261110','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22','audit/fig3c_annotation_enrichment_layout_20261110','audit/fig3c_regional_schematic_AP_20261111','audit/fig3c_genomic_minischematics_AP_20261111','audit/fig3c_track_style_refinement_20261111']:
        folder=R/rel;n=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected,(folder,name);n+=1
        seals.append(dict(package=rel,files=n,status='PASS'))
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(dict(status='PASS',PDFs=pdfs,changed_pixels_outside_c_PDF150=changed,
        protected_seals=seals,actual_glyph_outlines_match_Arial=True,no_new_scientific_evaluation=True,
        native_Cairo_alias_quirk='Subset aliases inherited from the original export path; actual embedded contours match supplied Arial'),indent=2)+'\n')
    print('PASS both PDFs embed exact Arial contours; actual PDF150dpi a/b unchanged; eight prior package seals intact')
if __name__=='__main__':main()
