#!/usr/bin/env python3
"""Extract recorded wall times only; never estimate timing from file mtimes."""
import argparse
import csv
import hashlib
import json
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ATH = Path('/mnt/gs21/scratch/john7932/enformer/athaliana')
ALY = Path('/mnt/gs21/scratch/john7932/enformer/alyrata')
SUBSETS = ATH / 'revalidation/subset_frozen_preprocessing'
PROBES = ATH / 'revalidation/linear_probe_converged_final'
FULL = ATH / 'finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100'
FIG3 = ALY / 'revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2'


def duration(start, end):
    a = datetime.fromisoformat(start.replace('Z', '+00:00'))
    b = datetime.fromisoformat(end.replace('Z', '+00:00'))
    if a.utcoffset() is None or b.utcoffset() is None:
        raise ValueError('Timezone required; do not infer timezone from naive log dates')
    seconds = (b - a).total_seconds()
    if seconds < 0:
        raise ValueError('Negative elapsed time')
    return seconds


def elapsed_value(text):
    parts = [float(p) for p in text.split(':')]
    if len(parts) not in (2, 3) or any(p < 0 for p in parts) or any(p >= 60 for p in parts[1:]):
        raise ValueError('Expected GNU time m:ss or h:mm:ss')
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))


def log_evidence(path):
    result = dict(first_utc='', last_utc='', gnu_time_seconds=None, gpu='', early_stopped=False, epochs=0, sha256='')
    h = hashlib.sha256()
    with path.open('rb') as f:
        for raw in f:
            h.update(raw)
            line = raw.decode(errors='replace')
            match = re.search(r'"time_utc":\s*"([^"]+)"', line)
            if match:
                if not result['first_utc']:
                    result['first_utc'] = match[1]
                result['last_utc'] = match[1]
            match = re.search(r'Elapsed \(wall clock\) time \(h:mm:ss or m:ss\):\s*(\S+)', line)
            if match:
                result['gnu_time_seconds'] = elapsed_value(match[1])
            match = re.search(r'Device name:\s*(.+)', line)
            if match:
                result['gpu'] = match[1].strip()
            result['early_stopped'] |= '[INFO] Early stopping triggered.' in line
            match = re.match(r'\[Valid\] Epoch (\d+)', line)
            if match:
                result['epochs'] = max(result['epochs'], int(match[1]))
    result['sha256'] = h.hexdigest()
    return result


