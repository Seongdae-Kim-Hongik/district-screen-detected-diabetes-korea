#!/usr/bin/env python3
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
import os, json, hashlib
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PAN = os.path.join(ROOT, "02_패널")
POOL = "EXT_canonical_pool_UNDX.csv"
P = pd.read_csv(os.path.join(PAN, POOL), encoding="utf-8-sig"); assert len(P) == 229 * 14 and P.drop(columns=["vil_n_sqlite", "vil_n_v2"], errors="ignore").notna().all().all()
FORCED = ["urban_population_share", "physicians_per_1000", "sex_ratio", "fiscal_independence", "pop80_share"]
NEG = ["hit_and_run_rate", "traffic_culture_index", "fires_per_10000"]
SENS = ["medical_aid1_per100k", "general_hosp_per100k", "walking_rate", "moderate_pa_rate", "public_sport_fac_per100k", "village_sport_fac_per100k"]
HYP = ["screening_uptake", "basic_livelihood_rate", "tertiary_educated_share", "hospitals_per100k", "public_health_use_rate",
       "obesity_rate", "smoking_rate", "high_risk_drinking", "living_alone_elderly"]
X = lambda L: ["ext__" + v for v in L]; XK = lambda v: "ext__" + v
EXPECT = {
 "screening_uptake": "± (검진 수검률: 건강한 수검자 희석(−) 또는 숨은 미진단자 발견(+))",
 "basic_livelihood_rate": "± (수급률: 위험·미진단 증가(+) 또는 의료급여 접촉으로 이미 진단(−))",
 "tertiary_educated_share": "- (고등교육 비율: 건강 문해·의료 이용 → 검진 전 진단 → 미진단 질환의심 감소)",
 "hospitals_per100k": "- (병원 10만 명당: 진단 접근 → 미진단 감소)",
 "public_health_use_rate": "- (보건기관 이용률: 공공 1차 의료 혈압·혈당 측정 → 미진단 감소; 대안 + = 접근 낮은 집단 지표)",
 "obesity_rate": "+ (비만율: 고혈압·당뇨 위험)",
 "smoking_rate": "± (흡연율: 위험(+)·의료 이용 낮은 집단(+)·건강 수검자 효과)",
 "high_risk_drinking": "± (고위험음주율: 혈압 위험(+)·의료 이용 낮은 집단(+))",
 "living_alone_elderly": "+ (독거 노인 가구 비율: 진단 접촉 장벽 → 미진단 증가)",
}
SETS = {"S1_narrative_full": X(HYP),
        "S2_core": X(["screening_uptake", "basic_livelihood_rate", "tertiary_educated_share", "hospitals_per100k", "obesity_rate"]),
        "S3_access": X(["tertiary_educated_share", "hospitals_per100k", "public_health_use_rate", "living_alone_elderly"]),
        "S4_lifestyle_risk": X(["obesity_rate", "smoking_rate", "high_risk_drinking"]),
        "S5_deprivation_care": X(["basic_livelihood_rate", "screening_uptake"]),
        "S6_risk_access": X(["obesity_rate", "smoking_rate", "high_risk_drinking", "tertiary_educated_share", "hospitals_per100k"])}
