#!/usr/bin/env python3
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
import os, json, math, glob, unicodedata
import numpy as np, pandas as pd
NFC = lambda s: unicodedata.normalize("NFC", str(s))
HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.dirname(HERE); SK = os.path.dirname(os.path.dirname(HERE)); PAN = os.path.join(SK, "02_패널")
CAP = ("서울시", "인천시", "경기도"); SOUTH = ("부산시", "대구시", "울산시", "광주시", "경상북도", "경상남도", "전라북도", "전라남도"); SW = ("광주시", "전라북도", "전라남도")
def recs(f): return pd.read_csv(f).to_dict("records") if os.path.exists(f) else None
OUT = {}
for T in ["UNDX", "UNDXH", "UNDXD"]:
    R = os.path.join(AN, T, "results_std3"); o = {}
    o["main"] = recs(os.path.join(R, "S3_main_IRR.csv")); o["fit"] = recs(os.path.join(R, "S3_main_fit.csv"))[0]
    o["sens"] = {v: recs(os.path.join(AN, T, f"results_{v}", "S3_main_IRR.csv")) for v in ["sexE", "sc", "smaid", "s577", "s2", "x2021", "y1824", "sedu"] if os.path.exists(os.path.join(AN, T, f"results_{v}", "S3_main_IRR.csv"))}
    kh = sorted(glob.glob(os.path.join(R, "S43_part_KH_type*.csv")))
    o["kh"] = pd.concat([pd.read_csv(f) for f in kh]).to_dict("records") if kh else None
    S6 = pd.read_csv(os.path.join(R, "S6_spatial_RR.csv")); S6["fbd_region"] = S6.fbd_region.map(NFC)
    sido = S6.fbd_region.str.extract(r"^(서울시|부산시|대구시|인천시|광주시|대전시|울산시|세종시|경기도|강원도|충청북도|충청남도|전라북도|전라남도|경상북도|경상남도|제주도)")[0]
    g = lambda keys, cls: int(((sido.isin(keys)) & (S6["class"] == cls)).sum())
    o["groups"] = dict(capital_n=int(sido.isin(CAP).sum()), capital_hot=g(CAP, "hotspot"), capital_cold=g(CAP, "coldspot"), south_n=int(sido.isin(SOUTH).sum()), south_hot=g(SOUTH, "hotspot"), south_cold=g(SOUTH, "coldspot"),
                       sw_n=int(sido.isin(SW).sum()), sw_hot=g(SW, "hotspot"), sw_cold=g(SW, "coldspot"), gangwon_n=int((sido == "강원도").sum()), gangwon_hot=g(("강원도",), "hotspot"))
    o["S6"] = S6[["fbd_region", "RR", "class"]].to_dict("records")
    OUT[T] = o
a = pd.DataFrame(OUT["UNDXH"]["S6"]).set_index("fbd_region").RR; b = pd.DataFrame(OUT["UNDXD"]["S6"]).set_index("fbd_region").RR.reindex(a.index)
OUT["rho_htn_dm_RR"] = float(a.corr(b, method="spearman"))
hh = pd.DataFrame(OUT["UNDXH"]["S6"]).set_index("fbd_region")["class"]; dd = pd.DataFrame(OUT["UNDXD"]["S6"]).set_index("fbd_region")["class"].reindex(hh.index)
OUT["hot_both"] = int(((hh == "hotspot") & (dd == "hotspot")).sum()); OUT["hot_htn_cold_dm"] = int(((hh == "hotspot") & (dd == "coldspot")).sum()); OUT["cold_htn_hot_dm"] = int(((hh == "coldspot") & (dd == "hotspot")).sum())
R91 = os.path.join(AN, "UNDX", "results_std3")
OUT["moran_year"] = recs(os.path.join(R91, "S91_moran_year_components.csv")); OUT["moran_trend"] = recs(os.path.join(R91, "S91_moran_trend.csv"))
raw = pd.read_csv(os.path.join(PAN, "undx_raw_region_sex.csv")); t = raw[raw.sex == "합계"].groupby("year")[["cases", "cases_htn", "cases_dm", "examinees"]].sum()
OUT["national"] = {int(y): dict(cases=int(r.cases), htn=int(r.cases_htn), dm=int(r.cases_dm), examinees=int(r.examinees), pct=100 * r.cases / r.examinees, pct_htn=100 * r.cases_htn / r.examinees, pct_dm=100 * r.cases_dm / r.examinees) for y, r in t.iterrows()}
OUT["totals"] = dict(cases=int(t.cases.sum()), htn=int(t.cases_htn.sum()), dm=int(t.cases_dm.sum()), examinees=int(t.examinees.sum()), both=int((t.cases_htn + t.cases_dm - t.cases).sum()))
W = {"2011-2015": (2011, 2015), "2016-2019": (2016, 2019), "2020-2024": (2020, 2024), "2011-2024": (2011, 2024)}
OUT["windows"] = {}
for k, (a0, a1) in W.items():
    w = {}
    tt = t.loc[a0:a1]; w.update(examinees=int(tt.examinees.sum()), district_years=int(229 * (a1 - a0 + 1)))
    for T, c in [("UNDX", "cases"), ("UNDXH", "htn"), ("UNDXD", "dm")]:
        E = pd.read_csv(os.path.join(PAN, f"{T}_Estd3.csv"), encoding="utf-8-sig"); E = E[(E.year >= a0) & (E.year <= a1)]
        sir = E.groupby("fbd_region").apply(lambda d: d.cases.sum() / d.E_std.sum(), include_groups=False)
        n = int(tt[{"cases": "cases", "htn": "cases_htn", "dm": "cases_dm"}[c]].sum())
        w[T] = dict(n=n, pct=100 * n / tt.examinees.sum(), sir_p10=float(sir.quantile(.1)), sir_p90=float(sir.quantile(.9)), sir_min=float(sir.min()), sir_max=float(sir.max()))
    OUT["windows"][k] = w
