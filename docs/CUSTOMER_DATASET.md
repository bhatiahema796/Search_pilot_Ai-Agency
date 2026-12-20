# Customer dataset usage

## Dataset status

SearchPilot uses the UCI Online News Popularity dataset as a **public real-world
proxy customer content corpus**. It is not presented as records belonging to a
specific SearchPilot client.

## Source

- Name: Online News Popularity
- Source: UCI Machine Learning Repository, dataset 332
- Download URL: https://archive.ics.uci.edu/static/public/332/online+news+popularity.zip
- Local raw file: `data/external/raw/OnlineNewsPopularity.csv`
- Local processed file: `data/external/processed/online_news_popularity_processed.csv`

## Agency operation

The dataset can support:

- Content performance benchmarking.
- Keyword/topic and article-feature analysis.
- Content writer and performance analyst demonstrations.
- Training/evaluation of the public website-popularity model.

It does not by itself prove rankings or SEO outcomes. It contains article
features and social-share popularity.

## Real-client substitution

For an actual customer deployment, replace or append this proxy dataset with
the client's approved, anonymized:

- page/content inventory,
- search/traffic metrics,
- keyword groups,
- published-date and content metadata,
- consented analytics exports.
