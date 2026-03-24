"""
Uncertainty helpers using entropy over class probabilities.
"""

from __future__ import annotations

import math
from typing import Dict


def entropy(probabilities: Dict[str, float]) -> float:
    """Shannon entropy helper."""

    eps = 1e-9
    return -sum(p * math.log(p + eps, 2) for p in probabilities.values())


def is_uncertain(probabilities: Dict[str, float], threshold: float = 1.0) -> bool:
    """Return True when entropy surpasses threshold."""

    return entropy(probabilities) > threshold
