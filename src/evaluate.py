from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_model(model, features, target) -> dict:
    predictions = model.predict(features)
    probabilities = model.predict_proba(features)[:, 1]
    return {
        "accuracy": accuracy_score(target, predictions),
        "precision": precision_score(target, predictions),
        "recall": recall_score(target, predictions),
        "f1": f1_score(target, predictions),
        "roc_auc": roc_auc_score(target, probabilities),
        "confusion_matrix": confusion_matrix(target, predictions).tolist(),
        "classification_report": classification_report(target, predictions),
    }
