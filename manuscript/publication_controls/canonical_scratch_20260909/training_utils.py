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
