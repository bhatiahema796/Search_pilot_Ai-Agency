import sys
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, balanced_accuracy_score, classification_report, roc_auc_score


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.public_website_data_pipeline import export_datasets
from src.public_website_model import build_model


def main():
    raw_path = ROOT / "data" / "external" / "raw" / "OnlineNewsPopularity.csv"
    processed_path = ROOT / "data" / "external" / "processed" / "online_news_popularity_processed.csv"
    model_path = ROOT / "models" / "public_website_popularity.joblib"
    raw, processed, median_shares = export_datasets(raw_path, processed_path)
    features = processed.drop(columns=["high_popularity"])
    target = processed["high_popularity"]
    X_train, X_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=42,
        stratify=target,
    )
    model = build_model(features.columns.tolist())
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    import joblib
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)

    print(f"Raw rows: {len(raw)}")
    print(f"Processed rows: {len(processed)}")
    print(f"Median shares threshold: {median_shares:.0f}")
    print(f"Accuracy: {accuracy_score(y_test, predictions):.3f}")
    print(f"Balanced accuracy: {balanced_accuracy_score(y_test, predictions):.3f}")
    print(f"ROC AUC: {roc_auc_score(y_test, probabilities):.3f}")
    print(classification_report(y_test, predictions, digits=3))
    print(f"Model: {model_path}")


if __name__ == "__main__":
    main()