pov = [{"year": 2023, "fbd_region": "경상남도창원시", "population": 1009038, "source": "KOSIS DT_1YL20651E 2023 통합창원시 계(교정 인구 ~/sk_popfix)"}]
allv = ["undx_cases", "undx_exam"] + FORCED + NEG + SENS + HYP
LAB_M = "indirectly sex-and-age-standardised expected number of attendees newly flagged with suspected hypertension or diabetes: national sex- and age-specific proportions (2 sexes x 16 age bands, KOSIS DT_35007_N104/N099, same year) applied to the estimated sex-age structure of district attendees (district resident population by sex and age x national sex-age attendance rate, rescaled to the observed district attendee count by sex), rescaled so that annual expected equals observed totals, 2011-2024"
WIN = {"W1_2011-15": [2011, 2015], "W2_2016-19": [2016, 2019], "W3_2020-24": [2020, 2024]}
def make():
    return {
     "tag": "UNDX", "outcome_column": "ext__undx_cases",
     "outcome_label_en": "Number of general health screening attendees flagged at the first-stage judgement as suspected hypertension or diabetes (not already diagnosed or treated; NHIS general health screening, KOSIS DT_35007_N103, annual)",
     "disease_en": "Screen-detected suspected hypertension or diabetes among attendees not on treatment",
     "disease_ko": "검진 미진단 고혈압·당뇨 질환의심(1차 판정)",
     "pathway": "체육 경로 std3(비감염 결과): 체육 세트(걷기·중강도·공공/마을체육시설) + 생활습관 위험(비만·흡연·고위험음주) + 박탈·수검 구성(수급률·검진 수검률). 신체활동 4지표 전부 null이면 v2(진단 도달 역학 세트).",
     "selection_basis": "데스크 리젝 재투고(33 §1): N0 선별 건너뜀, 종속변수 정의만 36 자료지도에서 가져옴",
     "offset": "ext__undx_exam", "exclude_years": [],
     "forced": X(FORCED), "negative_controls": X(NEG),
     "offset_E_column": "E_std", "offset_E_file": "UNDX_Estd3.csv", "offset_E_label": LAB_M,
     "graph": "593-edge contact graph, ST_GRAPH=04_분석/UNDX/graph_593.graph",
     "population_override": pov, "sensitivity_only_extra": X(SENS),
     "version": "v2 diagnosis-reach pathway (screening composition, deprivation, education, care access, lifestyle risk), 2011-2024",
     "fixed_on": "2026-11-28 (공변량 모형 적합 전 고정; 열람한 것 = E 빌더 출력(전국 합·SIR 범위)과 풀 기술통계뿐, 계수 미열람)",
     "sets": SETS, "transform": {XK(v): "none" for v in FORCED + NEG + SENS + HYP},
     "expected_direction": {XK(k): v for k, v in EXPECT.items()},
     "evidence": {XK(k): "근거 문헌은 S04 정독 단계에서 확정(적합 전에는 방향과 기전만 고정)" for k in HYP},
     "rules": {"likelihood": "forced-only 모형 WAIC 낮은 쪽(Poisson/NB)", "set_choice": "WAIC 최소, 4 이내면 변수 적은 세트", "credible": "95% CrI 1 제외", "vif_drop": 10, "vif_action": "drop", "multiverse_specs": 200,
               "main_model_note": "주모형 = S1_narrative_full(가설 9 + 강제통제 5). 세트를 다시 바꾸지 않음. VIF>10 후보는 80이 반복 제거, 강제통제 VIF>10이 남으면 80 뒤 게이트에서 중단.",
               "years": [2011, 2024], "windows": WIN, "covid_post_from": 2020, "windows_note": "시리즈 표준 3창(결과 전 고정)."},
     "note": "UNDX = 시군구 일반건강검진 판정 수검자 중 1차 판정에서 고혈압 또는 당뇨병 질환의심으로 분류된 실인원(이미 진단·치료 중인 유질환자는 제외되는 범주). 원표 시군구 합 = 전국 값(성별·연도별 차 0, numbers_undx_source.json). 시군구 성×연령 교차표 없음 → 수검자 연령구조는 인구×전국 수검률로 추정(E 방법 한계, 성별 E 민감도 sexE).",
     "extra_columns": {"ext__" + v: [POOL, v] for v in allv}}
OUT = {}
VERS = {"std3": None,
 "sexE": ("민감도: 대안 E(성별만 표준화)", {"offset_E_column": "E_sex", "offset_E_label": "sex-only standardised E (observed attendees by sex)"}),
 "smaid": ("민감도: 의료급여 1종 강제 추가", {"forced": X(FORCED + ["medical_aid1_per100k"])}),
 "s577": ("민감도: 그래프만 queen 577", {}),
 "s2": ("민감도: 80세 이상 비율 강제통제 없음", {"forced": X(FORCED[:4])}),
 "sc": ("민감도: 비표준화(조) E(수검자 × 전국 연도 율)", {"offset_E_column": "E_crude_exam", "offset_E_label": "crude E (attendees x national annual proportion)"}),
 "x2021": ("민감도: 2020–2021 제외(코로나19 시기 수검 감소)", {"exclude_years": [2020, 2021]}),
 "y1824": ("민감도: 2018–2024만(2018 고혈압 판정 성분 전국 계단 1.139, G09)", {"exclude_years": list(range(2011, 2018))})}
for ver, spec in VERS.items():
    j = make()
    if spec:
        j["sens_note"] = spec[0]; j.update(spec[1])
        if "forced" in spec[1]: j["sensitivity_only_extra"] = [v for v in j["sensitivity_only_extra"] if v not in j["forced"]]
    OUT[ver] = j
H = []
for ver, j in OUT.items():
    fp = os.path.join(HERE, f"sets_UNDX_v2{ver}.json"); json.dump(j, open(fp, "w"), ensure_ascii=False, indent=1)
    H.append(f"sets_UNDX_v2{ver}.json sha256={hashlib.sha256(open(fp, 'rb').read()).hexdigest()}")
rows = [dict(variable=XK(v), role="hypothesis", expected_direction=EXPECT[v], in_S1=True) for v in HYP] + [dict(variable=XK(v), role="forced_control", expected_direction="통제(방향 가설 없음)", in_S1=True) for v in FORCED] + \
       [dict(variable=XK(v), role="negative_control", expected_direction="0(연관 없음 기대)", in_S1=False) for v in NEG] + [dict(variable=XK(v), role="sensitivity_only", expected_direction="민감도 전용", in_S1=False) for v in SENS]
hp = os.path.join(HERE, "hypothesis_table_UNDX_v2.csv"); pd.DataFrame(rows).to_csv(hp, index=False, encoding="utf-8-sig")
H.append("hypothesis_table_UNDX_v2.csv sha256=" + hashlib.sha256(open(hp, "rb").read()).hexdigest())
open(os.path.join(HERE, "sets_UNDX_v2_hash_before_fit.txt"), "w").write("# sets json and hypothesis table SHA-256, before fitting\n" + "\n".join(H) + "\n")
print("\n".join(H))
