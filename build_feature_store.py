"""Fill the feature store from the pipeline outputs (run run_pipeline.py first).

    python build_feature_store.py
"""
import sys
sys.path.insert(0, "src")
import pandas as pd
from telco_analytics.feature_store import FeatureStore

OUT = "outputs"
users = pd.read_csv(f"{OUT}/user_aggregate.csv", index_col=0)
exp = pd.read_csv(f"{OUT}/experience_per_user.csv", index_col=0)
scores = pd.read_csv(f"{OUT}/final_scores.csv", index_col=0)

fs = FeatureStore(f"{OUT}/feature_store")
fs.save("engagement_features", users[["sessions", "duration_ms", "total_data"]],
        "Per-user engagement metrics: session count, total duration (ms), total traffic (bytes)")
fs.save("experience_features", exp[["tcp", "rtt", "tp", "handset"]],
        "Per-user experience metrics: avg TCP retransmission, RTT, throughput, handset type")
fs.save("satisfaction_features", scores[["engagement_score", "experience_score", "satisfaction_score"]],
        "Per-user engagement, experience and satisfaction scores")
print(fs.list().to_string(index=False))
