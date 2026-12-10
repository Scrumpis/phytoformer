"""Acquire the pinned public initialization or verify the two-track inference example."""
import argparse
import csv
import hashlib
import math
import os
from pathlib import Path
import tempfile
import urllib.request

REVISION = 'affe5713ae9017460706a44108289b13c5fee16c'
FILES = {
    'config.json': (439, 'ad7a0e07b2fe40fd4c93a8528416406b4429f303946f5a93209ef26f160a034f'),
    'pytorch_model.bin': (1005149571, '99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c'),
}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 << 20), b''): h.update(block)
    return h.hexdigest()


def download(destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    for name, (size, checksum) in FILES.items():
        target = destination / name
        if target.exists():
            if target.stat().st_size != size or digest(target) != checksum:
                raise ValueError('Existing file differs; refusing overwrite: ' + str(target))
            print('Verified existing', name)
            continue
        url = f'https://huggingface.co/EleutherAI/enformer-official-rough/resolve/{REVISION}/{name}'
        with tempfile.TemporaryDirectory(prefix='.download-', dir=destination) as temp:
            pending = Path(temp) / name
            with urllib.request.urlopen(url, timeout=120) as response, pending.open('wb') as f:
                while block := response.read(8 << 20): f.write(block)
            if pending.stat().st_size != size or digest(pending) != checksum:
                raise ValueError('Download identity mismatch: ' + name)
            os.link(pending, target)
        print('Downloaded and verified', name)


def verify(directory):
    import pyBigWig
    directory = Path(directory)
    table = directory / 'preds_list.tsv'
    with table.open() as f: rows = list(csv.DictReader(f, delimiter='\t'))
    if len(rows) != 2: raise ValueError('Expected exactly two output tracks')
    for row, name in zip(rows, ['ENCFF833POA', 'ENCFF110QGM']):
        if row['identifier'] != name: raise ValueError('Output channel order differs')
        path = directory / 'predictions' / Path(row['file']).name
        with pyBigWig.open(str(path)) as bw:
            if bw.chroms() != {'TAIR10_Chr1_27989760_28186368': 196608}:
                raise ValueError('Unexpected output chromosome/header')
            intervals = bw.intervals('TAIR10_Chr1_27989760_28186368')
        if len(intervals) != 896: raise ValueError('Expected 896 complete output bins')
        values = []
        for i, (start, end, value) in enumerate(intervals):
            if (start, end) != (40960 + i * 128, 40960 + (i + 1) * 128):
                raise ValueError('Unexpected central crop or bin coordinates')
            if not math.isfinite(value) or value < 0: raise ValueError('Invalid prediction')
            values.append(value)
        if max(values) <= min(values): raise ValueError('Prediction is unexpectedly constant')
        print(f'{name}: 896 finite bins, range {min(values):.6g}–{max(values):.6g}')
    print('PASS: actual pretrained inference, 896 × 2 values; central [40960,155648) at128bp')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--download-model', type=Path)
    group.add_argument('--verify-output', type=Path)
    a = p.parse_args()
    download(a.download_model) if a.download_model else verify(a.verify_output)
