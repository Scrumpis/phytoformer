#!/usr/bin/env python3
"""Matched repeats of the archived canonical full176 trainer; no production edits."""
import argparse
import csv
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = next(p for p in Path(__file__).resolve().parents if (p / 'finetune/finetune_enformer.py').is_file())
SOURCE = Path('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100')
TRAINER_SHA = 'b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde'
HELPER_SHA = '2d3b628b28c30093feecb0c328536ad490289fbc62ed4341dda661e6f01c24a1'
PYTHON = '/mnt/home/john7932/anaconda3/envs/enformer/bin/python'


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def check_hash(path, expected):
    actual = sha(path)
    if actual != expected:
        raise ValueError(f'Artifact SHA-256 differs: {path}: {actual}')
    return actual


def write_json(path, value):
    temporary = Path(str(path) + '.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def flanking_seeds(canonical):
    return [canonical - 1, canonical + 1]


def matching_dataset(actual, expected):
    return all(actual.get(k) == v for k, v in expected.items())


def selected_checkpoint_from_log(text):
    result = dict(checkpoint_epoch_one_based=None, validation_poisson_nll_rounded_from_log=None,
                  termination_epoch_one_based=0, early_stopping_triggered=False,
                  skipped_nonfinite_training_batches=0, skipped_nonfinite_validation_batches=0, oom_batches=0)
    epoch, loss = None, None
    for line in text.splitlines():
        m = re.match(r'\[Valid\] Epoch (\d+) - Avg Loss: (\S+)', line)
        if m:
            epoch, loss = int(m[1]), float(m[2])
            result['termination_epoch_one_based'] = epoch
        if line == '[INFO] New best model found. Saving...':
            result.update(checkpoint_epoch_one_based=epoch, validation_poisson_nll_rounded_from_log=loss)
        result['early_stopping_triggered'] |= line == '[INFO] Early stopping triggered.'
        result['skipped_nonfinite_training_batches'] += '[WARN] Skipping NaN/Inf batch in training' in line
        result['skipped_nonfinite_validation_batches'] += '[WARN] Skipping NaN/Inf batch in validation' in line
        result['oom_batches'] += '[OOM]' in line
    return result


def build_training_command(cfg, out, seed):
    data = Path(cfg['data'])
    return [cfg['python'], '-u', str(out / 'code/finetune_enformer.py'),
            '--base_model', cfg['base_model'], '--train_glob', str(data / 'tfrecords/train-*.tfr'),
            '--valid_glob', str(data / 'tfrecords/valid-*.tfr'), '--save_path', str(out / 'model.pth'),
            '--num_tracks', '176', '--batch_size', '2', '--accum_steps', '8', '--epochs', '100',
            '--patience', '8', '--min_delta', '0.001', '--warmup_steps', '625', '--jitter_bp', '3', '--seed', str(seed)]


def configuration():
    protocol = json.loads((REPO / 'reproducibility/protocols/full_176_protocol_comparison/canonical_fp16_lr2e-4.json').read_text())
    base = json.loads((REPO / 'reproducibility/experiments/h2az_only/config.json').read_text())
    dataset = json.loads((REPO / 'reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json').read_text())
    return dict(python=PYTHON, repo=str(REPO), data=base['data'], base_model=base['base_model'],
                base_sha256=base['base_sha256'], dataset_hashes=dataset['files'], ath_fasta=base['ath_fasta'],
                canonical_seed=protocol['training']['seed'], seeds=flanking_seeds(protocol['training']['seed']),
                canonical_checkpoint=protocol['artifacts']['checkpoint'], canonical_checkpoint_sha256=protocol['artifacts']['checkpoint_sha256'],
                canonical_training=protocol['training'], trainer_sha256=TRAINER_SHA, helper_sha256=HELPER_SHA,
                checkpoint_selection='Archived canonical rule: validation loss improves saved best by strictly more than0.001; same rule controls early stopping',
                numerical_policy='Exact archived FP16 trainer; training NaN/Inf skips counted as in original; validation skips invalidate evaluation; OOM aborts')


def audit_existing(out):
    cfg = configuration()
    observations = []
    # Known prior full-width multi-seed controls have actual evaluation dataset identities.
    for seed in [43, 44]:
        root = REPO / f'publication_controls_20260727/runs/pretrained_full_model_all_176_seed{seed}'
        path = root / 'evaluation/provenance.json'
        if not path.exists():
            continue
        provenance = json.loads(path.read_text())
        data = provenance['dataset']
        actual = {'targets.txt': data['targets']['sha256'], 'sequences.bed': data['sequences_bed']['sha256'],
                  'statistics.json': data['statistics']['sha256']}
        actual.update({'tfrecords/' + Path(r['path']).name: r['sha256'] for r in data['test_files']})
        command_line = next((line.strip() for line in (root / 'train/stdout_stderr.log').read_text().splitlines() if line.startswith('command=')), '')
        observations.append(dict(seed=seed, root=str(root), provenance_sha256=sha(path), dataset_hashes_recorded=actual,
                                 matching_current_dataset=matching_dataset(actual, cfg['dataset_hashes']),
                                 why_not_matched='Old mean/scale2/clip32 targets and TFR content; BF16/LR1e-4/max150; BED/statistics match leakage-safe split',
                                 launch_command=command_line))
    search_roots = [SOURCE, REPO / 'reproducibility/experiments', REPO / 'publication_controls_20260727/runs']
    ath_revalidation = SOURCE.parents[1] / 'revalidation'
    search_roots += sorted(p for p in ath_revalidation.glob('*') if p.is_dir() and ('full_176' in p.name or 'full176' in p.name))
    # Enumerate candidate artifacts without trusting a seed/checkpoint filename as identity.
    candidates = []
    for root in search_roots:
        for path in root.rglob('*.json'):
            if path.name in ('training_summary.json', 'checkpoint_metadata.json', 'run_manifest.json'):
                if any(tag in str(path) for tag in ('full176', 'full_176', 'all_176', 'softclip_atac256_cage64_chip608_no_overlap_epochs100')):
                    candidates.append(str(path))
    baseline_log = SOURCE / 'seed42.training.20260828T082502-0400.log'
    baseline = selected_checkpoint_from_log(baseline_log.read_text())
    result = dict(created_utc=now(), canonical_seed=cfg['canonical_seed'], new_flanking_seeds=cfg['seeds'],
                  canonical_checkpoint=cfg['canonical_checkpoint'], canonical_checkpoint_sha256=cfg['canonical_checkpoint_sha256'],
                  canonical_log_sha256=sha(baseline_log), canonical_log_observations=baseline,
                  prior_full_model_seeds=observations, candidate_artifacts=sorted(set(candidates)),
                  discovery_scope=[str(r) for r in search_roots],
                  conclusion='No matched seed41/43 repeats established in the canonical full-model roots; old seed43/44 are not substitutes. Queue41/43, retain42 as reference.',
                  caveat='No claim that old43/44 had split leakage: recorded BED is already the leakage-safe split; target preprocessing and training protocol are obsolete.')
    with out.open('x') as f:
        json.dump(result, f, indent=2); f.write('\n')
    print(json.dumps(dict(canonical_seed=cfg['canonical_seed'], flanking_seeds=cfg['seeds'], prior_runs=observations), indent=2))


def prepare(out, seed):
    cfg = configuration()
    if seed not in cfg['seeds']:
        raise ValueError(f'Expected verified canonical flanks {cfg["seeds"]}')
    if out.exists():
        raise FileExistsError(f'Refusing existing run: {out}')
    hashes = {}
    for rel, expected in cfg['dataset_hashes'].items():
        p = Path(cfg['data']) / rel; hashes[str(p)] = check_hash(p, expected)
    for path, expected in [(Path(cfg['base_model']) / 'pytorch_model.bin', cfg['base_sha256']),
                           (SOURCE / 'historical_code/finetune_enformer.py', TRAINER_SHA),
                           (SOURCE / 'historical_code/training_utils.py', HELPER_SHA),
                           (Path(cfg['canonical_checkpoint']), cfg['canonical_checkpoint_sha256'])]:
        hashes[str(path)] = check_hash(path, expected)
    # Independent canonical validator: all input coordinates and full float16 targets.
    validator = REPO / 'reproducibility/protocols/preprocessing_ab_20260828/validate_dataset.py'
    spec = importlib.util.spec_from_file_location('seed_repeat_validator', validator)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    bed = module.read_bed(Path(cfg['data']) / 'sequences.bed')
    overlap = module.overlap_counts(bed, context=40960)
    if any(overlap.values()):
        raise ValueError(f'Input overlap detected: {overlap}')
    records = module.validate_records(Path(cfg['data']), bed, Path(cfg['ath_fasta']))
    if records != {'train': 473, 'valid': 46, 'test': 46}:
        raise ValueError('Split cardinality mismatch')
    out.mkdir(parents=True); (out / 'code').mkdir()
    sources = [SOURCE / 'historical_code/finetune_enformer.py', SOURCE / 'historical_code/training_utils.py',
               REPO / 'reproducibility/protocols/evaluate_publication_checkpoint.py', Path(__file__)]
    for source in sources:
        target = out / 'code' / source.name; shutil.copy2(source, target); hashes[str(target)] = sha(target)
    hashes[str(validator)] = sha(validator)
    hashes[cfg['ath_fasta']] = sha(cfg['ath_fasta'])
    manifest = dict(created_utc=now(), seed=seed, config=cfg, input_and_code_sha256=hashes,
                    record_coordinate_validation=records, expanded_input_overlap_counts=overlap,
                    training_command=build_training_command(cfg, out, seed),
                    git_branch=subprocess.check_output(['git', 'branch', '--show-current'], cwd=REPO, text=True).strip(),
                    git_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip())
    write_json(out / 'run_manifest.json', manifest)
    (out / 'git_status.txt').write_text(subprocess.check_output(['git', 'status', '--short'], cwd=REPO, text=True))
    print(json.dumps(dict(status='prepared', seed=seed, out=str(out), records=records, trainer_sha256=TRAINER_SHA)))


def run(out):
    manifest = json.loads((out / 'run_manifest.json').read_text()); cfg = manifest['config']
    if (out / 'execution.json').exists():
        raise FileExistsError('Run already attempted; preserve it')
    started = time.monotonic()
    status = dict(state='verifying', started_utc=now(), seed=manifest['seed'], stage=None,
                  slurm_job_id=os.environ.get('SLURM_JOB_ID'), completed_stages=[])
    def save(): write_json(out / 'execution.json', status)
    def terminate(signum, frame): raise RuntimeError(f'Terminated by signal{signum}')
    signal.signal(signal.SIGTERM, terminate); signal.signal(signal.SIGINT, terminate)
    save()
    try:
        for path, expected in manifest['input_and_code_sha256'].items(): check_hash(path, expected)
        write_json(out / 'environment.json', dict(python=sys.version, executable=sys.executable,
            packages={d.metadata['Name']: d.version for d in importlib.metadata.distributions()},
            slurm={k: v for k, v in os.environ.items() if k.startswith('SLURM_')}))
        env = {**os.environ, 'HF_HUB_OFFLINE': '1', 'TRANSFORMERS_OFFLINE': '1',
               'PYTHONHASHSEED': str(manifest['seed']), 'OMP_NUM_THREADS': '8', 'MKL_NUM_THREADS': '8', 'OPENBLAS_NUM_THREADS': '8'}
        def stage(name, command):
            status.update(state='running', stage=name, stage_started_utc=now()); save()
            write_json(out / (name + '.command.json'), command)
            with (out / (name + '.log')).open('x') as log:
                with subprocess.Popen(['/usr/bin/time', '-v', *command], env=env, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, start_new_session=True) as p:
                    try:
                        for line in p.stdout:
                            log.write(line); log.flush()
                            if '[OOM]' in line or 'Some weights of' in line:
                                raise RuntimeError('OOM/incomplete checkpoint initialization; retained as failed attempt')
                        code = p.wait()
                        if code: raise subprocess.CalledProcessError(code, command)
                    except BaseException:
                        if p.poll() is None:
                            os.killpg(p.pid, signal.SIGTERM)
                            try: p.wait(timeout=15)
                            except subprocess.TimeoutExpired:
                                os.killpg(p.pid, signal.SIGKILL); p.wait()
                        raise
            status['completed_stages'].append(name); save()
        stage('training', manifest['training_command'])
        launcher_seconds = time.monotonic() - started
        text = (out / 'training.log').read_text()
        result = selected_checkpoint_from_log(text)
        if result['checkpoint_epoch_one_based'] is None or result['skipped_nonfinite_validation_batches']:
            raise ValueError('No valid complete-validation selected checkpoint; do not evaluate')
        import torch
        state = torch.load(out / 'model.pth', map_location='cpu', weights_only=True)
        if tuple(state['to_tracks.0.weight'].shape) != (176, 3072): raise ValueError('Wrong output head')
        if any(not torch.isfinite(v).all() for v in state.values() if v.is_floating_point()):
            raise ValueError('Nonfinite selected checkpoint')
        del state
        digest = sha(out / 'model.pth')
        result.update(status='clean_complete', seed=manifest['seed'], checkpoint_sha256=digest,
                      checkpoint_selection=cfg['checkpoint_selection'], validation_values_precision='rounded4dp in archived trainer log',
                      training_launcher_wall_seconds=launcher_seconds, completion_time_utc=now())
        write_json(out / 'training_summary.json', result)
        curves = []
        for line in text.splitlines():
            m = re.match(r'\[(Train|Valid)\] Epoch (\d+) - Avg Loss: (\S+)', line)
            if m: curves.append(dict(split=m[1], epoch=int(m[2]), poisson_nll_rounded=float(m[3])))
        with (out / 'learning_curves.tsv').open('x', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['split', 'epoch', 'poisson_nll_rounded'], delimiter='\t'); w.writeheader(); w.writerows(curves)
        data = Path(cfg['data'])
        stage('evaluation', [cfg['python'], '-u', str(out / 'code/evaluate_publication_checkpoint.py'),
            '--checkpoint', str(out / 'model.pth'), '--checkpoint-sha256', digest,
            '--base-model-dir', cfg['base_model'], '--base-model-sha256', cfg['base_sha256'],
            '--test-glob', str(data / 'tfrecords/test-*.tfr'), '--statistics', str(data / 'statistics.json'),
            '--sequences-bed', str(data / 'sequences.bed'), '--targets', str(data / 'targets.txt'),
            '--outdir', str(out / 'evaluation'), '--repo-root', cfg['repo'], '--batch-size', '2', '--seed', str(manifest['seed']),
            '--rc-tta', '--training-amp-mode', 'fp16', '--model-selection-statement', cfg['checkpoint_selection'] + '; no held-out test/A.lyrata selection'])
        status.update(state='complete', checkpoint_sha256=digest, finished_utc=now())
    except BaseException as exc:
        status.update(state='failed', error=f'{type(exc).__name__}: {exc}', finished_utc=now())
        raise
    finally:
        status['elapsed_seconds'] = time.monotonic() - started; save()


if __name__ == '__main__':
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest='action', required=True)
    a = sub.add_parser('audit'); a.add_argument('--out', type=Path, required=True)
    a = sub.add_parser('prepare'); a.add_argument('--out', type=Path, required=True); a.add_argument('--seed', type=int, required=True)
    a = sub.add_parser('run'); a.add_argument('--run', type=Path, required=True)
    args = p.parse_args()
    if args.action == 'audit': audit_existing(args.out.resolve())
    elif args.action == 'prepare': prepare(args.out.resolve(), args.seed)
    else: run(args.run.resolve())
