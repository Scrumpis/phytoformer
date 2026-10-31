"""Species-independent interval callers for binned chromatin signal.

Coordinates are zero-based half-open. The caller never fills missing bins or
joins across a window/scaffold boundary. Input signal resolution is preserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence
from bisect import bisect_left, bisect_right
import math
import numpy as np


@dataclass(frozen=True)
class SignalBin:
    chrom: str
    start: int
    end: int
    score: float
    window: str = ""


@dataclass(frozen=True)
class Interval:
    chrom: str
    start: int
    end: int
    summit: int
    score: float
    window: str = ""
    method: str = ""
    core_start: int | None = None
    core_end: int | None = None

    @property
    def width(self) -> int:
        return self.end - self.start


def _validate(bins: Sequence[SignalBin]) -> None:
    last_by_key = {}
    for b in bins:
        if b.start < 0 or b.end <= b.start or not math.isfinite(b.score):
            raise ValueError(f"invalid bin: {b}")
        key = (b.window,b.chrom)
        if key in last_by_key:
            previous_start,previous_end=last_by_key[key]
            if b.start < previous_start:
                raise ValueError("bins must be coordinate-sorted within each window/chromosome")
            if b.start < previous_end:
                raise ValueError("overlapping bins are ambiguous and are not supported")
        last_by_key[key]=(b.start,b.end)


def percentile_cutoff(bins: Sequence[SignalBin], percentile: float) -> float:
    """Return inclusive cutoff where percentile is the upper-tail fraction."""
    if not 0 < percentile < 1:
        raise ValueError("percentile must be between 0 and 1")
    if not bins:
        return math.inf
    return float(np.quantile([b.score for b in bins], 1.0 - percentile, method="linear"))


def _runs(bins: Sequence[SignalBin], selected: Sequence[bool], method: str,
          core_flags: Sequence[bool] | None = None) -> list[Interval]:
    _validate(bins)
    out: list[Interval] = []
    i = 0
    while i < len(bins):
        if not selected[i]:
            i += 1
            continue
        j = i + 1
        while (j < len(bins) and selected[j]
               and bins[j].window == bins[j-1].window
               and bins[j].chrom == bins[j-1].chrom
               and bins[j].start == bins[j-1].end):
            j += 1
        block = bins[i:j]
        best = max(range(len(block)), key=lambda k: (block[k].score, -k))
        core = [k for k in range(len(block)) if core_flags is not None and core_flags[i+k]]
        out.append(Interval(block[0].chrom, block[0].start, block[-1].end,
                            block[best].start + (block[best].end-block[best].start)//2,
                            block[best].score, block[0].window, method,
                            block[core[0]].start if core else None,
                            block[core[-1]].end if core else None))
        i = j
    return out


def call_percentile(bins: Sequence[SignalBin], upper_tail: float, method: str = "percentile") -> list[Interval]:
    """A. Join bins at or above one global upper-tail score percentile."""
    _validate(bins)
    cutoff = percentile_cutoff(bins, upper_tail)
    return _runs(bins, [b.score >= cutoff for b in bins], f"{method}:q{upper_tail:g}")
