# Code specification

## System objective

The ML application predicts whether a breast tumor observation is malignant or
benign using scikit-learn's real Wisconsin Breast Cancer dataset.

## Source layout

- `src/data_pipeline.py`: dataset loading, cleaning and processed-data export.
- `src/model_pipeline.py`: model construction, training and serialized model.
- `src/evaluate.py`: metrics and evaluation helpers.
- `scripts/train_ml.py`: reproducible raw/processed data and model generation.
- `app/streamlit_app.py`: Admin and User/Analyst dashboards.
- `notebooks/01_` through `06_`: executed analysis and training workflow.
- `data/raw/`: source dataset exported locally.
- `data/processed/`: cleaned, model-ready dataset.
- `models/`: serialized trained model.
- `tests/`: pytest coverage.
- `config/ml_config.yaml`: seed, split and model configuration.

## Data contract

- Raw and processed rows: 569.
- Features: 30 numeric measurements.
- Target: integer 0 or 1.
- Data source: scikit-learn `load_breast_cancer`.
- Random seed: 42.

## Model contract

- StandardScaler for numeric features.
- LogisticRegression classifier.
- Maximum iterations: 2000.
- Joblib artifact: `models/breast_cancer_model.joblib`.

## Prediction contract

- Input: one CSV row or 30 numeric Streamlit fields.
- Output: malignant/benign label and model probability.
- Medical disclaimer: demonstration/research only, not medical advice.

## Nonfunctional requirements

- Relative paths resolved from project files.
- Fixed seed and deterministic model settings.
- No passwords/API keys in source.
- Tests runnable with pytest.
- Docker and native setup/run paths.

## Required Admin and User/Analyst behavior

- Admin: dataset/model metadata, preview and dataset download.
- User/Analyst: manual prediction inputs, CSV upload, dataset overview.
