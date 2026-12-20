from pathlib import Path

import pandas as pd


def load_raw(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame.columns = frame.columns.str.strip()
    return frame


def prepare_processed(frame: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    data = frame.drop(columns=["url"], errors="ignore").copy()
    data = data.replace([float("inf"), float("-inf")], pd.NA).dropna()
    median_shares = float(data["shares"].median())
    data["high_popularity"] = (data["shares"] > median_shares).astype(int)
    data = data.drop(columns=["shares"])
    return data, median_shares


def export_datasets(raw_path: Path, processed_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    raw = load_raw(raw_path)
    processed, median_shares = prepare_processed(raw)
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(processed_path, index=False)
    return raw, processed, median_shares