G9 = pd.read_csv(os.path.join(HERE, "gate", "tables", "G09_judgement_composition.csv")).set_index("year")
OUT["gate"] = dict(step_year=2018, step_ratio=float(G9.at[2018, "pct_htn_yoy"]), rho_2018=float(G9.at[2018, "rank_rho_prev"]), rho_min_other=float(G9.rank_rho_prev.drop([2011, 2018]).min()))
for T in ["UNDX", "UNDXH", "UNDXD"]:
    R = os.path.join(AN, T, "results_std3"); OUT[T]["negcontrol"] = recs(os.path.join(R, "S3_negcontrol.csv"))
    f = OUT[T]["fit"]; OUT[T]["resid"] = dict(I=f["resid_moran_I"], p=f["resid_moran_p"])
rows = [(T, r["cov"], max(2 * min(r["P_gt1"], 1 - r["P_gt1"]), 1e-4)) for T in ("UNDXH", "UNDXD") for r in OUT[T]["main"] if r["role"] == "hypothesis"]
m = len(rows); order = sorted(range(m), key=lambda i: rows[i][2]); q = [0.0] * m; prev = 1.0
for k in range(m - 1, -1, -1):
    i = order[k]; prev = min(prev, rows[i][2] * m / (k + 1)); q[i] = prev
OUT["bh_components"] = [dict(outcome=T, cov=c, p_approx=pv, q_BH=q[i]) for i, (T, c, pv) in enumerate(rows)]
for c, k in (("cases_htn", "rank_rho_htn"), ("cases_dm", "rank_rho_dm")):
    Wd = raw[raw.sex == "합계"].assign(p=lambda d: d[c] / d.examinees).pivot(index="key", columns="year", values="p")
    OUT[k] = {int(y): float(Wd[y].rank().corr(Wd[y - 1].rank())) for y in Wd.columns[1:]}
PO = pd.read_csv(os.path.join(PAN, "EXT_canonical_pool_UNDX.csv"), encoding="utf-8-sig"); PO["fbd_region"] = PO.fbd_region.map(NFC)
dm = PO.groupby("fbd_region").basic_livelihood_rate.mean(); swm = dm.index.str.match(r"^(광주시|전라북도|전라남도)")
OUT["welfare_district_mean_median"] = dict(southwest=float(dm[swm].median()), other=float(dm[~swm].median()), southwest_pct_rank_median=float(dm.rank(pct=True)[swm].median()))
OUT["gate"]["n_selfmedian_flag"] = int(len(pd.read_csv(os.path.join(HERE, "gate", "tables", "G03_ratio_self_median_flags.csv"))))
def clean(x):
    if isinstance(x, dict): return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if isinstance(x, (np.floating,)): return float(x)
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, float) and math.isnan(x): return None
    return x
json.dump(clean(OUT), open(os.path.join(HERE, "numbers_undx_components.json"), "w"), ensure_ascii=False, indent=1)
print({T: OUT[T]["groups"] for T in ["UNDX", "UNDXH", "UNDXD"]}); print("rho", round(OUT["rho_htn_dm_RR"], 3), "hot_both", OUT["hot_both"], OUT["hot_htn_cold_dm"], OUT["cold_htn_hot_dm"]); print(OUT["totals"], OUT["gate"])
