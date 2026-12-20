from pathlib import Path

import pandas as pd

from src.data_pipeline import clean_and_split_features, load_source_dataset


def test_real_dataset_loads():
    frame = load_source_dataset()
    assert len(frame) == 569
    assert frame["target"].nunique() == 2


def test_cleaning_preserves_features():
    frame = load_source_dataset()
    features, target = clean_and_split_features(frame)
    assert len(features) == len(target)
    assert "target" not in features
    assert features.shape[1] == 30
