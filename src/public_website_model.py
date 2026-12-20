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
        max_iter=300,
        random_state=RANDOM_SEED,
        class_weight="balanced",
    )
    return Pipeline([("preprocessor", preprocessor), ("classifier", classifier)])


def train_and_save(processed_path: Path, model_path: Path) -> tuple[Pipeline, pd.DataFrame]:
    data = pd.read_csv(processed_path)
    features = data.drop(columns=["high_popularity"])
    target = data["high_popularity"]
    model = build_model(features.columns.tolist())
    model.fit(features, target)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return model, data
