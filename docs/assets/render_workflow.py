"""Generate the editable README workflow schematic using only the standard library."""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).with_name('workflow.svg')
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="470" viewBox="0 0 1180 470" role="img" aria-labelledby="title desc">
<title id="title">Phytoformer: from genome to regulatory signal</title>
<desc id="desc">Start with a reference genome and pretrained model for direct prediction. Optionally acquire functional genomic data, build TFRecords and fine-tune before prediction. Evaluate and visualize the resulting BigWig tracks.</desc>
<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#64748b"/></marker></defs>
<rect width="1180" height="470" rx="18" fill="#f8fafb"/>
<style>text{font-family:Arial,Helvetica,sans-serif;fill:#1f2937}.heading{font-size:19px;font-weight:700}.body{font-size:14px;fill:#526173}.tag{font-size:11px;font-weight:700;letter-spacing:.5px}.edge{fill:none;stroke:#64748b;stroke-width:1.7;marker-end:url(#arrow);stroke-linejoin:round}</style>''']


def card(x, y, w, h, title, lines, tag, color):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="white" stroke="#d8e1e7"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="2" fill="{color}"/>')
    parts.append(f'<text x="{x+20}" y="{y+29}" class="heading">{escape(title)}</text>')
    for i, line in enumerate(lines): parts.append(f'<text x="{x+20}" y="{y+53+i*20}" class="body">{escape(line)}</text>')
    parts.append(f'<text x="{x+20}" y="{y+h-13}" class="tag" style="fill:{color}">{escape(tag)}</text>')


def arrow(path, label=None, x=0, y=0):
    parts.append(f'<path d="{path}" class="edge"/>')
    if label: parts.append(f'<text x="{x}" y="{y}" class="body" style="font-size:13px">{escape(label)}</text>')


parts.append('<text x="26" y="34" class="tag" style="fill:#166b61">ENTER AT THE STAGE YOUR DATA SUPPORT</text>')
card(26, 168, 270, 112, 'Reference genome', ['Your species · your regions'], 'FASTA', '#166b61')
card(438, 24, 290, 108, 'Pretrained Enformer', ['Checkpoint + compatible output head'], 'MODEL INITIALIZATION', '#315c88')
card(438, 168, 290, 112, 'Predict regulatory signal', ['Zero-shot or adapted model', 'Apply to another genome or species'], 'ENFORMER-PYTORCH', '#166b61')
card(858, 168, 296, 112, 'Genome-aligned outputs', ['Per-track signal at 128-bp resolution'], 'BIGWIG', '#166b61')
card(26, 350, 188, 100, 'Public assays', ['Metadata · tracks'], 'GEOQUERY (OPTIONAL)', '#6a7687')
card(236, 350, 180, 100, 'Prepare data', ['Tracks → TFRecords'], 'BASENJI-PREPROCESS', '#6a7687')
card(438, 350, 290, 100, 'Fine-tune', ['Adapt to your experimental targets'], 'ENFORMER-PYTORCH', '#315c88')
card(858, 350, 296, 100, 'Evaluate & visualize', ['Metrics · plots · manuscript figures'], 'MODEL / PHYTOFORMER-PLOTS', '#6a7687')
arrow('M296 224H438', 'direct inference', 326, 210)
arrow('M583 132V168', 'zero-shot', 597, 154)
arrow('M728 224H858')
arrow('M214 400H236')
arrow('M416 400H438')
arrow('M583 350V280', 'adapted weights', 597, 319)
arrow('M728 78H786V400H728', 'initialize', 797, 119)
arrow('M161 280V318H326V350')
arrow('M1006 280V350')
parts.append('<text x="26" y="332" class="tag" style="fill:#6a7687">OPTIONAL TRAINING-DATA PATH</text>')
parts.append('</svg>')
OUT.write_text('\n'.join(parts)+'\n')
print(OUT)
