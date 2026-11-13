"""Align b's left anchor with a; preserve the already aligned b/c baselines."""
NS={'s':'http://www.w3.org/2000/svg'}

def align_panel_b(root):
    a=next(n for n in root.iter() if n.tag.endswith('text') and ''.join(n.itertext())=='a')
    b=next(n for n in root.iter() if n.tag.endswith('text') and ''.join(n.itertext())=='b')
    c=root.find('.//s:g[@id="revised_panel_c"]/s:text[@id="panel_c"]',NS)
    assert c is not None
    before=dict(b.attrib);target=float(a.get('x'))
    b.set('x',str(target))
    assert b.get('y')==before['y']
    assert float(b.get('y'))==140+float(c.get('y'))
    return dict(method='User correction: b/c vertical placement was correct; align b left anchor with a',
        original_b_x_pt=float(before['x']),final_b_x_pt=target,b_shift_x_pt=target-float(before['x']),
        original_b_y_pt=float(before['y']),final_b_y_pt=float(b.get('y')),b_shift_y_pt=0,
        a_x_pt=target,b_c_baseline_pt=float(b.get('y')),b_contents_moved=False,a_c_tags_unchanged=True)
