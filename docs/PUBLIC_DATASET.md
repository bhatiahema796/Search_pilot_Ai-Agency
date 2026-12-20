# Public website/traffic dataset

## Dataset

- Name: Online News Popularity
- Source: UCI Machine Learning Repository, dataset 332
- Download URL: https://archive.ics.uci.edu/static/public/332/online+news+popularity.zip
- Raw file: `data/external/raw/OnlineNewsPopularity.csv`
- Processed file: `data/external/processed/online_news_popularity_processed.csv`
- Rows: 39,644
- Original columns: 61, including article URL and shares

## Task

Binary classification:

- `high_popularity = 1` when `shares > 1400`
- `high_popularity = 0` otherwise
- 1400 is the median share count in the downloaded dataset.

The `url` and `shares` columns are removed from model features. `shares` is used
only to construct the label.

## Model

- StandardScaler
- LogisticRegression
- Random seed: 42
- Stratified 80/20 test split

## Demonstrated holdout metrics

- Accuracy: 0.655
- Balanced accuracy: 0.655
- ROC AUC: 0.701

These metrics are from one fixed holdout and should not be presented as
production guarantees.

## Download reproducibility

Run:

```text
python scripts/download_online_news_dataset.py
python scripts/train_public_website_model.py
```
