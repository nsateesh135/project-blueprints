import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "monitoring"))

from drift import psi  # noqa: E402


def test_psi_zero_for_same_distribution():
    data = [i / 100 for i in range(100)]
    assert psi(data, data) < 0.01


def test_psi_large_for_shifted_distribution():
    data = [i / 100 for i in range(100)]
    assert psi(data, [x + 0.5 for x in data]) > 0.2
