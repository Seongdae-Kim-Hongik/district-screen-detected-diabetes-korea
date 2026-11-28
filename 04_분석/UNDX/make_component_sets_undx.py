#!/usr/bin/env python3
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
import os, json, hashlib, sqlite3, unicodedata, shutil
import pandas as pd
NFC = lambda s: unicodedata.normalize("NFC", str(s))
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(os.path.dirname(HERE)); PAN = os.path.join(SK, "02_패널"); AN = os.path.dirname(HERE)
DB = os.environ["ST_REF_DATASET"]
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True); KEY = pd.read_sql("select distinct key, fbd_region from region_year", con); con.close(); KEY["fbd_region"] = KEY.fbd_region.map(NFC)
P = pd.read_csv(os.path.join(PAN, "EXT_canonical_pool_UNDX.csv"), encoding="utf-8-sig"); P["fbd_region"] = P.fbd_region.map(NFC)
base = json.load(open(os.path.join(HERE, "sets_UNDX_std3.json"), encoding="utf-8"))
H = []
for T, lab_en, lab_ko, code in [("UNDXH", "suspected hypertension", "검진 미진단 고혈압 질환의심", "00402"), ("UNDXD", "suspected diabetes", "검진 미진단 당뇨병 질환의심", "00403")]:
    E = pd.read_csv(os.path.join(PAN, f"{T}_Estd.csv")).merge(KEY, on="key", how="left", validate="many_to_one"); assert E.fbd_region.notna().all()
    E["E_crude_exam"] = E.E; E3 = E[["year", "fbd_region", "cases", "examinees", "E_std", "E_sex", "E_crude_exam", "E_pop"]]; E3.to_csv(os.path.join(PAN, f"{T}_Estd3.csv"), index=False, encoding="utf-8-sig")
    c = T.lower() + "_cases"; Q = P.merge(E3[["year", "fbd_region", "cases"]].rename(columns={"cases": c}), on=["year", "fbd_region"], how="left", validate="one_to_one"); assert Q[c].notna().all() and (Q[c] <= Q.undx_cases).all()
    pool = f"EXT_canonical_pool_{T}.csv"; Q.to_csv(os.path.join(PAN, pool), index=False, encoding="utf-8-sig")
    j = json.loads(json.dumps(base)); j["tag"] = T; j["outcome_column"] = "ext__" + c
    j["outcome_label_en"] = f"Number of general health screening attendees flagged at the first-stage judgement as {lab_en} (not already diagnosed or treated; KOSIS DT_35007_N103 {code}, annual)"
    j["disease_en"] = f"Screen-detected {lab_en} among attendees not on treatment"; j["disease_ko"] = lab_ko
    j["offset_E_file"] = f"{T}_Estd3.csv"; j["offset_E_label"] = base["offset_E_label"].replace("suspected hypertension or diabetes", lab_en).replace("DT_35007_N104", f"DT_35007_N104 grp {code[-3:]}")
    j["extra_columns"] = {k: [pool, v[1]] for k, v in base["extra_columns"].items()}; j["extra_columns"]["ext__" + c] = [pool, c]
    j["graph"] = j["graph"].replace("UNDX/", f"{T}/"); j["note"] = f"{T} = UNDX 성분(사전 등록 2차 결과, 주모형 S1 세트 그대로). " + base["note"]
    D = os.path.join(AN, T); os.makedirs(D, exist_ok=True); shutil.copy2(os.path.join(HERE, "graph_593.graph"), D)
    for f in ["hypothesis_table_UNDX.csv"]:
        if os.path.exists(os.path.join(HERE, f)): shutil.copy2(os.path.join(HERE, f), os.path.join(D, f.replace("UNDX", T)))
    fp = os.path.join(D, f"sets_{T}_std3.json"); json.dump(j, open(fp, "w"), ensure_ascii=False, indent=1); H.append(f"{os.path.relpath(fp, AN)} sha256={hashlib.sha256(open(fp, 'rb').read()).hexdigest()}")
open(os.path.join(HERE, "sets_components_hash_before_fit.txt"), "w").write("# component sets SHA-256, before fitting\n" + "\n".join(H) + "\n"); print("\n".join(H))
