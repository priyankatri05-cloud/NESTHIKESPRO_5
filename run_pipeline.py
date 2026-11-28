"""Run all four tasks end to end and write tables + figures to outputs/."""
import json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.preprocessing import MinMaxScaler

from telco_analytics import cleaning as C, overview as O, engagement as E
from telco_analytics import experience as X, satisfaction as S
from telco_analytics.tracking import RunTracker

DATA = sys.argv[1] if len(sys.argv) > 1 else "data/telcom_data__2_.xlsx"
OUT, FIG = "outputs", "outputs/figures"
os.makedirs(FIG, exist_ok=True)
R = {}  # key numbers for the report


def save(name):
    plt.tight_layout(); plt.savefig(f"{FIG}/{name}.png", dpi=130); plt.close()


raw = C.load_data(DATA)
R["raw_rows"], R["raw_cols"] = raw.shape
R["missing_top"] = raw.isna().sum().sort_values(ascending=False).head(8).to_dict()
pd.DataFrame({"dtype": raw.dtypes.astype(str), "missing": raw.isna().sum()}).to_csv(f"{OUT}/variables.csv")

# ---------------- Task 1 ----------------
top_hs, top_m, per_m = O.top_handsets(raw)
top_hs.to_csv(f"{OUT}/top10_handsets.csv"); top_m.to_csv(f"{OUT}/top3_manufacturers.csv")
pd.concat(per_m, names=["manufacturer", "handset"]).to_csv(f"{OUT}/top5_handsets_per_manufacturer.csv")
R["top_handsets"] = top_hs.to_dict(); R["top_manufacturers"] = top_m.to_dict()
R["per_manufacturer"] = {m: s.to_dict() for m, s in per_m.items()}
R["undefined_handsets"] = int((raw["Handset Type"] == "undefined").sum())

df = C.add_app_totals(C.clean_dataframe(raw))
users = O.user_aggregate(df)
users.to_csv(f"{OUT}/user_aggregate.csv")
R["users"] = len(users)
disp = O.dispersion(users); disp.to_csv(f"{OUT}/dispersion.csv")
R["basic_stats"] = users.describe().T[["mean", "50%", "std"]].round(1).to_dict("index")

plt.figure(figsize=(8, 4)); top_hs.sort_values().plot.barh(color="#2a6fdb")
plt.title("Top 10 handsets"); save("top10_handsets")
plt.figure(figsize=(5, 4)); top_m.plot.bar(color="#2a6fdb"); plt.title("Top 3 manufacturers"); save("top3_manufacturers")

app_cols = [f"{a} Total" for a in C.APPS]
fig, ax = plt.subplots(2, 4, figsize=(16, 7))
for a, c in zip(ax.ravel(), app_cols + ["total_data"]):
    sns.histplot(users[c], bins=40, ax=a, color="#2a6fdb"); a.set_title(c)
ax.ravel()[-1].axis("off") if len(ax.ravel()) > 8 else None
save("univariate_hist")

fig, ax = plt.subplots(2, 4, figsize=(16, 7))
for a, c in zip(ax.ravel(), app_cols):
    a.scatter(users[c], users["total_data"], s=2, alpha=.3); a.set_title(f"{c} vs total data")
ax.ravel()[-1].axis("off")
save("bivariate_scatter")
R["bivariate_corr_with_total"] = {c: round(users[c].corr(users["total_data"]), 3) for c in app_cols}

dec = O.decile_table(users); dec.to_csv(f"{OUT}/decile_total_data.csv")
R["deciles"] = dec["total_data"].round(0).to_dict()
plt.figure(figsize=(6, 4)); (dec["total_data"] / 1e9).plot.bar(color="#2a6fdb")
plt.ylabel("Total data (GB)"); plt.title("Total data per duration decile (top 5)"); save("deciles")

