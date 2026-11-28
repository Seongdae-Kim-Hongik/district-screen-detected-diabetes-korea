#!/usr/bin/env python3
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
import os, pandas as pd, numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PAN = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(H))), "02_패널")
R = pd.read_csv(os.path.join(PAN, "undx_raw_region_sex.csv"))
T = R[R.sex == "합계"]
nat = T.groupby("year")[["cases", "cases_htn", "cases_dm", "examinees"]].sum()
for c, n in [("cases", "pct"), ("cases_htn", "pct_htn"), ("cases_dm", "pct_dm")]:
    nat[n] = nat[c] / nat.examinees * 100; nat[n + "_yoy"] = nat[n] / nat[n].shift()
sx = R[R.sex != "합계"].pivot_table(index="year", columns="sex", values="cases", aggfunc="sum"); nat["men_share_pct"] = sx["남자"] / (sx["남자"] + sx["여자"]) * 100
W = T.assign(p=lambda d: d.cases / d.examinees).pivot(index="key", columns="year", values="p")
nat["rank_rho_prev"] = [np.nan] + [W[y].rank().corr(W[y - 1].rank()) for y in W.columns[1:]]
nat.round(4).to_csv(os.path.join(H, "tables", "G09_judgement_composition.csv"))
oth = nat.pct_htn_yoy.drop([2011, 2018]); br = nat.at[2018, "pct_htn_yoy"]; nat_step = bool(br > oth.max() * 1.02)
rho = nat.rank_rho_prev.drop(2011); r18 = rho[2018]; rank_flag = bool(r18 < rho.drop(2018).min() - 0.02)
E = pd.read_csv(os.path.join(PAN, "UNDX_Estd.csv")); E["sir"] = E.cases / E.E_std
E["self_med"] = E.groupby("key").sir.transform("median"); E["r"] = E.sir / E.self_med
sm = E[(E.r > 1.5) | (E.r < 1 / 1.5)][["year", "key", "cases", "examinees", "sir", "self_med", "r"]]
sm.to_csv(os.path.join(H, "tables", "G03_ratio_self_median_flags.csv"), index=False, encoding="utf-8-sig")
txt = (f"# G09 판정 구성 대조(UNDX)\n"
       f"- 전국 질환의심(고혈압·당뇨) 비율 {nat.pct.iloc[0]:.2f}% → {nat.pct.iloc[-1]:.2f}%; 고혈압 성분 {nat.pct_htn.iloc[0]:.2f}% → {nat.pct_htn.iloc[-1]:.2f}%, 당뇨 성분 {nat.pct_dm.iloc[0]:.2f}% → {nat.pct_dm.iloc[-1]:.2f}%\n"
       f"- 고혈압 성분 전년 대비 비: 2018 = {br:.3f}, 나머지 해 범위 {oth.min():.3f}–{oth.max():.3f} → 전국 계단 플래그 {nat_step}(E 연도별 보정으로 흡수)\n"
       f"- 당뇨 성분 전년 대비 비 범위 {nat.pct_dm_yoy.drop(2011).min():.3f}–{nat.pct_dm_yoy.drop(2011).max():.3f}\n"
       f"- 시군구 순위 전년 대비 Spearman: 2018 = {r18:.3f}, 나머지 해 최소 {rho.drop(2018).min():.3f} → 지역별 계단 플래그 {rank_flag}\n"
       f"- 남자 비중 {nat.men_share_pct.min():.1f}–{nat.men_share_pct.max():.1f}%\n"
       f"- SIR 자기 중앙값 대비 1.5배 밖 칸: {len(sm)} / {len(E)}\n"
       f"- 판정: 전국 계단은 연도별 E 보정이 흡수, 지역별 계단 {'있음 → 2018 전후 분할 민감도 필수' if rank_flag else '없음'}. 사전 등록 민감도: 2011–2017 대 2018–2024 창 분할(x2018), 2020–2021 제외(x2021).\n")
open(os.path.join(H, "tables", "G09_judgement_composition.md"), "w").write(txt); print(txt); print(nat[["pct","pct_htn_yoy","pct_dm_yoy","rank_rho_prev"]].round(3).to_string())
assert not rank_flag
