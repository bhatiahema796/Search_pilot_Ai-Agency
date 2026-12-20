from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.data_pipeline import save_raw_data, save_processed_data
from src.model_pipeline import train_and_save


def main():
    raw = save_raw_data(ROOT / "data" / "raw" / "breast_cancer_raw.csv")
    processed = save_processed_data(ROOT / "data" / "processed" / "breast_cancer_processed.csv")
    model, _ = train_and_save(
        ROOT / "data" / "processed" / "breast_cancer_processed.csv",
        ROOT / "models" / "breast_cancer_model.joblib",
    )
    print(f"Raw rows: {len(raw)}")
    print(f"Processed rows: {len(processed)}")
    print(f"Model: {ROOT / 'models' / 'breast_cancer_model.joblib'}")


if __name__ == "__main__":
    main()
