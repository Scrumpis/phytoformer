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
