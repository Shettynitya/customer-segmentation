"""Generates SYNTHETIC transaction logs with distinct customer behaviour groups."""
import numpy as np, pandas as pd
rng = np.random.default_rng(1)
rows = []
groups = [("champion", 250, (20, 40), (60, 200), 0.5), ("regular", 600, (6, 15), (30, 120), 0.3),
          ("at_risk", 400, (3, 8), (30, 100), 0.1), ("lost", 350, (1, 3), (20, 80), 0.05)]
cid = 1
for name, n, (lo, hi), (plo, phi), recency_w in groups:
    for _ in range(n):
        k = rng.integers(lo, hi + 1)
        span = 330 if name in ("champion", "regular") else (200 if name == "at_risk" else 120)
        start = 0 if name in ("champion", "regular") else 0
        days = rng.integers(start, span if name != "lost" else 120, k) if name != "lost" else rng.integers(0, 120, k)
        if name == "champion": days = rng.integers(200, 365, k)
        if name == "regular": days = rng.integers(100, 365, k)
        if name == "at_risk": days = rng.integers(0, 200, k)
        for d in days:
            rows.append((f"C{cid:05d}", pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(d)), round(float(rng.uniform(plo, phi)), 2)))
        cid += 1
df = pd.DataFrame(rows, columns=["customer_id", "invoice_date", "amount"])
df.insert(0, "invoice_id", [f"INV{i:06d}" for i in range(1, len(df) + 1)])
df.to_csv("data/transactions.csv", index=False); print(len(df), "transactions,", df.customer_id.nunique(), "customers")
