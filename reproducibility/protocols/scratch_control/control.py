"""Frozen task, explicit initialization and non-training control helpers."""
import builtins
import contextlib
import csv
import hashlib
import io
import json
import math
import random
import sys
import importlib.util
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
DATA = Path('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap')
BASE = Path('/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c')
PYTHON = sys.executable
MANIFEST = REPO/'reproducibility/protocols/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt'
MANIFEST_SHA = '90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d'
COMPARATOR = json.loads((REPO/'reproducibility/protocols/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text())['full_model']


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()


def write_json(path, data):
    path = Path(path)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    temp.replace(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def package_file(name):
    """Resolve a hash-pinned package resource in the active interpreter."""
    package, relative = name.split('/', 1)
    spec = importlib.util.find_spec(package)
    require(spec is not None and spec.origin is not None, f'Missing package: {package}')
    return Path(spec.origin).parent / relative


def verify_environment(environment):
    """Accept only the original runtime or the evidence-bound native SIF."""
    import importlib.metadata
    for name, version in environment['packages'].items():
        require(importlib.metadata.version(name) == version, f'Pinned package version mismatch: {name}')
    version = list(sys.version_info[:3])
    if version == environment['python_version']:
        return {'profile': 'canonical_python', 'executable': sys.executable}
    native = environment.get('native_sif', {})
    require(version == native.get('python_version'), 'Pinned Python version mismatch')
    require(Path('/.singularity.d').is_dir(), 'Native SIF profile requires container execution')
    image = os.environ.get('APPTAINER_CONTAINER') or os.environ.get('SINGULARITY_CONTAINER')
    require(image and Path(image).is_file(), 'SIF image must be bound read-only for identity verification')
    require(sha(image) == native['image_sha256'], 'SIF image hash mismatch')
    for name, version in native['packages'].items():
        require(importlib.metadata.version(name) == version, f'Native package version mismatch: {name}')
    import torch
    require(torch.__version__ == native['torch_runtime'] and
            torch.version.cuda == native['cuda'] and
            torch.backends.cudnn.version() == native['cudnn'], 'Native CUDA runtime mismatch')
    for name, digest in native['equivalence_evidence'].items():
        require(sha(ROOT/name) == digest, f'Native equivalence evidence mismatch: {name}')
    return {'profile': 'native_sif', 'executable': sys.executable,
            'image': image, 'image_sha256': native['image_sha256']}


def verify_sources():
    lock = json.loads((ROOT/'source_lock.json').read_text())
    for name, expected in lock.items():
        p = package_file(name[len('package:'):]) if name.startswith('package:') else (
            Path(name) if Path(name).is_absolute() else ROOT/name)
        require(sha(p) == expected, f'Source/config identity mismatch: {p}')
    environment=json.loads((ROOT/'environment_lock.json').read_text())
    verify_environment(environment)
    return lock


def verify_data():
    contract = json.loads((ROOT/'dataset_manifest.json').read_text())
    require(contract['dataset_id'] == 'dataset_403c3e65774b1253', 'Wrong dataset ID')
    observed = {rel: sha(DATA/rel) for rel in contract['files']}
    require(observed == contract['files'], 'Canonical dataset hash mismatch')
    require(sha(MANIFEST) == MANIFEST_SHA == observed['targets.txt'], 'Target manifest mismatch')
    rows = list(csv.DictReader((DATA/'targets.txt').open(), delimiter='\t'))
    require([int(r['index']) for r in rows] == list(range(176)), 'Target order/count')
    require(len({r['identifier'] for r in rows}) == 176, 'Duplicate target IDs')
    counts = Counter(r['description'].split(':')[0].upper() for r in rows)
    require(counts == {'ATAC': 64, 'CHIP': 109, 'CAGE': 3}, 'Assay counts')
    for r in rows:
        assay = r['description'].split(':')[0].upper()
        require(r['sum_stat'] == 'sum' and float(r['scale']) == 1 and
                float(r['clip_soft']) == {'ATAC':256, 'CHIP':608, 'CAGE':64}[assay], 'Target preprocessing')
    stats = json.loads((DATA/'statistics.json').read_text())
    for k,v in dict(num_targets=176,seq_length=196608,pool_width=128,crop_bp=40960,
                    target_length=896,train_seqs=473,valid_seqs=46,test_seqs=46).items():
        require(stats[k] == v, f'Wrong statistics: {k}')
    windows = [l.split() for l in (DATA/'sequences.bed').read_text().splitlines()]
    require(Counter(w[3] for w in windows) == {'train':473,'valid':46,'test':46}, 'Split counts')
    for i,a in enumerate(windows):
        require(int(a[2])-int(a[1]) == 896*128, 'BED must describe central target interval')
        for b in windows[i+1:]:
            if a[0] == b[0]:
                require(max(int(a[1])-40960,int(b[1])-40960) >=
                        min(int(a[2])+40960,int(b[2])+40960), 'Full input overlap')
    return dict(dataset_id=contract['dataset_id'],root=str(DATA),hashes=observed,
                manifest=str(MANIFEST),manifest_sha256=MANIFEST_SHA,statistics=stats,
                assay_counts=dict(counts),split_counts=dict(Counter(w[3] for w in windows)),
                input_overlap_count=0)


@contextlib.contextmanager
def prohibit_learned_loads():
    """Active through random construction/training; allow only intrinsic gamma table.

    Any state-dict load (including an empty one) is prohibited. The evaluator is
    a separate process and is not run within this guard.
    """
    import torch
    from unittest.mock import patch
    gamma = package_file('enformer_pytorch/precomputed/tf_gammas.pt')
    original_load = torch.load
    original_open, original_io_open = builtins.open, io.open
    def denied(*args, **kwargs):
        raise RuntimeError('Random initialization forbids loading learned pretrained state_dicts')
    def guarded_load(file, *args, **kwargs):
        if isinstance(file, (str, Path)) and Path(file).resolve() == gamma.resolve():
            return original_load(file, *args, **kwargs)
        return denied()
    def guard_open(original):
        def inner(file, *args, **kwargs):
            if isinstance(file, (str, Path)):
                p = Path(file)
                mode = args[0] if args else kwargs.get('mode', 'r')
                if 'r' in mode and (p.name == 'pytorch_model.bin' or p.suffix == '.safetensors'):
                    denied()
            return original(file, *args, **kwargs)
        return inner
    with patch.object(torch, 'load', guarded_load), patch.object(torch.nn.Module, 'load_state_dict', denied), \
         patch('builtins.open', guard_open(original_open)), patch('io.open', guard_open(original_io_open)):
        from enformer_pytorch import Enformer
        with patch.object(Enformer, 'from_pretrained', denied):
            yield


def state_hash(model):
    h = hashlib.sha256()
    for name,t in model.state_dict().items():
        a = t.detach().cpu().contiguous()
        h.update(name.encode()); h.update(str(a.dtype).encode())
        h.update(str(tuple(a.shape)).encode()); h.update(a.numpy().tobytes())
    return h.hexdigest()


def construct_base(initialization, base_model):
    from enformer_pytorch import Enformer, from_pretrained
    from enformer_pytorch.config_enformer import EnformerConfig
    require(Path(base_model).resolve() == BASE.resolve(), 'Only pinned LOCAL snapshot is allowed')
    if initialization == 'random':
        return Enformer(EnformerConfig.from_pretrained(str(BASE), local_files_only=True))
    require(initialization == 'pretrained', 'Unknown initialization')
    return from_pretrained(str(BASE), local_files_only=True)


def initialization_proof(model, mode, seed):
    cfg = model.enformer.config.to_dict()
    for k,v in dict(dim=1536,depth=11,heads=8,attn_dim_key=64,num_downsamples=7,
                    target_length=896,dropout_rate=.4,attn_dropout=.05,pos_dropout=.01).items():
        require(cfg[k] == v, f'Architecture mismatch: {k}')
    gamma_flags = [m.use_tf_gamma for m in model.modules() if m.__class__.__name__ == 'Attention']
    require(gamma_flags == [False]*11, 'Attention gamma mismatch')
    require(tuple(model.to_tracks[0].weight.shape) == (176,3072), 'Plant head mismatch')
    return dict(initialization=mode,config_source=str(BASE/'config.json'),config_sha256=sha(BASE/'config.json'),
                learned_pretrained_state_dict_loaded=mode=='pretrained',seed=seed,
                initial_model_state_sha256=state_hash(model),architecture=cfg,
                use_tf_gamma=gamma_flags,parameter_count=sum(p.numel() for p in model.parameters()),
                trainable_parameter_count=sum(p.numel() for p in model.parameters() if p.requires_grad),
                plant_head_shape=list(model.to_tracks[0].weight.shape),
                state_key_count=len(model.state_dict()),intrinsic_gamma_table_allowed=True)


def seed_all(seed):
    import numpy as np
    import torch
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def checkpoint_improves(best, value, min_delta):
    return (best-value) > min_delta


def numerical_boundary(state, performed, scale):
    state['attempted'] += 1
    state['successful'] += int(performed)
    state['suppressed'] += int(not performed)
    state['consecutive'] = 0 if performed else state['consecutive']+1
    if not performed and (state['consecutive'] >= 8 or scale <= 1):
        raise RuntimeError('Severe FP16 instability: eight consecutive suppressed updates or scale <=1; no BF16 fallback')
    return performed


def choose_candidate(records):
    require({r['candidate'] for r in records} == {'A','B'} and len(records)==2, 'Both candidates required')
    require(all(math.isfinite(r['best_validation_nll']) for r in records), 'Nonfinite candidate validation score')
    return min(records, key=lambda r:(r['best_validation_nll'],r['candidate']))
