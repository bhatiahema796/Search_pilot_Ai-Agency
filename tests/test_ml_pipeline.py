from pathlib import Path

import pandas as pd

from src.data_pipeline import clean_and_split_features, load_source_dataset
from src.public_website_data_pipeline import load_raw, prepare_processed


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


def test_public_website_dataset_is_real_and_processed():
    from pathlib import Path

    raw_path = Path(__file__).resolve().parents[1] / "data" / "external" / "raw" / "OnlineNewsPopularity.csv"
    if not raw_path.exists():
        return
    frame = load_raw(raw_path)
    processed, threshold = prepare_processed(frame)
    assert len(frame) == 39644
    assert "high_popularity" in processed
    assert threshold == 1400
