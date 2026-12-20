from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression


RANDOM_SEED = 42


def build_model(feature_names: list[str]) -> Pipeline:
    preprocessor = ColumnTransformer(
        [("numeric", StandardScaler(), feature_names)],
        remainder="drop",
    )
    classifier = LogisticRegression(
        max_iter=2000,
        random_state=RANDOM_SEED,
    )
    return Pipeline(
        [("preprocessor", preprocessor), ("classifier", classifier)]
    )


def train_and_save(processed_path: Path, model_path: Path) -> tuple[Pipeline, pd.DataFrame]:
    data = pd.read_csv(processed_path)
    features = data.drop(columns=["target"])
    target = data["target"]
    model = build_model(features.columns.tolist())
    model.fit(features, target)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return model, data


def load_model(model_path: Path) -> Pipeline:
    return joblib.load(model_path)
