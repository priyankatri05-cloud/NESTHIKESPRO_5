import pandas as pd
import pytest
from telco_analytics.feature_store import FeatureStore


def _df():
    return pd.DataFrame({"a": [1, 2, 3], "b": [4.0, 5.0, 6.0]}, index=[10, 20, 30])


def test_save_and_load_roundtrip(tmp_path):
    fs = FeatureStore(str(tmp_path))
    assert fs.save("feat", _df(), "demo") == 1
    out = fs.load("feat")
    assert list(out.columns) == ["a", "b"] and len(out) == 3


def test_versioning_and_column_selection(tmp_path):
    fs = FeatureStore(str(tmp_path))
    fs.save("feat", _df())
    assert fs.save("feat", _df() * 2) == 2
    assert fs.load("feat", version=1)["a"].tolist() == [1, 2, 3]
    assert fs.load("feat")["a"].tolist() == [2, 4, 6]
    assert list(fs.load("feat", columns=["b"]).columns) == ["b"]


def test_list_and_missing(tmp_path):
    fs = FeatureStore(str(tmp_path))
    fs.save("feat", _df(), "demo")
    assert fs.list().loc[0, "name"] == "feat"
    with pytest.raises(KeyError):
        fs.load("nope")
