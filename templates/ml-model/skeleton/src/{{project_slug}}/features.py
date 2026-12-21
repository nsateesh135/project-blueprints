"""Feature building shared by training AND serving (prevents train/serve skew)."""

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_xy(rows: list[dict], params: dict) -> tuple[list[dict], list[int]]:
    target = params["data"]["target"]
    return [{k: v for k, v in r.items() if k != target} for r in rows], [int(r[target]) for r in rows]


def to_matrix(rows: list[dict], params: dict) -> list[list]:
    f = params["features"]
    return [[float(r[c]) for c in f["numeric"]] + [r[c] for c in f["categorical"]] for r in rows]


def build_preprocessor(params: dict) -> ColumnTransformer:
    f = params["features"]
    n_num = len(f["numeric"])
    return ColumnTransformer(
        [
            ("num", StandardScaler(), list(range(n_num))),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                list(range(n_num, n_num + len(f["categorical"]))),
            ),
        ]
    )
