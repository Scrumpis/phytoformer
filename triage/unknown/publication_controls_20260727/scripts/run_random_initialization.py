#!/usr/bin/env python
"""Isolated launcher that replaces only canonical trunk initialization.

All training/evaluation arguments are forwarded to the production trainer.
The production module's imported ``from_pretrained`` symbol is intercepted
before execution: configuration is read locally, but no checkpoint tensor is
loaded. This script intentionally performs no work unless explicitly invoked.
"""
import hashlib, json, runpy, sys
from pathlib import Path
import torch
import enformer_pytorch
from enformer_pytorch import Enformer
from enformer_pytorch.config_enformer import EnformerConfig

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
BASE=Path("/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c")
sys.path.insert(0, str(REPO/"finetune"))

def random_from_config(model_path, *args, **kwargs):
    if Path(model_path).resolve() != BASE.resolve():
        raise ValueError(f"unexpected model configuration path: {model_path}")
    config=EnformerConfig.from_pretrained(str(BASE), local_files_only=True)
    model=Enformer(config)
    h=hashlib.sha256()
    for name,p in model.state_dict().items():
        h.update(name.encode()); h.update(p.detach().cpu().numpy().tobytes())
    print("[RANDOM_INIT_PROOF] "+json.dumps({
      "mammalian_weights_loaded":False,
      "configuration_path":str(BASE/"config.json"),
      "weights_path_not_read":str(BASE/"pytorch_model.bin"),
      "torch_initial_seed":torch.initial_seed(),
      "trunk_state_sha256":h.hexdigest(),
      "parameter_count":sum(p.numel() for p in model.parameters())}),flush=True)
    return model

def main():
    if "--base_model" not in sys.argv:
        sys.argv.extend(["--base_model",str(BASE)])
    enformer_pytorch.from_pretrained=random_from_config
    runpy.run_path(str(REPO/"finetune/finetune_enformer.py"),run_name="__main__")
if __name__=="__main__": main()
