"""Small, dependency-free helpers for publication fine-tuning."""


class AccumulationState:
    """Track only batches that successfully contributed gradients."""

    def __init__(self, target_batches):
        if target_batches < 1:
            raise ValueError("target_batches must be positive")
        self.target_batches = int(target_batches)
        self.batches = 0
        self.examples = 0

    def add(self, batch_examples):
        if batch_examples < 1:
            raise ValueError("batch_examples must be positive")
        self.batches += 1
        self.examples += int(batch_examples)
        return self.batches == self.target_batches

    @property
    def has_gradients(self):
        return self.batches > 0

    @property
    def gradient_scale_correction(self):
        """Rescale gradients accumulated as loss/target_batches to their mean."""
        if not self.has_gradients:
            raise ValueError("no accumulated gradients")
        return self.target_batches / self.batches

    def reset(self):
        self.batches = 0
        self.examples = 0


class AmpOverflowState:
    """Classify isolated AMP overflows separately from persistent overflow."""

    def __init__(self, max_consecutive, minimum_scale):
        if max_consecutive < 2:
            raise ValueError("max_consecutive must be at least 2")
        if minimum_scale <= 0:
            raise ValueError("minimum_scale must be positive")
        self.max_consecutive = int(max_consecutive)
        self.minimum_scale = float(minimum_scale)
        self.consecutive = 0
        self.total = 0

    def record(self, overflow, scale_after=None):
        if not overflow:
            self.consecutive = 0
            return None
        if scale_after is None:
            raise ValueError("AMP overflow requires a post-update scaler value")
        self.consecutive += 1
        self.total += 1
        if scale_after <= self.minimum_scale:
            return "amp_scale_reached_minimum"
        if self.consecutive >= self.max_consecutive:
            return "persistent_amp_overflow"
        return None


def require_cuda(cuda_available):
    """Fail instead of silently running the publication trainer on CPU."""
    if not cuda_available:
        raise RuntimeError(
            "CUDA is required for publication fine-tuning but is unavailable"
        )


def rescale_gradients(parameters, correction):
    """Multiply each existing gradient in place by a normalization correction."""
    for parameter in parameters:
        if parameter.grad is not None:
            parameter.grad.mul_(correction)
