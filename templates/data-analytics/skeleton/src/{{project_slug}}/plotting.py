"""Consistent figures, saved where the report expects them."""

from pathlib import Path

from matplotlib.figure import Figure

FIG_DIR = Path(__file__).resolve().parents[2] / "reports" / "figures"


def save_fig(fig: Figure, name: str) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path