corr = users[app_cols].corr(); corr.to_csv(f"{OUT}/app_correlation.csv")
plt.figure(figsize=(7, 6)); sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues"); save("correlation")
ev, comp = O.pca_summary(users)
R["pca_explained"] = ev.round(3).tolist(); comp.round(3).to_csv(f"{OUT}/pca_components.csv")
R["pca_pc1_loadings"] = comp.loc["PC1"].round(2).to_dict()
R["pca_pc2_loadings"] = comp.loc["PC2"].round(2).to_dict()

# ---------------- Task 2 ----------------
eng = E.engagement_table(users)
tops = E.top_n_per_metric(eng)
pd.concat(tops, axis=1).to_csv(f"{OUT}/top10_per_engagement_metric.csv")
R["top10_sessions"] = tops["sessions"].head(3).to_dict()
km_e, Xe = E.kmeans_normalized(eng, k=3)
eng["cluster"] = km_e.labels_
cs = E.cluster_summary(eng.drop(columns="cluster"), km_e.labels_); cs.to_csv(f"{OUT}/engagement_cluster_summary.csv")
least = E.least_engaged_cluster(km_e)
R["engagement_clusters"] = {int(k): {"users": int(v), "avg_sessions": round(eng[eng.cluster == k].sessions.mean(), 2),
    "avg_duration_h": round(eng[eng.cluster == k].duration_ms.mean() / 3.6e6, 2),
    "avg_data_MB": round(eng[eng.cluster == k].total_data.mean() / 1e6, 1)}
    for k, v in eng.cluster.value_counts().items()}
R["least_engaged_cluster"] = least
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
for a, c in zip(ax, E.ENG_COLS):
    eng.groupby("cluster")[c].mean().plot.bar(ax=a, color="#2a6fdb"); a.set_title(f"Mean {c} per cluster")
save("engagement_clusters")

app_tot = users[app_cols].sum().sort_values(ascending=False)
R["app_total_GB"] = (app_tot / 1e9).round(1).to_dict()
pd.concat(E.top_users_per_app(users), axis=1).to_csv(f"{OUT}/top10_users_per_app.csv")
plt.figure(figsize=(6, 4)); (app_tot.head(3) / 1e9).plot.bar(color="#2a6fdb")
plt.ylabel("Total traffic (GB)"); plt.title("Top 3 applications"); save("top3_apps")

inert = E.elbow_inertias(Xe); k_opt = E.optimal_k(inert); R["optimal_k"] = k_opt; R["inertias"] = [round(i, 1) for i in inert]
plt.figure(figsize=(6, 4)); plt.plot(range(1, 11), inert, "o-"); plt.axvline(k_opt, ls="--", c="r")
plt.xlabel("k"); plt.ylabel("Inertia"); plt.title(f"Elbow (k={k_opt})"); save("elbow")

# ---------------- Task 3 ----------------
exp = X.experience_per_user(df)
exp.to_csv(f"{OUT}/experience_per_user.csv")
for name, col in [("tcp", "tcp"), ("rtt", "rtt"), ("tp", "tp")]:
    t, b, f = X.top_bottom_frequent(exp[col])
    pd.concat({"top": t.reset_index(drop=True), "bottom": b.reset_index(drop=True),
               "most_frequent_value": pd.Series(f.index), "frequency": pd.Series(f.values)}, axis=1).to_csv(f"{OUT}/top_bottom_{name}.csv")
    R[f"{name}_top3"] = t.head(3).round(0).tolist(); R[f"{name}_bottom3"] = b.head(3).round(1).tolist()
    R[f"{name}_most_frequent"] = f.head(3).round(1).to_dict()
tp_h = X.per_handset(exp, "tp"); tcp_h = X.per_handset(exp, "tcp")
tp_h.to_csv(f"{OUT}/avg_throughput_per_handset.csv"); tcp_h.to_csv(f"{OUT}/avg_tcp_per_handset.csv")
R["tp_per_handset_best"] = tp_h.head(3).round(0).to_dict(); R["tp_per_handset_worst"] = tp_h.tail(3).round(0).to_dict()
R["tcp_per_handset_worst"] = tcp_h.head(3).round(0).to_dict(); R["tcp_per_handset_best"] = tcp_h.tail(3).round(0).to_dict()
fig, ax = plt.subplots(1, 2, figsize=(15, 5))
tp_h.sort_values().plot.barh(ax=ax[0], color="#2a6fdb"); ax[0].set_title("Avg throughput (kbps) per handset (top 10 by users)")
tcp_h.sort_values().plot.barh(ax=ax[1], color="#d9534f"); ax[1].set_title("Avg TCP retransmission (bytes) per handset")
save("handset_experience")

