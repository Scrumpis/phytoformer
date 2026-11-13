"""Read literal publication typography from the exact shared R-theme snapshot.

No R workflow is executed or substituted: these are shared typographic constants
used by the existing SVG renderer. The source is bound in source_data/INPUTS.json.
"""
from pathlib import Path
import re,xml.etree.ElementTree as E

H=Path(__file__).resolve().parents[1]
SOURCE=H/'source_data/fig1_theme.R'
literal=SOURCE.read_text()
SIZES={k:float(v) for k,v in re.findall(r'^([A-Z_]+)\s*<-\s*(\d+(?:\.\d+)?)\s*$',literal,re.M)}
FAMILY=re.search(r'^FONT_FAMILY\s*<-\s*"([^"]+)"',literal,re.M)[1]
assert FAMILY=='Arial'
for key in ['TEXT_MIN_SIZE','AXIS_TEXT_SIZE','LEGEND_TEXT_SIZE','ANNOTATION_SIZE',
            'AXIS_TITLE_SIZE','TRACK_LABEL_SIZE','REGION_LABEL_SIZE','PANEL_LABEL_SIZE']:
    assert key in SIZES

# Preserve c's existing match to actual a/b keys rather than making c alone larger.
# The general theme requests8pt, but this retained assembled figure's tags are7pt.
root=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
tags=[]
for n in root.iter():
    if n.tag.endswith('text') and ''.join(n.itertext()) in ['a','b']:
        value=n.get('font-size')
        if value is None:value=re.search(r'font-size:\s*([\d.]+)',n.get('style',''))[1]
        tags.append(float(value))
assert tags and len(set(tags))==1
EXISTING_TAG_PT=tags[0]

ROLE_SIZE={
    # Half-point intermediate heading remains larger than6pt labels, below7pt.
    'assay_heading':(SIZES['LARGE_TEXT_SIZE']+SIZES['AXIS_TITLE_SIZE'])/2,
    'row_label':SIZES['AXIS_TITLE_SIZE'],
    'annotation':SIZES['ANNOTATION_SIZE'],
    'axis_text':SIZES['AXIS_TEXT_SIZE'], # Already the5pt publication minimum.
    'legend':SIZES['LEGEND_TEXT_SIZE'],
    'region':SIZES['REGION_LABEL_SIZE'],
    'category':SIZES['TRACK_LABEL_SIZE'],
    'axis_title':SIZES['AXIS_TITLE_SIZE'],
    'panel_tag':EXISTING_TAG_PT,
}
