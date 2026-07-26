import importlib.util
import json
from pathlib import Path

import torch


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "finetune" / "eval_enformer.py"
SPEC = importlib.util.spec_from_file_location("probe_eval", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TinyProbe(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.enformer = torch.nn.Linear(4, 1, bias=False)
        self.to_tracks = torch.nn.Sequential(
            torch.nn.Linear(1, 1),
            torch.nn.Softplus(),
        )

    def forward(self, sequence):
        return self.to_tracks(self.enformer(sequence))


def batches():
    sequence = torch.tensor(
        [
            [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]],
            [[0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]],
        ]
    )
    target = torch.tensor([[[1.0], [2.0]], [[2.0], [1.0]]])
    return [(sequence, target)]


def train_with_validation_trace(tmp_path, seed):
    tmp_path.mkdir(parents=True, exist_ok=True)
    model = TinyProbe()
    torch.manual_seed(seed)
    for parameter in model.parameters():
        torch.nn.init.constant_(parameter, 0.25)
    checkpoint = tmp_path / "probe.pth"
    metadata = tmp_path / "probe.json"
    observed = iter([1.0, 2.0, 3.0])
    original = MODULE.validate_linear_probe
    MODULE.validate_linear_probe = lambda *_: next(observed)
    try:
        result = MODULE.train_linear_probe(
            model=model,
            train_loader=batches(),
            valid_loader=batches(),
            steps=3,
            lr=3e-4,
            wd=1e-4,
            dev=torch.device("cpu"),
            validation_interval=1,
            checkpoint_path=str(checkpoint),
            metadata_path=str(metadata),
            seed=seed,
            reverse_complement=True,
            shuffle_buffer=8,
        )
    finally:
        MODULE.validate_linear_probe = original
    return model, checkpoint, json.loads(metadata.read_text()), result


def test_trunk_is_frozen_and_head_is_trainable(tmp_path):
    model, _, _, _ = train_with_validation_trace(tmp_path, 42)
    assert all(not parameter.requires_grad
               for parameter in model.enformer.parameters())
    assert all(parameter.requires_grad
               for parameter in model.to_tracks.parameters())


def test_earlier_validation_checkpoint_is_selected_and_restored(tmp_path):
    model, checkpoint, metadata, _ = train_with_validation_trace(tmp_path, 42)
    assert metadata["selected_optimizer_step"] == 1
    assert metadata["validation_poisson_nll"] == 1.0
    assert [row["optimizer_step"] for row in metadata["validation_trace"]] == [
        1, 2, 3
    ]
    selected_state = torch.load(checkpoint, map_location="cpu", weights_only=True)
    for name, value in model.state_dict().items():
        torch.testing.assert_close(value, selected_state[name])


def test_test_data_is_never_used_for_probe_selection(tmp_path):
    _, _, metadata, _ = train_with_validation_trace(tmp_path, 42)
    assert metadata["test_used_for_selection"] is False
    assert "test" not in MODULE.train_linear_probe.__code__.co_varnames


def test_iterator_restart_does_not_cache_iterable():
    class TwoBatchLoader:
        def __init__(self):
            self.iterations = 0

        def __iter__(self):
            self.iterations += 1
            yield 1
            yield 2

    loader = TwoBatchLoader()
    iterator = MODULE.restarting_batches(loader)
    assert [next(iterator) for _ in range(5)] == [1, 2, 1, 2, 1]
    assert loader.iterations == 3
    assert not hasattr(iterator, "saved")


def test_rc_augmentation_is_training_only_and_reproducible():
    sequence = torch.arange(32.0).reshape(2, 4, 4)
    target = torch.arange(16.0).reshape(2, 4, 2)
    first = MODULE.augment_probe_batch(
        sequence, target, torch.Generator().manual_seed(7), True
    )
    second = MODULE.augment_probe_batch(
        sequence, target, torch.Generator().manual_seed(7), True
    )
    torch.testing.assert_close(first[0], second[0])
    torch.testing.assert_close(first[1], second[1])
    assert "augment_probe_batch" not in (
        MODULE.validate_linear_probe.__code__.co_names
    )


def test_same_seed_reproduces_selected_checkpoint_state(tmp_path):
    first_model, _, first_metadata, _ = train_with_validation_trace(
        tmp_path / "first", 42
    )
    second_model, _, second_metadata, _ = train_with_validation_trace(
        tmp_path / "second", 42
    )
    assert first_metadata["selected_optimizer_step"] == (
        second_metadata["selected_optimizer_step"]
    )
    assert first_metadata["validation_trace"] == second_metadata[
        "validation_trace"
    ]
    for first, second in zip(
        first_model.state_dict().values(), second_model.state_dict().values()
    ):
        torch.testing.assert_close(first, second)
