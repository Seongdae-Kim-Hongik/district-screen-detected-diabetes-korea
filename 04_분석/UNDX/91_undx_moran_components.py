#!/usr/bin/env python3
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
import os, unicodedata
import numpy as np, pandas as pd
NFC = lambda s: unicodedata.normalize("NFC", str(s))
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(os.path.dirname(HERE)); PAN = os.path.join(SK, "02_패널")
S6 = pd.read_csv(os.path.join(HERE, "results_std3", "S6_spatial_RR.csv")); S6["fbd_region"] = S6.fbd_region.map(NFC)
idx = dict(zip(S6.area, S6.fbd_region)); L = open(os.path.join(HERE, "graph_593.graph")).read().split("\n"); n = int(L[0]); assert n == 229
W = np.zeros((n, n)); order = [idx[i + 1] for i in range(n)]
for line in L[1:]:
    p = line.split()
    if not p: continue
    i = int(p[0]) - 1
    for j in p[2:]: W[i, int(j) - 1] = 1
assert (W == W.T).all() and int(W.sum() / 2) == 593
W = W / W.sum(1, keepdims=True)
def moran(x, rng):
    z = x - x.mean(); I = (z @ W @ z) / (z @ z)
    perm = np.array([(lambda zz: (zz @ W @ zz) / (zz @ zz))(rng.permutation(z)) for _ in range(999)])
    return I, (1 + (perm >= I).sum()) / 1000, float(np.quantile(perm, 0.025)), float(np.quantile(perm, 0.975))
rows = []
for T in ["UNDX", "UNDXH", "UNDXD"]:
  for EC in ["E_std", "E_sex", "E_crude_exam"]:
    E = pd.read_csv(os.path.join(PAN, f"{T}_Estd3.csv"), encoding="utf-8-sig"); E["fbd_region"] = E.fbd_region.map(NFC)
    for y, d in E.groupby("year"):
        d = d.set_index("fbd_region").reindex(order); assert d.cases.notna().all() and (d.cases > 0).all()
        rng = np.random.default_rng(2026); I, p, q1, q2 = moran(np.log(d.cases / d[EC]).values, rng)
        rows.append(dict(outcome=T, expected=EC, year=int(y), moran_I=I, p_perm=p, null_lo=q1, null_hi=q2))
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "results_std3", "S91_moran_year_components.csv"), index=False)
T2 = []
for (o, ec), d in R.groupby(["outcome", "expected"]):
    x = d.year.values.astype(float); y = d.moran_I.values; n = len(x); X = np.c_[np.ones(n), x - x.mean()]
    beta, res, *_ = np.linalg.lstsq(X, y, rcond=None); sig2 = ((y - X @ beta) ** 2).sum() / (n - 2); se = np.sqrt(sig2 / ((x - x.mean()) ** 2).sum())
    from scipy import stats; tq = stats.t.ppf(0.975, n - 2)
    rr = np.random.default_rng(42); pn = np.array([np.polyfit(x, rr.permutation(y), 1)[0] for _ in range(9999)]); ptr = (1 + (np.abs(pn) >= abs(beta[1])).sum()) / 10000
    m1 = d[d.year <= 2015].moran_I.mean(); m3 = d[d.year >= 2020].moran_I.mean()
    T2.append(dict(outcome=o, expected=ec, slope_per_decade=beta[1] * 10, slope_lo=(beta[1] - tq * se) * 10, slope_hi=(beta[1] + tq * se) * 10, p_trend_perm=ptr,
                   mean_2011_2015=m1, mean_2020_2024=m3, min_I=d.moran_I.min(), max_I=d.moran_I.max(), max_p=d.p_perm.max()))
T2 = pd.DataFrame(T2); T2.to_csv(os.path.join(HERE, "results_std3", "S91_moran_trend.csv"), index=False)
print(R[R.expected == "E_std"].pivot(index="year", columns="outcome", values="moran_I").round(3).to_string()); print(T2.round(3).to_string())
