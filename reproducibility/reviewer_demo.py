"""Run the unchanged inference CLI from a sealed, history-free reviewer package.

Host operations use only the standard library. Numerical output verification runs
inside the identified scientific SIF. No model/preprocessing implementation lives here.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time


def digest(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(8 << 20), b''):
            result.update(block)
    return result.hexdigest()


def sealed_files(root, records):
    root = Path(root).resolve()
    for name, record in records.items():
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts or '\\' in name:
            raise ValueError('Unsafe package/asset path')
        path = root / relative
        if path.is_symlink() or not path.resolve().is_relative_to(root) or not path.is_file():
            raise ValueError(f'Missing or unsafe file: {name}')
        if 'bytes' in record and path.stat().st_size != record['bytes']:
            raise ValueError(f'Size mismatch: {name}')
        if digest(path) != record['sha256']:
            raise ValueError(f'Checksum mismatch: {name}')


def verify_package(package):
    package = Path(package).resolve()
    if any(p.is_symlink() for p in package.rglob('*')):
        raise ValueError('Package cannot contain symlinks')
    records = {}
    for line in (package / 'SHA256SUMS').read_text().splitlines():
        sha, name = line.split('  ', 1)
        if not re.fullmatch('[0-9a-f]{64}', sha) or name in records:
            raise ValueError('Invalid package SHA256SUMS')
        records[name] = {'sha256': sha}
    actual = {p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
    if not records or actual != set(records) | {'SHA256SUMS'}:
        raise ValueError('Package is incomplete or contains unexpected files')
    sealed_files(package, records)


def reserve_output(destination, protected):
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError('Output already exists; use a new external directory')
    destination = destination.resolve()
    if any(destination.is_relative_to(Path(p).resolve()) for p in protected):
        raise ValueError('Output must be outside the package and input assets')
    if any((p / '.git').exists() for p in [destination, *destination.parents]):
        raise ValueError('Output must be outside a Git checkout')
    destination.mkdir(exist_ok=False)
    return destination


def read_predictions(output, assets):
    # Fixed expected coordinates specified independently of the tiling implementation.
    import numpy as np
    import pyBigWig
    assets, output = Path(assets), Path(output)
    targets = list(csv.DictReader((assets / 'targets.tsv').open(), delimiter='\t'))
    if len(targets) != 176 or [int(x['index']) for x in targets] != list(range(176)):
        raise ValueError('Expected176 ordered input targets')
    rows = list(csv.DictReader((output / 'inference/preds_list.tsv').open(), delimiter='\t'))
    if len(rows) != 176 or [int(x['index']) for x in rows] != list(range(176)):
        raise ValueError('Expected exactly176 ordered output channels')
    matrix = np.empty((896, 176), dtype=np.float32)
    for channel, (target, row) in enumerate(zip(targets, rows)):
        if row['identifier'] != target['identifier']:
            raise ValueError('Output channel identity mismatch')
        name = row['identifier'] + '.pred.bin128.bw'
        path = output / 'inference/predictions' / name
        if path.is_symlink():
            raise ValueError('Output BigWig cannot be a symlink')
        with pyBigWig.open(str(path)) as bw:
            if bw.chroms() != {'reviewer_window': 196608}:
                raise ValueError('Incorrect output contig/header')
            intervals = bw.intervals('reviewer_window')
        if intervals is None or len(intervals) != 896:
            raise ValueError('Expected896 complete128-bp prediction bins')
        for j, (start, end, value) in enumerate(intervals):
            if (start, end) != (40960 + 128*j, 41088 + 128*j):
                raise ValueError('Prediction coordinate/bin mismatch')
            matrix[j, channel] = value
    if not np.isfinite(matrix).all() or (matrix < 0).any():
        raise ValueError('Nonfinite or negative output signal')
    return matrix


def verify_output(package, assets, output):
    import numpy as np
    import torch
    spec = json.loads((Path(package) / 'example.json').read_text())
    matrix = read_predictions(output, assets)
    expected = np.load(Path(assets) / 'expected.npy', allow_pickle=False)
    if expected.shape != (896, 176) or not np.isfinite(expected).all():
        raise ValueError('Invalid expected numerical reference')
    tolerance = spec['numeric_tolerance']
    if not np.allclose(matrix, expected, rtol=tolerance['rtol'], atol=tolerance['atol']):
        raise ValueError('Numerical reference mismatch; preserve outputs and investigate')
    result = {'status': 'PASS', 'shape': [1, 896, 176], 'values_compared': int(matrix.size),
              'max_absolute_difference': float(np.max(np.abs(matrix.astype(float)-expected))),
              'minimum': float(matrix.min()), 'maximum': float(matrix.max()),
              'mean': float(matrix.mean(dtype=np.float64)), 'python': sys.version.split()[0],
              'torch': torch.__version__, 'numpy': np.__version__, 'threads': torch.get_num_threads(),
              'scope': 'CPU FP32 forward-only inference; not manuscript RC-TTA performance replication'}
    (Path(output) / 'verification.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


def run(args):
    package, assets, sif = args.package.resolve(), args.assets.resolve(), args.sif.resolve()
    verify_package(package)
    spec = json.loads((package / 'example.json').read_text())
    if spec['expected_reference_status'] != 'CPU_FORWARD_REFERENCE_VERIFIED':
        raise ValueError('Expected numerical reference has not been established')
    sealed_files(assets, spec['files'])
    runtime = spec['runtime']
    if not sif.is_file() or sif.stat().st_size != runtime['sif_bytes'] or digest(sif) != runtime['sif_sha256']:
        raise ValueError('Runtime SIF identity mismatch')
    sequence = ''.join(line.strip() for line in (assets/'example.fa').read_text().splitlines()
                       if not line.startswith('>'))
    if len(sequence) != 196608 or set(sequence)-set('ACGTN'):
        raise ValueError('Example must be exactly one196608-bp context')
    out = reserve_output(args.out, [package, assets])
    env = ('PYTHONNOUSERSITE=1,PYTHONDONTWRITEBYTECODE=1,HF_HUB_OFFLINE=1,'
           'TRANSFORMERS_OFFLINE=1,CUDA_VISIBLE_DEVICES=,OMP_NUM_THREADS=2,MKL_NUM_THREADS=2,'
           'OPENBLAS_NUM_THREADS=2,XDG_CACHE_HOME=/outputs/cache,HF_HOME=/outputs/hf-cache')
    prefix = [args.runtime, 'exec', '--containall', '--cleanenv', '--no-home', '--env', env,
              '--bind', f'{package}:/review:ro,{assets}:/assets:ro,{out}:/outputs',
              '--pwd', '/review', str(sif), 'python', '-B']
    commands = [
        ('runtime', ['source/zero_shot/docker/check_release_runtime.py', '--expected',
                     'source/zero_shot/docker/frozen-runtime-packages.json', '--imports']),
        ('inference', ['source/zero_shot/run_zero_shot.py', '--targets', '/assets/targets.tsv',
                       '--fasta', '/assets/example.fa', '--checkpoint', '/assets/model.pth',
                       '--base-model', '/assets/base_model', '--outdir', '/outputs/inference',
                       '--device', 'cpu', '--dtype', 'fp32', '--batch-windows', '1', '--num-tracks', '176']),
        ('verification', ['run_demo.py', 'verify', '--assets', '/assets', '--out', '/outputs'])]
    receipt = {'completed': False, 'mode': 'cpu_fp32_forward_only', 'steps': []}
    try:
        for name, command in commands:
            start = time.monotonic()
            with (out / (name+'.log')).open('w') as log:
                subprocess.run(prefix+command, stdout=log, stderr=subprocess.STDOUT,
                               check=True, timeout=args.timeout)
            receipt['steps'].append({'name': name, 'seconds': round(time.monotonic()-start, 3),
                                     'container_command': command, 'exit_code': 0})
        receipt['completed'] = True
    finally:
        (out/'run.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('PASS: one-context inference and all157696 values verified; see', out/'verification.json')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='action', required=True)
    r = subs.add_parser('run')
    r.add_argument('--package', type=Path, default=Path(__file__).resolve().parent)
    r.add_argument('--assets', type=Path, required=True)
    r.add_argument('--sif', type=Path, required=True)
    r.add_argument('--out', type=Path, required=True)
    r.add_argument('--runtime', choices=['singularity', 'apptainer'], default='singularity')
    r.add_argument('--timeout', type=int, choices=range(1,301), default=240, metavar='1..300')
    v = subs.add_parser('verify')
    v.add_argument('--assets', type=Path, required=True)
    v.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.action == 'run': run(args)
        else: verify_output(Path(__file__).resolve().parent, args.assets, args.out)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Reviewer demo failed: {error}\n')


if __name__ == '__main__':
    main()
