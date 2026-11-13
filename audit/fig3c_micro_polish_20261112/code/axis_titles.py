"""Normalize only retained a/b axis-title fonts to the shared6pt theme role."""
import re
from theme import SIZES

def normalize_axis_titles(root):
    rows=[]
    names={'A. lyrata (young leaf)','A. thaliana','Scaffold 4:21.90–21.95 Mb'}
    for n in root.iter():
        if not n.tag.endswith('text'):continue
        text=''.join(n.itertext())
        legacy=text in ["Pearson's ",'r'] and 'rotate(-90' in n.get('transform','')
        vertical_group=text in {'Active','Context-dependent','Repressive'} and 'rotate(-90' in n.get('transform','')
        if text not in names and not legacy and not vertical_group:continue
        value=n.get('font-size');match=re.search(r'font-size:\s*([\d.]+)',n.get('style',''))
        before=float(value or match[1]);after=SIZES['AXIS_TITLE_SIZE']
        if abs(before-after)<1e-12:continue
        assert abs(before-6.02)<1e-12,'Unexpected original axis-title typography'
        old=dict(n.attrib)
        if value is not None:n.set('font-size',f'{after:g}')
        else:n.set('style',re.sub(r'(font-size:\s*)[\d.]+px',lambda m:m[1]+f'{after:g}px',n.get('style')))
        # Keep native glyph width proportional to its font size, preserving anchors.
        if n.get('textLength'):
            length=float(n.get('textLength').removesuffix('px'))
            n.set('textLength',f'{length*after/before:.8f}px')
        rows.append(dict(text=text,before_pt=before,after_pt=after,old_attributes=old,new_attributes=dict(n.attrib)))
    return rows
