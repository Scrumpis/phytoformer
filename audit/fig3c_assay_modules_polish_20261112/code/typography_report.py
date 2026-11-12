"""Record actual old/new c fonts and equivalent a/b text roles from assembled SVG."""
from pathlib import Path
import csv,json,re
import xml.etree.ElementTree as E
from theme import ROLE_SIZE,SIZES
H=Path(__file__).resolve().parents[1];NS={'s':'http://www.w3.org/2000/svg'}

def size(n):
    return float(n.get('font-size') or re.search(r'font-size:\s*([\d.]+)',n.get('style',''))[1])

def main():
    old=E.parse(H/'source_data/PREVIOUS_PANEL.svg').getroot()
    new=E.parse(H/'figures/Fig3c.svg').getroot()
    base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    examples=[]
    for child in base:
        if child.get('id')=='revised_panel_c':continue
        examples.extend(child.findall('.//s:text',NS))
        if child.tag.endswith('text'):examples.append(child)
    representatives={
        'category':('H3K4me3',5.02),'region':('H3K4me3',5.02),
        'legend':('seedling',5),'annotation':('0.75',5.02),
        'axis_text':('0',5),'axis_title':('Scaffold 4:21.90–21.95 Mb',6.02),
        'panel_tag':('b',7),
    }
    rows=[]
    prior={(a.text,a.get('data-text-role')):a for a in old.findall('s:text',NS)}
    for b in new.findall('s:text',NS):
        a=prior[(b.text,b.get('data-text-role'))]
        assert size(a)==size(b), 'No typography increase is allowed in this layout-only pass'
        role=b.get('data-text-role');word,point=representatives[role]
        match=next(n for n in examples if ''.join(n.itertext())==word and abs(size(n)-point)<1e-9)
        rows.append(dict(text=b.text,role=role,previous_c_pt=size(a),new_c_pt=size(b),
            applied_role_pt=ROLE_SIZE[role],a_b_example=''.join(match.itertext()),a_b_pt=size(match),
            note='existing assembled tag preserved; general theme PANEL_LABEL_SIZE=8' if role=='panel_tag' else 'exact shared-theme role; a/b0.02pt differences are inherited serialization'))
    with (H/'verification/TYPOGRAPHY_COMPARISON.tsv').open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
    (H/'verification/THEME_ROLES.json').write_text(json.dumps(dict(theme_numeric_constants=SIZES,applied_roles=ROLE_SIZE,
        category_note='Assay names use TRACK_LABEL_SIZE, matching a/b assay-label roles; LARGE_TEXT_SIZE is not a default for every heading',
        tag_note='Preserved a/b/c7pt keys for this existing composition; general theme8pt is recorded explicitly'),indent=2)+'\n')
    print('PASS actual old/new typography table and a/b role comparisons from assembled SVG')

if __name__=='__main__':main()
