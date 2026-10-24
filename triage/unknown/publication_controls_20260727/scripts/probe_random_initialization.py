#!/usr/bin/env python
"""Short CUDA construction/forward proof without training or data reads."""
import argparse, hashlib, json
from pathlib import Path
import torch
from torch import nn
from enformer_pytorch import Enformer
from enformer_pytorch.config_enformer import EnformerConfig
from enformer_pytorch.finetune import HeadAdapterWrapper

BASE=Path("/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--replicate",type=int,choices=(1,2,3),required=True)
    args=p.parse_args()
    assert torch.cuda.is_available(), "CUDA unavailable"
    torch.manual_seed(args.seed); torch.cuda.manual_seed_all(args.seed)
    config=EnformerConfig.from_pretrained(str(BASE),local_files_only=True)
    trunk=Enformer(config)
    h=hashlib.sha256()
    for name,tensor in trunk.state_dict().items():
        h.update(name.encode()); h.update(tensor.detach().numpy().tobytes())
    model=HeadAdapterWrapper(
        enformer=trunk,num_tracks=4,post_transformer_embed=False,
        output_activation=nn.Softplus()).cuda().eval()
    with torch.no_grad(), torch.amp.autocast(device_type="cuda",dtype=torch.bfloat16):
        y=model(torch.zeros((1,196608,4),device="cuda"))
    assert y.shape==(1,896,4) and torch.isfinite(y).all() and (y>=0).all()
    print(json.dumps({
      "replicate":args.replicate,"seed":args.seed,
      "mammalian_weights_loaded":False,
      "configuration_read":str(BASE/"config.json"),
      "mammalian_weight_file_read":False,
      "trunk_parameter_count":sum(x.numel() for x in trunk.parameters()),
      "trunk_state_sha256":h.hexdigest(),"output_shape":list(y.shape),
      "output_activation_count":1,"cuda_device":torch.cuda.get_device_name(0),
    },indent=2))
if __name__=="__main__": main()
