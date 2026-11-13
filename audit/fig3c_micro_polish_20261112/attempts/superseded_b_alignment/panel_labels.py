"""Optically align the b/c ink tops without moving panel b's content."""
from pathlib import Path
import re
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'}

def align_panel_b(root):
    b=next(n for n in root.iter() if n.tag.endswith('text') and ''.join(n.itertext())=='b')
    c=root.find('.//s:g[@id="revised_panel_c"]/s:text[@id="panel_c"]',NS)
    assert c is not None
    point=float(re.search(r'font-size:\s*([\d.]+)',b.get('style'))[1])
    assert point==float(c.get('font-size'))==7
    f=TTFont(R/'plots/ArialBold.ttf');gs=f.getGlyphSet();units=f['head'].unitsPerEm
    tops={}
    for char in ['a','b','c']:
        p=BoundsPen(gs);gs[f.getBestCmap()[ord(char)]].draw(p)
        tops[char]=p.bounds[3]*point/units
    before=float(b.get('y'));c_baseline=140+float(c.get('y'))
    desired_top=c_baseline-tops['c'];after=desired_top+tops['b']
    b.set('y',str(after))
    return dict(method='Arial Bold outline ink-top alignment; original b/c baselines were already equal',
        original_b_y_pt=before,final_b_y_pt=after,b_shift_pt=after-before,
        fixed_c_global_baseline_pt=c_baseline,final_b_c_ink_top_pt=desired_top,
        ink_ascent_pt=tops,old_b_ink_top_pt=before-tops['b'],font_size_pt=point,
        b_contents_moved=False,a_c_tags_unchanged=True)
