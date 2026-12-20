from pathlib import Path

import pandas as pd
from sklearn.datasets import load_breast_cancer


def load_source_dataset() -> pd.DataFrame:
    dataset = load_breast_cancer(as_frame=True)
    frame = dataset.frame.copy()
    frame["target_name"] = frame["target"].map(
        {index: name for index, name in enumerate(dataset.target_names)}
    )
    return frame


def save_raw_data(output_path: Path) -> pd.DataFrame:
    frame = load_source_dataset()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_path, index=False)
    return frame


def clean_and_split_features(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    data = frame.drop(columns=["target_name"], errors="ignore").copy()
    data = data.drop_duplicates()
    data = data.dropna()
    features = data.drop(columns=["target"])
    target = data["target"].astype(int)
    return features, target


def save_processed_data(output_path: Path) -> pd.DataFrame:
    raw = load_source_dataset()
    features, target = clean_and_split_features(raw)
    processed = features.copy()
    processed["target"] = target
    output_path.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_path, index=False)
    return processed
