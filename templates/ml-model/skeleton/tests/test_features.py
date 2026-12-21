from {{project_slug}}.config import load_params
from {{project_slug}}.features import split_xy, to_matrix

PARAMS = load_params("configs/params.yaml")


def test_split_and_matrix_shapes():
    rows = [{"x1": "1.0", "x2": "2.0", "segment": "a", "label": "1"}]
    X, y = split_xy(rows, PARAMS)
    assert y == [1]
    assert to_matrix(X, PARAMS) == [[1.0, 2.0, "a"]]
