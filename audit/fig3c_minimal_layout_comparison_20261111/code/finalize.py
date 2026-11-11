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
    y=(np.arange(ref.shape[0])+.5)/(150/72);x=(np.arange(ref.shape[1])+.5)/(150/72);outside=(x[None,:]<354)|(y[:,None]<140)
    rows=[]
    for layout in ['A','B']:
        arr=np.asarray(Image.open(H/f'verification/Fig3_{layout}_pdf150.png').convert('RGBA'));assert arr.shape==ref.shape
        changed=int(np.any(arr!=ref,axis=2)[outside].sum());assert changed==0,(layout,changed)
        for kind in ['Fig3','Fig3c']:
            p=H/f'figures/{kind}_{layout}.pdf';rows.append(dict(file=p.name,sha256=sha(p),font_identity=font_identity(p),changed_pixels_outside_c_PDF150=changed))
    seals=[]
    for rel in ['revalidation/fig3c_enrichment_frozen_style_v26_20261107','audit/fig3c_lollipop_redesign_20261110','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22','audit/fig3c_annotation_enrichment_layout_20261110','audit/fig3c_regional_schematic_AP_20261111','audit/fig3c_genomic_minischematics_AP_20261111','audit/fig3c_track_style_refinement_20261111','audit/fig3c_paired_tracks_AP_20261111']:
        folder=R/rel;n=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected,(folder,name);n+=1
        seals.append(dict(package=rel,files=n,status='PASS'))
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(dict(status='PASS',PDFs=rows,protected_seals=seals,actual_glyph_outlines_match_Arial=True,
        no_scientific_evaluation=True,native_alias_quirk='Inherited subset aliases; actual Arial glyph contours verified'),indent=2)+'\n')
    print('PASS all4PDF fonts/a-b pixels; nine prior seals intact')
if __name__=='__main__':main()
