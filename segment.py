import sqlite3, pandas as pd, numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

tx = pd.read_csv("data/transactions.csv", parse_dates=["invoice_date"])
con = sqlite3.connect(":memory:"); tx.assign(invoice_date=tx.invoice_date.dt.strftime("%Y-%m-%d")).to_sql("transactions", con, index=False)
rfm = pd.read_sql(open("sql/rfm.sql").read(), con)

# Pandas feature engineering: log-transform skewed features, then scale
X = np.log1p(rfm[["recency", "frequency", "monetary"]])
Xs = StandardScaler().fit_transform(X)

# Choose k with the silhouette score
scores = {k: silhouette_score(Xs, KMeans(k, n_init=10, random_state=42).fit_predict(Xs)) for k in range(3, 7)}
best_k = max(scores, key=scores.get)
print("Silhouette by k:", {k: round(v, 3) for k, v in scores.items()}, "-> k =", best_k)
rfm["cluster"] = KMeans(best_k, n_init=10, random_state=42).fit_predict(Xs)

prof = rfm.groupby("cluster").agg(customers=("customer_id", "count"), avg_recency=("recency", "mean"),
                                   avg_frequency=("frequency", "mean"), avg_monetary=("monetary", "mean"),
                                   total_revenue=("monetary", "sum")).round(1)
prof["revenue_share_pct"] = (100 * prof.total_revenue / prof.total_revenue.sum()).round(1)
# name clusters by value rank for readability
order = prof.sort_values("avg_monetary", ascending=False).index
labels = ["Champions", "Loyal", "Potential", "At Risk", "Hibernating", "Lost", "Other"]
rfm["segment"] = rfm.cluster.map({c: labels[i] for i, c in enumerate(order)})
prof.index = [f"{c} ({labels[list(order).index(c)]})" for c in prof.index]
print(prof.sort_values("total_revenue", ascending=False))
rfm.to_csv("outputs/rfm_segments.csv", index=False); prof.to_csv("outputs/cluster_profile.csv")
