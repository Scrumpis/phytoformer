"""Render current manuscript figures into a new directory, without historical candidates."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def finish_ed5(original, styled):
    """Preserve approved geometry while applying its complete final presentation policy."""
    s = original
    def square(m):
        cx, cy, radius = map(float, m.group(1, 2, 3))
        return f"<polygon points='{cx-radius:.2f},{cy+radius:.2f} {cx+radius:.2f},{cy+radius:.2f} {cx+radius:.2f},{cy-radius:.2f} {cx-radius:.2f},{cy-radius:.2f} ' style='stroke-width: 0.00; stroke: none; fill: #009E73;' />"
    s = re.sub(r"<circle cx='([^']+)' cy='([^']+)' r='([^']+)' style='stroke-width: 0.00; stroke: none; fill: #3B6C8E;' />", square, s)
    s = s.replace('#D989A6', '#6A51A3').replace('#F28E1C', '#A6761D')
    for phrase in ['Scratch training: Pearson ', 'Fine-tuning: Pearson ', 'Pearson ']:
        lines = s.splitlines(); fresh = styled.splitlines()
        idx = next(i for i, l in enumerate(lines) if '>' + phrase + '<' in l)
        newphrase = phrase.replace(':', '').replace('Pearson ', 'Pearson’s ')
        j = next(i for i, l in enumerate(fresh) if '>' + newphrase + '<' in l)
        start = idx-2 if phrase == 'Pearson ' else idx; newstart = j-2 if phrase == 'Pearson ' else j
        orig = lines[start:idx+2]; new = fresh[newstart:j+2]
        def number(line, key): return float(re.search(key + r"='([^']+)'", line)[1].removesuffix('px'))
        if phrase.startswith('Fine'):
            def ty(line): return float(re.search(r'translate\([^,]+,([^)]+)\)', line)[1])
            oldcenter = (ty(orig[0])+ty(orig[-1])-number(orig[-1], 'textLength'))/2
            newcenter = (ty(new[0])+ty(new[-1])-number(new[-1], 'textLength'))/2
            ox = re.search(r'translate\(([^,]+),', orig[0])[1]
            new = [re.sub(r'translate\([^,]+,([^)]+)\)', lambda m: f'translate({ox},{float(m[1])+oldcenter-newcenter:.2f})', l) for l in new]
        else:
            oldcenter = (number(orig[0], 'x')+number(orig[-1], 'x')+number(orig[-1], 'textLength'))/2
            newcenter = (number(new[0], 'x')+number(new[-1], 'x')+number(new[-1], 'textLength'))/2
            oy = re.search(r" y='([^']+)'", orig[0])[1]
            new = [re.sub(r" x='([^']+)'", lambda m: f" x='{float(m[1])+oldcenter-newcenter:.2f}'", l) for l in new]
            new = [re.sub(r" y='[^']+'", f" y='{oy}'", l) for l in new]
        lines[start:idx+2] = new; s = '\n'.join(lines) + '\n'
    zero = "<line x1='290.15' y1='208.60' x2='290.15' y2='13.95' style='stroke-width: 0.45; stroke: #4D4D4D; stroke-linecap: butt;' />\n"
    axis = "<polyline points='284.48,208.60 479.13,208.60 ' style='stroke-width: 0.38; stroke-linecap: butt;' />\n"
    anchor = "<polyline points='290.15,211.09 290.15,208.60 '"
    assert s.count(zero) == 1 and s.count(anchor) == 1
    s = s.replace(zero, '').replace(anchor, axis + anchor)
    left = (241-78)*72/450; right = (227-78)*72/450; width = 518.74-left-right
    old = "width='518.74pt' height='235.28pt' viewBox='0 0 518.74 235.28'"
    new = f"width='{width:.2f}pt' height='235.28pt' viewBox='{left:.2f} 0 {width:.2f} 235.28'"
    assert s.count(old) == 1; s = s.replace(old, new)
    old = "textLength='14.16px' lengthAdjust='spacingAndGlyphs'>CAGE</text>"
    assert s.count(old) == 1
    return s.replace(old, "textLength='23.90px' lengthAdjust='spacingAndGlyphs'>CAGE-seq</text>")


def publish_no_replace(source, destination):
    """No-replace publication; completion manifest is last on filesystems without renameat2."""
    libc = ctypes.CDLL(None, use_errno=True)
    if hasattr(libc, 'renameat2'):
        fn = libc.renameat2
        fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        fn.restype = ctypes.c_int
        if fn(-100, os.fsencode(source), -100, os.fsencode(destination), 1) == 0: return
        number = ctypes.get_errno()
        if number not in {22, 38, 95}: raise OSError(number, os.strerror(number), str(destination))
    # GPFS may reject RENAME_NOREPLACE. Reserve the name exclusively and publish
    # complete files with hard-link no-replace semantics; never overwrite or delete
    # existing user data. A failed publication has no render.json completion record.
    destination.mkdir(mode=0o700)
    paths = sorted(source.rglob('*'), key=lambda p: (p.name == 'render.json', len(p.parts), str(p)))
    for p in paths:
        target = destination / p.relative_to(source)
        if p.is_dir(): target.mkdir()
        else: os.link(p, target)
    destination.chmod(0o755)


def render(figure, destination, font_dir, svg_only=False):
    destination = Path(destination).absolute()
    if os.path.lexists(destination): raise FileExistsError(destination)
    destination = destination.resolve()
    if destination.is_relative_to(ROOT): raise ValueError('Output must be outside the repository')
    if not destination.parent.is_dir(): raise FileNotFoundError(destination.parent)
    font_dir = Path(font_dir).resolve()
    expected = {'arial.ttf': '413c78f91bd39e134f3c0bb204b1d5a90f29df9efddc8fd26950a178058d5d74',
                'ArialBold.ttf': 'd72db21f9242aedd6b917d8549ad5921766b24d5f8d0becfda2ff4c620b3c2e0'}
    for name, digest in expected.items():
        if hashlib.sha256((font_dir / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Publication font identity differs: ' + name)
    package = HERE / 'figures' / figure
    with tempfile.TemporaryDirectory(prefix='.phytoformer-render-', dir=destination.parent) as temp:
        work = Path(temp); result = work / 'result'
        from figures.export_svg import font_config, export
        config = font_config(font_dir, work / 'fonts.conf')
        env = {**os.environ, 'PHYTOFORMER_ARIAL_DIR': str(font_dir), 'FONTCONFIG_FILE': str(config),
               'PYTHONDONTWRITEBYTECODE': '1', 'MPLCONFIGDIR': str(work / 'mpl')}
        def run(argv): subprocess.run(argv, env=env, check=True)
        if figure in {'fig1', 'fig2', 'ed5'}:
            result.mkdir()
            if figure == 'ed5':
                (result/'source_data').mkdir()
                shutil.copyfile(HERE/'figures/fig2/data/paired_176_tracks.tsv', result/'source_data/paired_176_tracks.tsv')
            else: shutil.copytree(package / 'data', result / 'source_data')
            if figure in {'fig1', 'fig2'}:
                command = ['Rscript', str(package / ('assemble_'+figure+'_vector.R')),
                           '--source-dir=' + str(result / 'source_data'), '--outdir=' + str(result)]
                if figure == 'fig1':
                    command += ['--pairwise=' + str(result / 'source_data/fig1_pairwise_metrics.tsv'),
                                '--shuffled-pairwise=' + str(result / 'source_data/fig1_shuffled_pairwise_metrics.tsv'),
                                '--shuffled-best=' + str(result / 'source_data/fig1_shuffled_best_matches.tsv')]
                else:
                    # Both recorded 176-track distributions are mandatory in the approved panel a.
                    command += ['--scratch-paired=' + str(result / 'source_data/paired_176_tracks.tsv')]
                run(command)
                if figure == 'fig2':
                    shutil.copyfile(result / 'panels/Fig2c.svg', result / 'Fig2c.svg')
                    for name, count in [('Fig2', 2), ('Fig2c', 2)]:
                        p = result / (name + '.svg'); s = p.read_text()
                        assert s.count('>Observed</text>') == count, (name, s.count('>Observed</text>'))
                        p.write_text(s.replace('>Observed</text>', '>Measured</text>'))
            else:
                baseline = work / 'baseline'; styled = work / 'styled'; baseline.mkdir(); styled.mkdir()
                for folder, flags in [(baseline, []), (styled, ['--styled'])]:
                    run(['Rscript', str(package / 'render.R'), str(result / 'source_data/paired_176_tracks.tsv'), str(folder)] + flags)
                name = 'Extended_Data_scratch_vs_fine_tuning.svg'
                (result / name).write_text(finish_ed5((baseline / name).read_text(), (styled / name).read_text()))
            shutil.rmtree(result / 'source_data')
        elif figure == 'fig3': run([sys.executable, str(package / 'build.py'), '--out', str(result)])
        elif figure == 'ed1': run([sys.executable, str(package / 'build_ed1.py'), '--out', str(result)])
        elif figure == 'ed234': run([sys.executable, str(package / 'figures.py'), '--source', str(ROOT / 'reproducibility/records/20261022/fig1'), '--out', str(result)])
        elif figure == 'ed6': run([sys.executable, str(package / 'render_ed6.py'), '--source', str(package / 'data'), '--out', str(result)])
        if figure in {'fig2', 'fig3', 'ed5'}:
            for src in result.glob('*.svg'):
                for ext in ['pdf', 'png']: src.with_suffix('.' + ext).unlink(missing_ok=True)
                if not svg_only:
                    os.environ['FONTCONFIG_FILE'] = str(config); export(src, pixel_fit_white=figure in {'fig2','ed5'})
        if (result / 'baseline').is_dir(): shutil.rmtree(result / 'baseline')
        record = {'figure': figure, 'scope': 'saved-source rendering, not recomputed inference/evaluation',
                  'fonts_sha256': expected, 'svg_only': svg_only,
                  'outputs': {str(p.relative_to(result)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in result.rglob('*') if p.is_file()}}
        (result / 'render.json').write_text(json.dumps(record, indent=2) + '\n')
        publish_no_replace(result, destination)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('figure', choices=['fig1', 'fig2', 'fig3', 'ed1', 'ed234', 'ed5', 'ed6'])
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--font-dir', type=Path, default=os.environ.get('PHYTOFORMER_ARIAL_DIR'))
    p.add_argument('--svg-only', action='store_true', help='Use when native librsvg export is a separate runtime stage')
    a = p.parse_args()
    if a.font_dir is None: p.error('--font-dir or PHYTOFORMER_ARIAL_DIR is required for exact manuscript typography')
    try: render(a.figure, a.out, a.font_dir, a.svg_only)
    except (ValueError, OSError, subprocess.CalledProcessError) as e: p.exit(2, str(e) + '\n')


if __name__ == '__main__': main()