km_x, Xx = X.kmeans_experience(exp, k=3)
exp["cluster"] = km_x.labels_
worst = X.worst_experience_cluster(km_x); R["worst_experience_cluster"] = worst
g = exp.groupby("cluster").agg(users=("tp", "size"), avg_tcp=("tcp", "mean"), avg_rtt=("rtt", "mean"), avg_tp=("tp", "mean"))
g.round(1).to_csv(f"{OUT}/experience_cluster_summary.csv"); R["experience_clusters"] = g.round(1).to_dict("index")
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
for a, c in zip(ax, ["avg_tcp", "avg_rtt", "avg_tp"]):
    g[c].plot.bar(ax=a, color="#2a6fdb"); a.set_title(c)
save("experience_clusters")

# ---------------- Task 4 ----------------
common = eng.index.intersection(exp.index)
eng_c, exp_c = eng.loc[common], exp.loc[common]
Xe_c = MinMaxScaler().fit_transform(eng_c[E.ENG_COLS])
km_e2 = E.KMeans(n_clusters=3, n_init=10, random_state=42).fit(Xe_c)
least2 = E.least_engaged_cluster(km_e2)
Xx_c = X.MinMaxScaler().fit_transform(exp_c[X.EXP_COLS])
km_x2 = X.KMeans(n_clusters=3, n_init=10, random_state=42).fit(Xx_c)
worst2 = X.worst_experience_cluster(km_x2)

scores = pd.DataFrame(index=common)
scores["engagement_score"] = S.distance_score(Xe_c, km_e2.cluster_centers_[least2])
scores["experience_score"] = S.distance_score(Xx_c, km_x2.cluster_centers_[worst2])
scores["satisfaction_score"] = S.satisfaction(scores.engagement_score, scores.experience_score)
scores.nlargest(10, "satisfaction_score").to_csv(f"{OUT}/top10_satisfied.csv")
R["top10_satisfied_scores"] = scores.satisfaction_score.nlargest(10).round(3).tolist()

feat = pd.concat([eng_c[E.ENG_COLS], exp_c[X.EXP_COLS]], axis=1)
with RunTracker("satisfaction_regression", {"models": "linear_regression,random_forest", "test_size": 0.2,
                                            "rf_trees": 100, "rf_max_depth": 12, "seed": 42}) as run:
    res = S.fit_regressors(feat, scores.satisfaction_score)
    for n, r in res.items():
        run.log_metric(f"{n}_rmse", r["rmse"]); run.log_metric(f"{n}_r2", r["r2"])
R["regression"] = {n: {"rmse": round(r["rmse"], 4), "r2": round(r["r2"], 4)} for n, r in res.items()}

km_s = S.kmeans_scores(scores[["engagement_score", "experience_score"]], k=2)
scores["cluster"] = km_s.labels_
cl = scores.groupby("cluster").agg(users=("satisfaction_score", "size"), avg_satisfaction=("satisfaction_score", "mean"),
                                    avg_experience=("experience_score", "mean"), avg_engagement=("engagement_score", "mean"))
cl.round(4).to_csv(f"{OUT}/satisfaction_cluster_summary.csv"); R["satisfaction_clusters"] = cl.round(4).to_dict("index")
scores.rename_axis("MSISDN/Number").to_csv(f"{OUT}/final_scores.csv")
plt.figure(figsize=(6, 5))
plt.scatter(scores.engagement_score, scores.experience_score, c=scores.cluster, s=2, alpha=.4, cmap="coolwarm")
plt.xlabel("Engagement score"); plt.ylabel("Experience score"); plt.title("k=2 clusters"); save("satisfaction_clusters")

json.dump(R, open(f"{OUT}/results.json", "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
