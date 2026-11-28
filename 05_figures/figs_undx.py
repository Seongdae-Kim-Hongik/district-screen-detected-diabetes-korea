#!/usr/bin/env python3
# Part of the public analysis code for suspected diabetes and hypertension flagged at health screening in Korean districts, 2011-2024 (MIT licence). Inputs are read from environment variables; see README.md.
import os, unicodedata
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
SHP = os.environ["ST_SHP"]; AN = os.environ["ST_AN"]; FIGOUT = os.environ["ST_FIGOUT"]
NFC = lambda s: unicodedata.normalize("NFC", str(s))
plt.rcParams.update({"font.family": "Arial", "font.size": 8})
G = gpd.read_file(SHP); G["region"] = G["region"].map(NFC)
if G.crs is None: G = G.set_crs(5179, allow_override=True)
OUTS = [("UNDX", "a", "Hypertension or diabetes"), ("UNDXH", "b", "Hypertension"), ("UNDXD", "c", "Diabetes")]
M = {}
for T, _, _ in OUTS:
    R = pd.read_csv(os.path.join(AN, T, "results_std3", "S6_spatial_RR.csv")); R["fbd_region"] = R.fbd_region.map(NFC)
    m = G.merge(R, left_on="region", right_on="fbd_region", how="left"); assert m.RR.notna().all() and len(m) == 229; M[T] = m
lo = min(m.RR.min() for m in M.values()); hi = max(m.RR.max() for m in M.values())
norm = TwoSlopeNorm(vmin=lo, vcenter=1.0, vmax=hi)
fig, ax = plt.subplots(1, 3, figsize=(7.0, 3.6))
for a, (T, l, lab) in zip(ax, OUTS):
    m = M[T]
    m.plot(column="RR", cmap="RdBu_r", norm=norm, linewidth=0.12, edgecolor="#777777", ax=a)
    m[m["class"] == "hotspot"].boundary.plot(ax=a, color="#7b0000", linewidth=0.55)
    m[m["class"] == "coldspot"].boundary.plot(ax=a, color="#08306b", linewidth=0.55, linestyle=(0, (2, 1)))
    a.set_axis_off(); a.set_title(lab, fontsize=8, pad=2); a.text(0.0, 1.02, l, transform=a.transAxes, fontsize=11, fontweight="bold", va="bottom")
a0 = ax[0]; x0, x1 = a0.get_xlim(); y0, y1 = a0.get_ylim()
bx, by = x0 + 0.62 * (x1 - x0), y0 + 0.06 * (y1 - y0); a0.plot([bx, bx + 100000], [by, by], color="k", lw=1.6); a0.text(bx + 50000, by + 0.02 * (y1 - y0), "100 km", ha="center", va="bottom", fontsize=6.5)
a0.annotate("N", xy=(x0 + 0.92 * (x1 - x0), y0 + 0.92 * (y1 - y0)), xytext=(x0 + 0.92 * (x1 - x0), y0 + 0.80 * (y1 - y0)), ha="center", va="center", fontsize=7, arrowprops=dict(arrowstyle="-|>", color="k", lw=0.8))
sm = plt.cm.ScalarMappable(cmap="RdBu_r", norm=norm)
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.05, pad=0.04, aspect=40); cb.set_label("Residual district relative risk (posterior mean)")
fig.legend(handles=[Line2D([], [], color="#7b0000", lw=1.0, label="Hotspot (solid outline)"), Line2D([], [], color="#08306b", lw=1.0, ls=(0, (2, 1)), label="Coldspot (dashed outline)")],
           loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=2, frameon=False, fontsize=7)
os.makedirs(FIGOUT, exist_ok=True)
for ext, dpi in (("tif", 600), ("png", 200)):
    fig.savefig(os.path.join(FIGOUT, f"Fig1.{ext}"), dpi=dpi, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"} if ext == "tif" else None)
plt.close(fig)
Y = pd.read_csv(os.path.join(AN, "UNDX", "results_std3", "S91_moran_year_components.csv")); Y = Y[Y.expected == "E_std"]
TR = pd.read_csv(os.path.join(AN, "UNDX", "results_std3", "S91_moran_trend.csv")); TR = TR[TR.expected == "E_std"].set_index("outcome")
fig, a = plt.subplots(figsize=(5.6, 3.6))
a.axvspan(2019.5, 2021.5, color="#e8e8e8", zorder=0); a.text(2020.5, 0.775, "COVID-19\n2020–2021", ha="center", va="top", fontsize=6, color="#555555")
a.axvspan(2017.5, 2018.5, color="#f3e6c8", zorder=0); a.text(2018.0, 0.775, "Hypertension\nflag step 2018", ha="center", va="top", fontsize=6, color="#555555")
sty = {"UNDX": ("#444444", "o", "-", "Hypertension or diabetes"), "UNDXH": ("#c0392b", "s", "-", "Hypertension"), "UNDXD": ("#2471a3", "^", "--", "Diabetes")}
nl = Y.groupby("year")[["null_lo", "null_hi"]].agg({"null_lo": "min", "null_hi": "max"})
a.fill_between(nl.index, nl.null_lo, nl.null_hi, color="#bbbbbb", alpha=0.5, lw=0, label="95% permutation range under no clustering")
fmtp = lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"
fm = lambda x: f"{x:.3f}".replace("-", "\u2212")
for T, (c, mk, ls, lab) in sty.items():
    d = Y[Y.outcome == T].sort_values("year"); t = TR.loc[T]
    a.plot(d.year, d.moran_I, color=c, marker=mk, ls=ls, ms=4, lw=1.3, label=f"{lab}: trend {fm(t.slope_per_decade)} per decade (95% CI {fm(t.slope_lo)} to {fm(t.slope_hi)}); permutation P {fmtp(t.p_trend_perm)}")
a.set_xlabel("Year"); a.set_ylabel("Global Moran’s I of log standardized ratio"); a.set_ylim(-0.1, 0.78); a.set_xticks(range(2011, 2025, 2)); a.axhline(0, color="k", lw=0.5)
a.spines[["top", "right"]].set_visible(False); a.legend(frameon=False, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=1)
plt.tight_layout()
for ext, dpi in (("tif", 600), ("png", 200)):
    fig.savefig(os.path.join(FIGOUT, f"Fig2.{ext}"), dpi=dpi, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"} if ext == "tif" else None)
plt.close(fig)
from PIL import Image
for k in (1, 2):
    fp = os.path.join(FIGOUT, f"Fig{k}.tif"); im = Image.open(fp)
    if im.mode != "RGB": im.convert("RGB").save(fp, compression="tiff_lzw", dpi=(600, 600))
print("figs ok")
