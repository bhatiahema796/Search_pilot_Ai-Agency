import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, balanced_accuracy_score, classification_report


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.searchpilot_data_pipeline import export_datasets
from src.searchpilot_model_pipeline import build_searchpilot_model


def main():
    raw_path = ROOT / "data" / "raw" / "searchpilot_tasks_raw.csv"
    processed_path = ROOT / "data" / "processed" / "searchpilot_tasks_processed.csv"
    model_path = ROOT / "models" / "searchpilot_task_completion.joblib"
    raw, processed = export_datasets(raw_path, processed_path)

    features = processed.drop(columns=["target_completed"])
    target = processed["target_completed"]
    categorical = ["employee", "priority", "assigned_by", "project_status", "category", "country"]
    numeric = [column for column in features.columns if column not in categorical]
    model = build_searchpilot_model(categorical, numeric)

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.25,
        random_state=42,
        stratify=target,
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    import joblib
    joblib.dump(model, model_path)

    print(f"Raw task rows: {len(raw)}")
    print(f"Processed task rows: {len(processed)}")
    print(f"Positive (completed) rows: {int(target.sum())}")
    print(f"Test accuracy: {accuracy_score(y_test, predictions):.3f}")
    print(f"Test balanced accuracy: {balanced_accuracy_score(y_test, predictions):.3f}")
    print(classification_report(y_test, predictions, digits=3))
    print(f"Model: {model_path}")


if __name__ == "__main__":
    main()
