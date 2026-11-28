# TellCo – findings and recommendation

**Data:** 150,001 xDR sessions, 106,856 users (rows without MSISDN dropped for user-level work), one month.

## 1. Overview
- Top handset: Huawei B528S-23A (19,752 sessions) – a home router, not a phone. Top manufacturers: Apple (59,565), Samsung (40,839), Huawei (34,423). 8,987 sessions have an undefined handset (excluded from rankings).
- Gaming + Other = ~94% of all bytes; YouTube + Netflix ≈ 5%; Google, Email, Social Media < 1.5% together.
- Gaming total correlates 0.997 with total data; all apps are strongly inter-correlated. PCA: PC1 = 70.7% of variance (all apps load ~equally = overall usage volume); PC2 = 5.9% (Gaming vs Other contrast).
- Top duration decile carries ~36% of the volume in the top five deciles (16.2 TB vs 6.4 TB for decile 6).
- Marketing: Apple is the largest segment – target iPhone owners with premium data/streaming bundles; Samsung mid-range (J/A series) for budget plans; Huawei router users for fixed-wireless offers.

## 2. Engagement (k=3 chosen by elbow)
| Cluster | Users | Avg sessions | Avg data |
|---|---|---|---|
| Light | 80,757 (75.6%) | 1.04 | 499 MB |
| Medium | 21,756 | 2.15 | 1.1 GB |
| Heavy | 4,343 | 4.19 | 2.2 GB |
Network resources should be prioritised for heavy/medium users and for Gaming/Other, YouTube and Netflix traffic.

## 3. Experience (k=3)
- 74,552 users (70%): lowest throughput (~1.1 Mbps avg), low RTT – the "poor throughput" group (treated as worst experience).
- 21,361 users: mid throughput (~13 Mbps). 10,943 users: highest throughput (~34 Mbps) but highest RTT/TCP retransmission.
- Huawei B528S-23A has best throughput (14.7 Mbps) but highest TCP retransmission; iPhone 6S / Galaxy J5 have the lowest throughput (3.4 / 2.3 Mbps).

## 4. Satisfaction
- Scores = Euclidean distance (min-max scaled space) to the least-engaged / worst-experience centroid; satisfaction = average. Top-10 table in `outputs/top10_satisfied.csv`; all users in `outputs/final_scores.csv`.
- Regression (80/20 split): Linear R²=0.90 (RMSE 0.037); Random Forest R²=0.994 (RMSE 0.009). The target is computed from the same features, so these scores are optimistic and say little about real-world satisfaction.
- k=2: 86,897 users avg satisfaction 0.09; 19,959 users avg 0.34 (much better experience score).

## Recommendation (conditional BUY)
Positive growth potential: a ~107k-user base with heavy video/gaming consumption, and a clear upside because ~70% of users sit in a low-throughput experience cluster – network investment and device-targeted offers could lift engagement. Buy only if financial data (ARPU, churn, margins, capex needs, competition) confirms the picture; this dataset cannot.

## Limitations
- One month only, no revenue, churn, pricing or competitor data.
- 59–64% of TCP/RTT-related fields were missing; mean imputation (required by the brief) creates artificial spikes (e.g. ~58k users share the imputed TCP value, so "most frequent value" is mostly an imputation artifact) and IQR outlier replacement shrinks real extremes.
- Gaming ≈ Other volume and near-perfect correlation look unusual – verify the data source.
- Satisfaction is a model-defined proxy, not survey/churn-based; regression R² is inflated by construction.
- "Worst experience" cluster definition (low throughput + high RTT/TCP) is a judgement call.
