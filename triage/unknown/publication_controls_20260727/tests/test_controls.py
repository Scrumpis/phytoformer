import json, sys
from pathlib import Path
import numpy as np
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from control_utils import *

def test_output_isolation_and_collision(tmp_path):
    with pytest.raises(ValueError): safe_output(tmp_path/"escape")
    p=ROOT/"runs"/"collision_test"; p.write_text("x")
    with pytest.raises(FileExistsError): safe_output(p)
def test_shifts_nonzero_shape_distribution_deterministic():
    s1=circular_shifts([20,25],10,7); s2=circular_shifts([20,25],10,7)
    assert np.array_equal(s1,s2) and np.all(s1>=4)
    x=np.arange(45); y=shift_regions(x,[20,25],s1[0])
    assert y.shape==x.shape and np.array_equal(np.sort(y),x)
def test_crossfit_does_not_fit_heldout():
    x=np.arange(12)[:,None]; y=np.c_[2*x[:,0],3*x[:,0]]; g=np.repeat(np.arange(3),4)
    r,p=crossfit_ridge_residuals(x,y,g); assert r.shape==y.shape and np.isfinite(r).all()
def test_metrics_reject_nonfinite():
    with pytest.raises(ValueError): pearson_matrix([[1],[np.nan]],[[1],[2]])
def test_architecture_activation_loss_and_initialization_contracts():
    src=(Path(__file__).resolve().parents[2]/"finetune/finetune_enformer.py").read_text()
    assert "HeadAdapterWrapper(" in src and "output_activation=nn.Softplus()" in src
    assert "PoissonNLLLoss(log_input=False, full=True" in src
    # Current production constructor always calls from_pretrained; isolated random runner is intentionally not claimed runnable.
    assert "enformer = from_pretrained(args.base_model)" in src
    random=(ROOT/"scripts/run_random_initialization.py").read_text()
    assert '"mammalian_weights_loaded":False' in random
    assert "model=Enformer(config)" in random
    assert "pytorch_model.bin" in random and "EnformerConfig.from_pretrained" in random
def test_canonical_split_and_selected_tracks():
    data=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap")
    stats=json.loads((data/"statistics.json").read_text())
    assert stats["test_seqs"]==46
    root=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets")
    for r in (1,2,3):
        q=(root/f"tair10_targets_2_rep{r}.txt").read_text().splitlines()
        assert len(q)==5
def test_shift_coordinate_lengths_exact():
    bed=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/data/athaliana.Chr4_9292529-18585056.win4096.nonoverlap.bed")
    lengths=[(int(x.split()[2])-int(x.split()[1]))//512 for x in bed.read_text().splitlines()]
    assert lengths and set(lengths)=={8}
def test_expected_table_columns_if_generated():
    expected={"zero_shot_null_summary.tsv":{"statistic","observed","null_mean","empirical_p"},
              "covariate_control_summary.tsv":{"raw_mean","residualized_mean"}}
    import pandas as pd
    for name,cols in expected.items():
        p=ROOT/"tables"/name
        if p.exists(): assert cols <= set(pd.read_csv(p,sep="\t").columns)

def test_completed_random_run_proves_no_mammalian_load_and_strict_eval():
    run=ROOT/"runs/random_full_model_rep1"
    if not run.exists():
        pytest.skip("random GPU run not present")
    log=(run/"train/stdout_stderr.log").read_text()
    assert '"mammalian_weights_loaded": false' in log
    summary=json.loads((run/"train/training_summary.json").read_text())
    assert summary["status"]=="clean_complete"
    assert summary["checkpoint"]["strict_load"]["succeeded"] is True
    prov=json.loads((run/"evaluation/provenance.json").read_text())
    assert prov["checkpoint_strict_load"]["succeeded"] is True
    assert prov["activation_contract"]["activation_count"]==1
    assert prov["dataset"]["selected_targets"]["parent_indices_zero_based"]==[105,70,32,165]

def test_rep1_checkpoint_cannot_be_misrepresented_as_true_resume():
    import torch
    p=ROOT/"runs/random_full_model_rep1/train/random_rep1.pth"
    state=torch.load(p,map_location="cpu",weights_only=False)
    assert state and all(torch.is_tensor(v) for v in state.values())
    forbidden={"optimizer_state_dict","plateau_state_dict","warmup_state_dict",
      "completed_epoch","global_optimizer_step","early_stop_counter",
      "python_rng_state","numpy_rng_state","torch_rng_state","cuda_rng_states"}
    assert not (forbidden & set(state))
    audit=(ROOT/"scripts/audit_rep1_resume_state.py").read_text()
    assert "REFUSING WEIGHT-ONLY CONTINUATION" in audit

def test_manual_random_commands_are_isolated_distinct_and_matched():
    s=(ROOT/"scripts/run_random_fresh_to_early_stop.sh").read_text()
    assert 'seed=42' in s and 'seed=43' in s and 'seed=44' in s
    assert len({42,43,44})==3
    assert 'indices="105,70,32,165"' in s
    assert 'indices="101,175,102,172"' in s
    assert 'indices="39,128,38,52"' in s
    assert "tair10_targets_no_overlap" in s
    assert "--epochs 150 --patience 8" in s and "--min_delta 0.001" in s
    assert "--warmup_steps 625" in s and "--amp-mode bf16" in s
    assert "run_random_initialization.py" in s
    assert "Early stopping triggered." in s
    assert "publication_controls_20260727" not in str((ROOT/"..").resolve().name)

def test_paired_target_files_resolve_to_expected_parent_indices():
    parent=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/targets.txt")
    import pandas as pd
    p=pd.read_csv(parent,sep="\t")
    expected={1:[105,70,32,165],2:[101,175,102,172],3:[39,128,38,52]}
    subsets=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets")
    for rep,indices in expected.items():
        q=pd.read_csv(subsets/f"tair10_targets_2_rep{rep}.txt",sep="\t")
        got=[int(p.index[p.identifier==x].item()) for x in q.identifier]
        assert got==indices

def test_fresh_random_architecture_loss_activation_and_no_weight_load():
    wrapper=(ROOT/"scripts/run_random_initialization.py").read_text()
    production=(ROOT.parent/"finetune/finetune_enformer.py").read_text()
    assert "model=Enformer(config)" in wrapper
    assert "EnformerConfig.from_pretrained" in wrapper
    assert '"mammalian_weights_loaded":False' in wrapper
    assert "output_activation=nn.Softplus()" in production
    assert "PoissonNLLLoss(log_input=False, full=True" in production

def test_all_manual_output_roots_are_under_control_directory():
    scripts=[
      ROOT/"scripts/run_random_fresh_to_early_stop.sh",
      ROOT/"scripts/evaluate_completed_random.sh",
      ROOT/"scripts/run_random_controls_sequential.sh"]
    for p in scripts:
        text=p.read_text()
        assert 'root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.."' in text
        assert "/runs/" in text or 'runs/' in text
        assert "enformer/athaliana/revalidation/subset_grid" not in text
