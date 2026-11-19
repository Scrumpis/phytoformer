#!/usr/bin/env python3
"""Render the recorded runtime summary as an editable vector table."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager


def main(source, out):
    out.mkdir(parents=True, exist_ok=False)
    repo = Path(__file__).resolve().parents[3]
    for filename in ('arial.ttf', 'ArialBold.ttf'):
        font_manager.fontManager.addfont(str(repo / 'plots' / filename))
    plt.rcParams.update({'font.family': 'Arial', 'font.size': 7, 'svg.fonttype': 'none', 'pdf.fonttype': 42})
    with source.open() as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    data = []
    for r in rows:
        n = int(r['runs'])
        mark = '*' if r['timing_quality'] == 'lower bound' else ('†' if r['total_tracks'] == '176' else '‡')
        wall = f"{float(r['median_minutes']):.1f}"
        if n > 1:
            wall += f" ({float(r['min_minutes']):.1f}–{float(r['max_minutes']):.1f})"
        data.append([r['total_tracks'], r['tracks_per_assay'] or 'Mixed full set', str(n), wall + mark,
                     r['termination_epochs_min'] + '–' + r['termination_epochs_max'], r['precision'].upper()])
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    ax.set_axis_off()
    fig.subplots_adjust(left=.035, right=.985, top=.84, bottom=.29)
    table = ax.table(cellText=data, colLabels=['Output tracks', 'Tracks per assay\nATAC / ChIP', 'Runs',
                                              'Median wall time, min\n(range across runs)', 'Epochs\ncompleted', 'Precision'],
                     cellLoc='center', colLoc='center', bbox=[0, 0, 1, 1],
                     colWidths=[.14, .18, .08, .31, .16, .13])
    table.auto_set_font_size(False)
    table.set_fontsize(7)
    for (r, c), cell in table.get_celld().items():
        cell.set_linewidth(.35)
        cell.set_edgecolor('#AAAAAA')
        if r == 0:
            cell.set_text_props(weight='bold')
            cell.set_facecolor('#E8EDF2')
        else:
            cell.set_facecolor('#F5F7F9' if r % 2 else 'white')
    fig.text(.035, .94, 'Recorded Phytoformer fine-tuning runtimes', fontsize=9, weight='bold')
    fig.text(.035, .88, 'NVIDIA H200 • 473 training and 46 validation genomic windows in every run', fontsize=7)
    fig.text(.035, .23, '* First UTC training diagnostic to completion; excludes startup and initial microbatch (lower bound).', fontsize=6)
    fig.text(.035, .185, '† Full-model launcher start to completion; includes startup and identity checks. Queue waiting excluded.', fontsize=6)
    fig.text(.035, .14, '‡ Single-track H2A.Z training process; includes model loading, excludes orchestration and separate inference.', fontsize=6)
    fig.text(.035, .09, 'Track count changes output assays, not genomic sample count. Stopping epochs and precision differ;', fontsize=6)
    fig.text(.035, .05, 'these are recorded practical runtimes, not a controlled scaling benchmark. Zero-shot inference is tabulated separately.', fontsize=6)
    for suffix in ('svg', 'pdf', 'png'):
        fig.savefig(out / ('Supplementary_runtime_table.' + suffix), dpi=300)
    plt.close(fig)
    (out / 'provenance.json').write_text(json.dumps(dict(source=str(source.resolve()),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()), indent=2) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--source', required=True, type=Path); p.add_argument('--out', required=True, type=Path)
    a = p.parse_args(); main(a.source, a.out)
