import math
from pathlib import Path

import pytest

from finetune.training_utils import (
    AccumulationState,
    AmpOverflowState,
    require_cuda,
    rescale_gradients,
)


TRAINER = (
    Path(__file__).resolve().parents[2] / "finetune" / "finetune_enformer.py"
)


def batch_sizes(num_examples, batch_size):
    full, remainder = divmod(num_examples, batch_size)
    return [batch_size] * full + ([remainder] if remainder else [])


def accumulation_groups(sizes, accumulation_steps, skipped=()):
    state = AccumulationState(accumulation_steps)
    groups = []
    contributing_examples = 0
    for batch_index, size in enumerate(sizes, 1):
        if batch_index in skipped:
            continue
        contributing_examples += size
        if state.add(size):
            groups.append((state.batches, state.examples))
            state.reset()
    if state.has_gradients:
        groups.append((state.batches, state.examples))
        state.reset()
    return groups, contributing_examples


def test_473_examples_produce_30_updates_and_use_every_example():
    sizes = batch_sizes(473, 2)
    groups, contributing_examples = accumulation_groups(sizes, 8)

    assert len(sizes) == math.ceil(473 / 2) == 237
    assert len(groups) == 30
    assert groups[:-1] == [(8, 16)] * 29
    assert groups[-1] == (5, 9)
    assert contributing_examples == sum(examples for _, examples in groups) == 473


def test_partial_group_normalization_uses_five_batches_not_eight():
    state = AccumulationState(8)
    for size in [2, 2, 2, 2, 1]:
        state.add(size)

    assert state.batches == 5
    assert state.examples == 9
    assert state.gradient_scale_correction == pytest.approx(8 / 5)

    class FakeGradient:
        def __init__(self):
            self.multiplier = 1.0

        def mul_(self, value):
            self.multiplier *= value

    class FakeParameter:
        def __init__(self, with_gradient=True):
            self.grad = FakeGradient() if with_gradient else None

    parameters = [FakeParameter(), FakeParameter(with_gradient=False)]
    rescale_gradients(parameters, state.gradient_scale_correction)
    assert parameters[0].grad.multiplier == pytest.approx(8 / 5)


def test_skipped_invalid_batches_do_not_advance_accumulation():
    sizes = batch_sizes(473, 2)
    skipped = {3, 8, 237}
    groups, contributing_examples = accumulation_groups(sizes, 8, skipped)

    assert len(groups) == 30
    assert groups[-1][0] == 2
    assert sum(batches for batches, _ in groups) == 234
    assert contributing_examples == 468
    assert contributing_examples == 473 - sizes[2] - sizes[7] - sizes[236]


def test_oom_reset_discards_the_current_partial_group_consistently():
    state = AccumulationState(8)
    state.add(2)
    state.add(2)
    state.reset()  # mirrors optimizer.zero_grad plus state.reset in OOM handler

    assert not state.has_gradients
    assert state.batches == 0
    assert state.examples == 0
    assert "optimizer.zero_grad(set_to_none=True)\n                accumulation.reset()" in TRAINER.read_text()


def test_cuda_unavailable_fails():
    with pytest.raises(RuntimeError, match="CUDA is required"):
        require_cuda(False)
    require_cuda(True)


def test_isolated_amp_overflow_is_not_a_failure_and_finite_step_resets_streak():
    state = AmpOverflowState(max_consecutive=3, minimum_scale=1.0)

    assert state.record(True, scale_after=32768) is None
    assert state.consecutive == 1
    assert state.total == 1
    assert state.record(False) is None
    assert state.consecutive == 0
    assert state.total == 1


def test_repeated_amp_overflow_and_scale_floor_are_explicit_failures():
    persistent = AmpOverflowState(max_consecutive=3, minimum_scale=1.0)
    assert persistent.record(True, scale_after=32768) is None
    assert persistent.record(True, scale_after=16384) is None
    assert persistent.record(True, scale_after=8192) == "persistent_amp_overflow"

    floor = AmpOverflowState(max_consecutive=8, minimum_scale=1.0)
    assert floor.record(True, scale_after=1.0) == "amp_scale_reached_minimum"
