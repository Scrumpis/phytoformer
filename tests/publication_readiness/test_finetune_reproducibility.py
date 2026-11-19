import argparse
import ast
from pathlib import Path


TRAINER = (
    Path(__file__).resolve().parents[2] / "finetune" / "finetune_enformer.py"
)
SLURM = (
    Path(__file__).resolve().parents[2]
    / "reproducibility" / "protocols"
    / "slurm"
    / "finetune_full_176_no_overlap.sb"
)


def trainer_tree():
    return ast.parse(TRAINER.read_text(), filename=str(TRAINER))


def extracted_get_args():
    tree = trainer_tree()
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "get_args"
    )
    module = ast.Module(body=[function], type_ignores=[])
    namespace = {"argparse": argparse}
    exec(compile(module, str(TRAINER), "exec"), namespace)
    return namespace["get_args"]


def test_seed_and_base_model_arguments_parse_with_publication_defaults():
    args = extracted_get_args()([])
    assert args.seed == 42
    assert args.base_model == "EleutherAI/enformer-official-rough"

    args = extracted_get_args()(
        ["--seed", "17", "--base_model", "/immutable/model/snapshot"]
    )
    assert args.seed == 17
    assert args.base_model == "/immutable/model/snapshot"


def test_all_relevant_rngs_are_seeded_before_model_construction():
    tree = trainer_tree()
    calls = [
        ast.unparse(node)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
    ]
    assert "random.seed(args.seed)" in calls
    assert "np.random.seed(args.seed)" in calls
    assert "torch.manual_seed(args.seed)" in calls
    assert "torch.cuda.manual_seed_all(args.seed)" in calls

    source = TRAINER.read_text()
    assert source.index("random.seed(args.seed)") < source.index(
        "from_pretrained(args.base_model)"
    )


def test_dataloaders_explicitly_use_the_single_process_iterator():
    tree = trainer_tree()
    loaders = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "DataLoader"
    ]
    assert len(loaders) == 2
    for loader in loaders:
        keywords = {keyword.arg: keyword.value for keyword in loader.keywords}
        assert ast.literal_eval(keywords["num_workers"]) == 0
        assert "shuffle" not in keywords


def test_publication_wrapper_pins_corrected_data_and_base_snapshot():
    source = SLURM.read_text()
    assert (
        'DATA_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/'
        'preprocess/tair10_targets_no_overlap"'
        in source
    )
    assert 'TRAIN_GLOB="${DATA_ROOT}/tfrecords/train-*.tfr"' in source
    assert 'VALID_GLOB="${DATA_ROOT}/tfrecords/valid-*.tfr"' in source
    assert "/preprocess/tair10_targets/tfrecords/" not in source
    assert "eval_enformer_v6_masked.py" not in source
    assert "eval_enformer.py" not in source
    assert "finetune/dev/" not in source
    assert "affe5713ae9017460706a44108289b13c5fee16c" in source
    assert (
        "99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
        in source
    )
    assert "--seed 42" in source
    assert "--warmup_steps 625" in source
    assert "--warmup_steps 5000" not in source