class Inventory:
    def __init__(self):
        self.records = []
        self.hashes = {}

    def load(self, path):
        data = path.read_bytes()
        self.hashes[str(path)] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    def text(self, path):
        data = path.read_bytes()
        self.hashes[str(path)] = hashlib.sha256(data).hexdigest()
        return data.decode(errors='replace')

    def log(self, path):
        evidence = log_evidence(path)
        self.hashes[str(path)] = evidence['sha256']
        return evidence

    def add(self, **kwargs):
        row = dict(run='', role='', lineage='', tracks='', tracks_per_assay='', replicate='', target_identifiers='',
                   seed='', train_windows='', valid_windows='', epochs='', selected_epoch='',
                   max_steps='', precision='', gpu='', batch_size='', accumulation='',
                   status='', seconds='', minutes='', timing_scope='', timing_quality='',
                   start='', end='', evidence='', notes='')
        row.update(kwargs)
        if row['seconds'] != '':
            row['minutes'] = row['seconds'] / 60
        self.records.append(row)

    def collect_subsets(self):
        completion = self.load(SUBSETS / 'figure2b_matched_20260830/completion_manifest.json')
        accepted = {c['run_id']: c for c in completion['cells'] if c['model_type'] == 'finetuned'}
        for path in sorted(SUBSETS.glob('tair10_targets_*/run_*/run_manifest.json')):
            m = self.load(path)
            cfg, root = m['config'], path.parent
            terminal_path = root / 'training_summary.json'
            terminal = self.load(terminal_path) if terminal_path.exists() else {}
            logfile = root / 'training.log'
            log = self.log(logfile) if logfile.exists() else {}
            start, end = log.get('first_utc', ''), terminal.get('completion_time_utc', '')
            seconds = duration(start, end) if start and end else ''
            # Quarantined attempts can retain the same manifest run_id after a
            # directory rename. Only the actual accepted destination is canonical.
            cell = accepted.get(m['run_id']) if root.name == m['run_id'] else None
            if cell and terminal.get('checkpoint', {}).get('sha256') != cell['checkpoint_sha256']:
                raise ValueError(f'Canonical cell/checkpoint identity differs: {path}')
            match = re.fullmatch(r'tair10_targets_(\d+)_rep(\d+)', m['subset'])
            self.add(run=str(root), role='fine-tuning', lineage='canonical Figure2 subset' if cell else 'other subset attempt',
                     tracks=m['tracks'], tracks_per_assay=int(match[1]), replicate=int(match[2]), seed=cfg['seed'],
                     train_windows=473, valid_windows=46, epochs=terminal.get('termination_epoch_one_based', log.get('epochs', '')),
                     selected_epoch=terminal.get('checkpoint', {}).get('checkpoint_epoch_one_based', ''),
                     precision=cfg['precision'], gpu=log.get('gpu', ''), batch_size=cfg['batch_size'],
                     accumulation=cfg['gradient_accumulation'], status=terminal.get('status', 'prepared/incomplete'),
                     seconds=seconds, timing_quality='lower bound' if seconds != '' else 'not logged',
                     timing_scope='first UTC diagnostic to terminal completion; startup and first microbatch excluded',
                     start=start, end=end, evidence=';'.join(map(str, [path, terminal_path, logfile])),
                     notes='Full trunk; ATAC+ChIP outputs; number of windows unchanged across track counts; every-microbatch diagnostics overhead included')

    def collect_full(self):
        contract = self.load(REPO / 'reproducibility/protocols/full_176_protocol_comparison/canonical_fp16_lr2e-4.json')
        provenance = FULL / 'seed42.provenance.20260828T082502-0400.txt'
        text = self.text(provenance)
        start = re.search(r'started_at=(\S+)', text)[1]
        end = re.search(r'completed_at=(\S+)', text)[1]
        log = self.log(Path(contract['artifacts']['training_log']))
        self.add(run=str(FULL / 'seed42'), role='fine-tuning', lineage='canonical full176', tracks=176,
                 seed=42, train_windows=473, valid_windows=46, epochs=contract['termination_epoch_one_based'],
                 selected_epoch=contract['checkpoint_epoch_one_based'], precision='fp16', gpu=log['gpu'],
                 batch_size=2, accumulation=8, status='clean_complete', seconds=duration(start, end),
                 timing_quality='measured', timing_scope='launcher start to completion including identity checks/model startup',
                 start=start, end=end, evidence=str(provenance), notes='Different LR/precision/diagnostics from BF16 subset runs; not a controlled track-count speed comparison')

    def collect_probes(self):
        workflow = self.text(REPO / 'reproducibility/protocols/linear_probe_converged_final/workflow.py')
        # wall_seconds is taken directly from the original completion record.
        # The source audit documents resume semantics; no attempt to add cache costs.
        for path in sorted(PROBES.glob('runs/tair10_targets_*/seed42/training_completion.json')):
            m = self.load(path)
            match = re.fullmatch(r'tair10_targets_(\d+)_rep(\d+)', m['subset'])
            self.add(run=str(path.parent), role='linear-probe head fitting', lineage='canonical converged probes',
                     tracks=m['tracks'], tracks_per_assay=int(match[1]), replicate=int(match[2]), seed=42,
                     train_windows=473, valid_windows=46, max_steps=m['maximum_steps'], selected_epoch=m.get('best_step', ''),
                     precision='fp32', status='complete', seconds=m['wall_seconds'], timing_quality='recorded interval',
                     timing_scope='completion wall_seconds: final invocation fitting segment; earlier resumed work and feature cache excluded',
                     evidence=str(path), notes='Frozen cached trunk features; not full fine-tuning. selected_epoch field is best optimizer STEP for this role. GPU not recorded in completion.')

    def collect_scratch(self):
        for path in sorted((REPO / 'publication_controls/canonical_scratch_20260909/runs').glob('*/final_status.json')):
            m = self.load(path)
            config = self.load(path.parent / 'config.json')
            self.add(run=str(path.parent), role='scratch training', lineage='full176 scratch candidates', tracks=176,
                     seed=42, train_windows=473, valid_windows=46, epochs=m.get('stopping_epoch', ''), selected_epoch=m.get('best_epoch', ''),
                     precision='fp16', status=m['status'], seconds=m['wall_clock_seconds'], timing_quality='measured',
                     timing_scope='training wall_clock_seconds; separate launcher duration retained in source', evidence=str(path),
                     notes='Random initialization; candidate comparison, not independent replicates; see source config for LR/stopping')

    def collect_full176_repeats(self):
        design_path = REPO / 'reproducibility/experiments/full176_seed_repeats/seed_runs.json'
        if not design_path.exists():
            return
        design = self.load(design_path)
        for r in design['runs']:
            root = REPO / 'reproducibility' / r['path']
            manifest = self.load(root / 'run_manifest.json')
            terminal = self.load(root / 'training_summary.json') if (root / 'training_summary.json').exists() else {}
            execution = self.load(root / 'execution.json') if (root / 'execution.json').exists() else {}
            logfile = root / 'training.log'
            ev = self.log(logfile) if logfile.exists() else {}
            seconds = terminal.get('training_launcher_wall_seconds', ev.get('gnu_time_seconds'))
            self.add(run=str(root), role='fine-tuning', lineage='matched full176 seed repeat', tracks=176,
                     seed=r['seed'], train_windows=473, valid_windows=46, epochs=terminal.get('termination_epoch_one_based', ''),
                     selected_epoch=terminal.get('checkpoint_epoch_one_based', ''), precision='fp16', gpu=ev.get('gpu', ''),
                     batch_size=2, accumulation=8, status=terminal.get('status', execution.get('state', 'prepared/queued')),
                     seconds=seconds if seconds is not None else '',
                     timing_quality='measured' if seconds is not None else 'not yet logged',
                     timing_scope='launcher start through training exit, including input identity checks/model startup; evaluation excluded',
                     evidence=';'.join(map(str, [root / 'run_manifest.json', root / 'training_summary.json', logfile])),
                     notes='Byte-identical canonical seed42 trainer; FP16/LR2e-4/max100; training nonfinite skips retained/count reported; no obsolete TFR reuse')

    def collect_zero_shot(self):
        for label, root, tracks in [('A. lyrata genome; plant full176', FIG3, 176),
                                    ('TAIR10; original mammalian human head', ATH / 'zeroshot', 5313)]:
            log = root / 'logs/prediction.log'
            if log.exists():
                ev = self.log(log)
                seconds = ev['gnu_time_seconds']
            else:
                seconds = None
            self.add(run=str(root), role='zero-shot inference', lineage='canonical reference', tracks=tracks,
                     precision='bf16' if tracks == 176 else '', status='outputs exist; duration missing',
                     seconds=seconds if seconds is not None else '', timing_quality='not logged' if seconds is None else 'measured',
                     timing_scope='prediction process only; evaluation excluded', evidence=str(log) if log.exists() else str(root),
                     notes=label + '; no end timestamp or explicit elapsed timer found; no mtime or anecdotal estimate substituted')

    def collect_h2az(self):
        design_path = REPO / 'reproducibility/experiments/h2az_only/replicate_runs.json'
        design = self.load(design_path) if design_path.exists() else {'runs': []}
        active = {str((REPO / 'reproducibility' / r['path']).resolve()): r['replicate'] for r in design['runs']}
        for path in sorted((REPO / 'reproducibility/experiments/h2az_only/runs').glob('*/run_manifest.json')):
            m = self.load(path)
            root, cfg = path.parent, m['config']
            execution_path = root / 'execution.json'
            execution = self.load(execution_path) if execution_path.exists() else {}
            terminal_path = root / 'training_summary.json'
            terminal = self.load(terminal_path) if terminal_path.exists() else {}
            logpath = root / 'training.log'
            ev = self.log(logpath) if logpath.exists() else {}
            self.add(run=str(root), role='smoke test' if m['smoke_only'] else 'fine-tuning',
                     lineage='H2A.Z single-track replicate' if str(root.resolve()) in active else 'H2A.Z other attempt',
                     tracks=1, tracks_per_assay='0 ATAC / 1 ChIP', replicate=active.get(str(root.resolve()), ''),
                     target_identifiers=cfg['identifier'], seed=42, train_windows=473, valid_windows=46, precision=cfg['training']['amp-mode'],
                     batch_size=2, accumulation=8, gpu=ev.get('gpu', ''), status=terminal.get('status', execution.get('state', 'prepared/queued')),
                     epochs=terminal.get('termination_epoch_one_based', ''), seconds=ev.get('gnu_time_seconds') if ev.get('gnu_time_seconds') is not None else '',
                     timing_quality='measured' if ev.get('gnu_time_seconds') is not None else 'not yet logged',
                     timing_scope='GNU time training process wall time; orchestration/checks excluded', evidence=str(logpath),
                     notes='Smoke tests are excluded from fine-tuning summaries' if m['smoke_only'] else
                           ('Active predefined one-track assay replicate; three disjoint assays share seed42' if str(root.resolve()) in active else 'Superseded/prepared/failed pilot attempt; retained outside the active replicate summary'))
            pred = root / 'prediction.log'
            if not m['smoke_only'] and pred.exists():
                p = self.log(pred)
                self.add(run=str(root / 'prediction'), role='zero-shot inference', lineage='H2A.Z pilot', tracks=1,
                         target_identifiers=cfg['identifier'], replicate=active.get(str(root.resolve()), ''),
                         precision='bf16', status=execution.get('state', ''), seconds=p['gnu_time_seconds'] if p['gnu_time_seconds'] is not None else '',
                         timing_quality='measured' if p['gnu_time_seconds'] is not None else 'running/incomplete',
                         timing_scope='GNU time prediction process wall time; evaluation excluded', evidence=str(pred),
                         notes='A. lyrata whole-genome sequence; includes loading and BigWig writing')

    def write(self, out):
        out.mkdir(parents=True, exist_ok=False)
        cols = list(self.records[0])
        for filename, sep in [('all_logged_runs.tsv', '\t'), ('all_logged_runs.csv', ',')]:
            with (out / filename).open('x', newline='') as f:
                w = csv.DictWriter(f, fieldnames=cols, delimiter=sep)
                w.writeheader(); w.writerows(self.records)
        groups = {}
        for r in self.records:
            if r['lineage'] not in ('canonical Figure2 subset', 'canonical full176', 'H2A.Z single-track replicate', 'matched full176 seed repeat') or r['status'] != 'clean_complete' or r['seconds'] == '':
                continue
            key = (r['tracks'], r['precision'], r['timing_quality'])
            groups.setdefault(key, []).append(r)
        summary = []
        for (tracks, precision, quality), rs in sorted(groups.items()):
            minutes = [r['minutes'] for r in rs]
            summary.append(dict(total_tracks=tracks, tracks_per_assay=rs[0]['tracks_per_assay'], runs=len(rs),
                                median_minutes=statistics.median(minutes), min_minutes=min(minutes), max_minutes=max(minutes),
                                termination_epochs_min=min(r['epochs'] for r in rs), termination_epochs_max=max(r['epochs'] for r in rs),
                                precision=precision, gpu=';'.join(sorted({r['gpu'] for r in rs})), timing_quality=quality))
        for filename, sep in [('fine_tuning_summary.tsv', '\t'), ('fine_tuning_summary.csv', ',')]:
            with (out / filename).open('x', newline='') as f:
                w = csv.DictWriter(f, fieldnames=list(summary[0]), delimiter=sep); w.writeheader(); w.writerows(summary)
        lines = ['# Recorded Phytoformer runtimes', '', 'Fine-tuning only; 473 training and 46 validation windows for every row. Track count changes target channels, not genomic training-set size. Queue waiting is excluded.', '',
                 '| Total tracks | Per assay (ATAC/ChIP) | Runs | Median min | Range min | Epochs | Precision | Timing evidence |',
                 '|---:|---:|---:|---:|---:|---:|---|---|']
        for r in summary:
            lines.append(f"| {r['total_tracks']} | {r['tracks_per_assay'] or 'mixed full set'} | {r['runs']} | {r['median_minutes']:.2f} | {r['min_minutes']:.2f}–{r['max_minutes']:.2f} | {r['termination_epochs_min']}–{r['termination_epochs_max']} | {r['precision']} | {r['timing_quality']} |")
        lines += ['', '**Lower bound:** subset logs provide the first UTC diagnostic and terminal completion, not a process-start timestamp; startup and the initial microbatch are excluded. Full176 records launcher start/end and includes preflight/model startup. These scopes, LR/precision and logging intensity differ, so this is practical runtime provenance, not a controlled scaling benchmark.', '',
                  '## Zero-shot inference (separate from adaptation and evaluation)', '',
                  '| Run | Outputs | Wall time (min) | Evidence |', '|---|---:|---:|---|']
        for r in self.records:
            if r['role'] == 'zero-shot inference':
                value = f"{r['minutes']:.2f}" if r['minutes'] != '' else 'Not logged'
                lines.append(f"| {r['notes'].split(';')[0]} | {r['tracks']} | {value} | {r['timing_quality']} |")
        lines += ['', 'Missing durations are not zero. The current H2A.Z pipeline records GNU-time process duration separately for training, held-out evaluation and zero-shot inference; rebuild this table in a fresh output directory after completion.', '',
                  '## Additional records', '',
                  'All identified subset attempts, canonical cached linear probes, full-model scratch candidates, H2A.Z smoke/prepared runs are retained in `all_logged_runs.tsv`/`.csv`. Incomplete and untimed runs stay visible. Probe cached-head fitting excludes the shared Enformer feature-cache cost and must not be described as end-to-end fine-tuning. Source audit confirms the probe timer starts after loading a resume state: completion wall_seconds is the final fitting invocation, excluding any earlier resumed work. Smoke tests are not adaptation runtimes.', '',
                  'Every source read has a SHA-256 in `provenance.json`. No timing was inferred from filesystem modification dates, checkpoint size, queue limits or README recollections. This inventory covers the explicitly named canonical workflow roots, not every historical file on the HPC filesystem.']
        (out / 'Supplementary_runtime_table.md').write_text('\n'.join(lines) + '\n')
        (out / 'provenance.json').write_text(json.dumps(dict(created_utc=datetime.now(timezone.utc).isoformat(), source_sha256=self.hashes,
                                                          script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                                                          records=len(self.records), exclusions='No smoke/incomplete/other-attempt/probe/scratch records pooled into canonical fine-tuning summary'), indent=2) + '\n')
        print(json.dumps(dict(out=str(out), records=len(self.records), fine_tuning_summary=summary), indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    i = Inventory()
    for collect in (i.collect_subsets, i.collect_full, i.collect_probes, i.collect_scratch, i.collect_full176_repeats, i.collect_zero_shot, i.collect_h2az):
        collect()
    i.write(a.out.resolve())
