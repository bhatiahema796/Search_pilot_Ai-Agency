from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier


RANDOM_SEED = 42


def build_searchpilot_model(categorical_columns: list[str], numeric_columns: list[str]) -> Pipeline:
    preprocessor = ColumnTransformer(
        [
            ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical_columns),
            ("numeric", "passthrough", numeric_columns),
        ]
    )
    classifier = RandomForestClassifier(
        n_estimators=200,
        random_state=RANDOM_SEED,
        class_weight="balanced",
        min_samples_leaf=2,
    )
    return Pipeline([("preprocessor", preprocessor), ("classifier", classifier)])


def train_and_save(processed_path: Path, model_path: Path) -> tuple[Pipeline, pd.DataFrame]:
    data = pd.read_csv(processed_path)
    features = data.drop(columns=["target_completed"])
    target = data["target_completed"]
    categorical = [
        "employee", "priority", "assigned_by", "project_status", "category", "country"
    ]
    numeric = [column for column in features.columns if column not in categorical]
    model = build_searchpilot_model(categorical, numeric)
    model.fit(features, target)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    return model, data
