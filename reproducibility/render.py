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
            else:
                run(['Rscript', str(package / 'render.R'),
                     str(result / 'source_data/paired_176_tracks.tsv'), str(result)])
            shutil.rmtree(result / 'source_data')
        elif figure == 'fig3': run([sys.executable, str(package / 'build.py'), '--out', str(result)])
        elif figure == 'ed1': run([sys.executable, str(package / 'build_ed1.py'), '--out', str(result)])
        elif figure == 'ed234': run([sys.executable, str(package / 'figures.py'), '--source', str(ROOT / 'reproducibility/results/fig1'), '--out', str(result)])
        elif figure == 'ed6': run([sys.executable, str(package / 'render_ed6.py'), '--source', str(package / 'data'), '--out', str(result)])
        if figure in {'fig1', 'fig2', 'fig3', 'ed5'}:
            for src in result.rglob('*.svg'):
                for ext in ['pdf', 'png']: src.with_suffix('.' + ext).unlink(missing_ok=True)
                if not svg_only:
                    os.environ['FONTCONFIG_FILE'] = str(config); export(src, pixel_fit_white=figure in {'fig2','ed5'})
        record = {'figure': figure, 'scope': 'saved-source rendering, not recomputed inference/evaluation',
                  'fonts_sha256': expected, 'svg_only': svg_only,
                  'outputs': {str(p.relative_to(result)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in result.rglob('*') if p.is_file()}}
        (result / 'render.json').write_text(json.dumps(record, indent=2) + '\n')
        publish_no_replace(result, destination)



def render_in_image(figure, destination, font_dir, image, r_library=None, svg_only=False):
    """One command: mapped SIF producer plus the recorded native vector export."""
    destination = Path(destination).absolute()
    if os.path.lexists(destination): raise FileExistsError(destination)
    destination = destination.resolve()
    if destination.is_relative_to(ROOT): raise ValueError('Output must be outside the repository')
    if not destination.parent.is_dir(): raise FileNotFoundError(destination.parent)
    image, font_dir = Path(image).resolve(), Path(font_dir).resolve()
    role = 'plots' if figure in {'fig1', 'fig2', 'ed5'} else 'model'
    expected = json.loads((HERE/'manifest.json').read_text())['environments'][role]['sha256']
    digest = hashlib.sha256()
    with image.open('rb') as stream:
        for block in iter(lambda: stream.read(8 << 20), b''): digest.update(block)
    if digest.hexdigest() != expected: raise ValueError('Image differs from the documented '+role+' runtime')
    with tempfile.TemporaryDirectory(prefix='.phytoformer-render-', dir=destination.parent) as temp:
        stage = Path(temp); result = stage/'result'
        bindings = [str(ROOT)+':/repo:ro', str(font_dir)+':/fonts:ro', str(stage)+':/outputs']
        environment = ['PYTHONDONTWRITEBYTECODE=1', 'OPENBLAS_NUM_THREADS=1',
                       'OMP_NUM_THREADS=1', 'CUDA_VISIBLE_DEVICES=']
        if r_library:
            library = Path(r_library).resolve()
            if not library.is_dir(): raise FileNotFoundError(library)
            bindings.append(str(library)+':'+str(library)+':ro')
            environment.append('R_LIBS='+str(library))
        runtime = shutil.which('apptainer') or shutil.which('singularity')
        if runtime is None: raise FileNotFoundError('Apptainer or Singularity is required')
        command = [runtime, 'exec', '--containall', '--cleanenv', '--no-home',
                   '--env', ','.join(environment), '--bind', ','.join(bindings), '--pwd', '/repo',
                   str(image), 'python3' if role=='plots' else 'python', '-B',
                   'reproducibility/render.py', figure, '--out', '/outputs/result',
                   '--font-dir', '/fonts', '--svg-only']
        subprocess.run(command, check=True)
        if figure in {'fig1', 'fig2', 'fig3', 'ed5'} and not svg_only:
            from figures.export_svg import font_config, export
            config = font_config(font_dir, stage/'fonts.conf')
            os.environ['FONTCONFIG_FILE'] = str(config)
            for path in result.rglob('*.svg'):
                for ext in ['pdf', 'png']: path.with_suffix('.'+ext).unlink(missing_ok=True)
                export(path, pixel_fit_white=figure in {'fig2','ed5'})
        receipt = json.loads((result/'render.json').read_text())
        receipt['svg_only'] = svg_only
        receipt['image_sha256'] = expected
        receipt['outputs'] = {str(p.relative_to(result)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in result.rglob('*') if p.is_file() and p.name!='render.json'}
        (result/'render.json').write_text(json.dumps(receipt, indent=2)+'\n')
        publish_no_replace(result, destination)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('figure', choices=['fig1', 'fig2', 'fig3', 'ed1', 'ed234', 'ed5', 'ed6'])
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--font-dir', type=Path, default=os.environ.get('PHYTOFORMER_ARIAL_DIR'))
    p.add_argument('--svg-only', action='store_true', help='Use when native librsvg export is a separate runtime stage')
    p.add_argument('--image', type=Path, help='Mapped SIF; runs its producer and native export in one command')
    p.add_argument('--r-library', type=Path, help='Recorded R library mounted read-only for R figures')
    a = p.parse_args()
    if a.font_dir is None: p.error('--font-dir or PHYTOFORMER_ARIAL_DIR is required for exact manuscript typography')
    try:
        if a.image: render_in_image(a.figure, a.out, a.font_dir, a.image, a.r_library, a.svg_only)
        else: render(a.figure, a.out, a.font_dir, a.svg_only)
    except (ValueError, OSError, subprocess.CalledProcessError) as e: p.exit(2, str(e) + '\n')


if __name__ == '__main__': main()
