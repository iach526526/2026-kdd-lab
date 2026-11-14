# %% [markdown]
# # 期末簡報佐證圖：客戶關係群組的申購率（同年比較）
# 關係群組依 poutcome：從未接觸（nonexistent）、曾接觸未成交（failure）、前次成功（success）。
# 分年畫（2008–2010）：全期合併會出現辛普森悖論。2008 年前次成功只有 35 人，標註樣本數。
# 每根長條標申購率與該群在當年的占比。
# 資料：bank-additional-full.csv；年份由月份回跳切分（資料依日期排序）。輸出到 slide/img/。

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon

plt.rcParams["font.sans-serif"] = [
    "Arial Unicode MS",
    "PingFang TC",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False

SURFACE = "#202228"  # 與簡報（uncover invert）底色相同
TEXT_PRIMARY = "#EDF1F4"
TEXT_SECONDARY = "#AEB8C2"
GRID = "#3A3D44"
BASELINE = "#5A5F68"
SERIES = "#3987e5"  # 已通過 dataviz validate_palette（dark，surface #202228）
GROUPS = [("nonexistent", "從未接觸"), ("failure", "曾接觸未成交"), ("success", "前次成功")]
YEARS = [2008, 2009, 2010]


def load_data(path="./bank-additional/bank-additional-full.csv"):
    data = pd.read_csv(path, sep=";")
    data["subscribed"] = data["y"].eq("yes")
    month_order = {m: i for i, m in enumerate(
        ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    )}
    month_index = data["month"].map(month_order).to_numpy()
    data["year"] = 2008 + np.concatenate([[0], np.cumsum(np.diff(month_index) < 0)])
    return data


def rounded_bar(ax, pos, length, thickness, color, horizontal=False, radius_px=4):
    """畫一根長條：資料端 4px 圓角、基線端直角。圓角半徑換算成兩軸各自的資料單位，避免變形。"""
    box = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    px_x, px_y = box.width / (x1 - x0), box.height / (y1 - y0)
    rx, ry = radius_px / px_x, radius_px / px_y
    arc = np.linspace(0, np.pi / 2, 12)
    if horizontal:
        top, bottom = pos + thickness / 2, pos - thickness / 2
        r_len, r_th = min(rx, length / 2), min(ry, thickness / 2)
        points = [(0, bottom), (length - r_len, bottom)]
        points += [(length - r_len + r_len * np.sin(a), bottom + r_th - r_th * np.cos(a)) for a in arc]
        points += [(length - r_len + r_len * np.cos(a), top - r_th + r_th * np.sin(a)) for a in arc]
        points += [(0, top)]
    else:
        left, right = pos - thickness / 2, pos + thickness / 2
        r_th, r_len = min(rx, thickness / 2), min(ry, length / 2)
        points = [(left, 0), (left, length - r_len)]
        points += [(left + r_th - r_th * np.cos(a), length - r_len + r_len * np.sin(a)) for a in arc]
        points += [(right - r_th + r_th * np.sin(a), length - r_len + r_len * np.cos(a)) for a in arc]
        points += [(right, 0)]
    ax.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor="none"))


def style_axis(ax, title, vmax, step, horizontal=False):
    ax.set_facecolor(SURFACE)
    value_axis = ax.xaxis if horizontal else ax.yaxis
    (ax.set_xlim if horizontal else ax.set_ylim)(0, vmax)
    (ax.set_xticks if horizontal else ax.set_yticks)(np.arange(0, vmax + 1e-9, step))
    value_axis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="x" if horizontal else "y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ["top", "right", "bottom", "left"]:
        ax.spines[side].set_visible(False)
    baseline = ax.spines["left" if horizontal else "bottom"]
    baseline.set_visible(True)
    baseline.set_color(BASELINE)
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=15, length=0)
    ax.set_title(title, loc="left", fontsize=18, color=TEXT_PRIMARY, pad=14)


# %%
data = load_data()
rates = data.pivot_table(index="poutcome", columns="year", values="subscribed") * 100
shares = pd.crosstab(data["poutcome"], data["year"], normalize="columns") * 100  # 各年占比
counts = pd.crosstab(data["poutcome"], data["year"])
fig, axes = plt.subplots(1, len(YEARS), figsize=(13.2, 3.9), sharey=True, gridspec_kw={"wspace": 0.12})
fig.patch.set_facecolor(SURFACE)
for ax, year in zip(axes, YEARS):
    style_axis(ax, f"{year} 年", 100, 25, horizontal=True)
    ax.set_ylim(len(GROUPS) - 0.4, -0.6)
    ax.set_xticks([0, 25, 50, 75])  # 不標 100%，避免和右圖的 0% 擠在一起
    for i, (key, _) in enumerate(GROUPS):
        rate, n = rates.loc[key, year], counts.loc[key, year]
        rounded_bar(ax, i, rate, 0.42, SERIES, horizontal=True)
        label = f"{rate:.1f}%" + (f"  n={n}" if n < 100 else "")
        ax.text(rate + 2, i - 0.13, label, ha="left", va="center", fontsize=14, color=TEXT_PRIMARY)
        ax.text(rate + 2, i + 0.2, f"占 {shares.loc[key, year]:.1f}%", ha="left", va="center",
                fontsize=11.5, color=TEXT_SECONDARY)
axes[0].set_yticks(range(len(GROUPS)), [label for _, label in GROUPS], fontsize=16)

fig.savefig("slide/img/chart_relationship.png", dpi=200, bbox_inches="tight", facecolor=SURFACE)
plt.close(fig)


# %% [markdown]
# ## 前 10% 名單申購率與族群差異比率（期末簡報 slide/final_prediction.md）
# 數字來自 Lun/run_experiments.py 的 LDA 滾動預測（測試段第 32,000 筆起），
# 每年內每 250 筆依分數重排、取前 10%；關係分群排序同層內取隨機抽樣的期望值。
# 重算程式：scratchpad 的 check1–3.py 與教授審查腳本 12_round2_peryear.py。

# %%
RULE_COLOR = SERIES        # 關係分群排序：類別色 1（藍）
MODEL_COLOR = "#d95926"    # LDA 模型：類別色 2（橘），與藍色一起通過 validate_palette（dark）
RANDOM_COLOR = "#6B717B"   # 隨機挑選：中性灰，當作背景基準

TOP10 = {  # 年份: (隨機挑選, 關係分群排序, LDA 模型)
    2009: (21.3, 34.0, 34.5),
    2010: (52.1, 77.0, 78.2),
}
ROWS = [("隨機挑選", RANDOM_COLOR), ("關係分群排序", RULE_COLOR), ("LDA 模型", MODEL_COLOR)]

fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.3), sharey=True, gridspec_kw={"wspace": 0.12})
fig.patch.set_facecolor(SURFACE)
for ax, (year, values) in zip(axes, TOP10.items()):
    style_axis(ax, f"{year} 年", 100, 25, horizontal=True)
    ax.set_ylim(len(ROWS) - 0.4, -0.6)
    ax.set_xticks([0, 25, 50, 75])
    for i, ((_, color), value) in enumerate(zip(ROWS, values)):
        rounded_bar(ax, i, value, 0.5, color, horizontal=True)
        ax.text(value + 2, i, f"{value:.1f}%", ha="left", va="center", fontsize=15, color=TEXT_PRIMARY)
axes[0].set_yticks(range(len(ROWS)), [name for name, _ in ROWS], fontsize=16)
fig.savefig("slide/img/chart_top10.png", dpi=200, bbox_inches="tight", facecolor=SURFACE)
plt.close(fig)

# %%
GAP = [  # 族群, 關係分群排序, LDA 模型（2009–2010 測試段，年內批次）
    ("藍領", 0.94, 0.43),
    ("服務業", 0.98, 0.47),
    ("退休族", 0.97, 2.20),
    ("學生", 0.97, 2.83),
]
fig, ax = plt.subplots(figsize=(11.2, 3.9))
fig.patch.set_facecolor(SURFACE)
ax.set_facecolor(SURFACE)
ax.set_xscale("log")
ax.set_xlim(0.25, 4)
ax.set_ylim(len(GAP) - 0.4, -0.9)
ticks = [0.25, 0.5, 1, 2, 4]
ax.set_xticks(ticks, [f"{t:g}" for t in ticks])
ax.xaxis.set_minor_locator(plt.NullLocator())
ax.grid(axis="x", color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
for side in ["top", "right", "left", "bottom"]:
    ax.spines[side].set_visible(False)
ax.tick_params(colors=TEXT_SECONDARY, labelsize=15, length=0)
ax.axvspan(0.25, 0.8, color="#2A2D35", zorder=0)
ax.axvline(0.8, color=BASELINE, linewidth=1.5, linestyle=(0, (4, 3)), zorder=1)
ax.axvline(1, color=TEXT_SECONDARY, linewidth=1.5, zorder=1)
ax.text(0.79, -0.72, "門檻 0.8", ha="right", va="center", fontsize=13, color=TEXT_SECONDARY)
ax.text(1.03, -0.72, "與全體相同", ha="left", va="center", fontsize=13, color=TEXT_SECONDARY)
for i, (_, rule, model) in enumerate(GAP):
    ax.plot([rule, model], [i, i], color=BASELINE, linewidth=2, zorder=2)
    ax.scatter(rule, i, s=150, color=RULE_COLOR, edgecolor=SURFACE, linewidth=2, zorder=3)
    ax.scatter(model, i, s=150, color=MODEL_COLOR, edgecolor=SURFACE, linewidth=2, zorder=3)
    offset = 0.93 if model < rule else 1.08
    ax.text(model * offset, i, f"{model:.2f}", ha="right" if model < rule else "left", va="center",
            fontsize=15, color=TEXT_PRIMARY)
ax.set_yticks(range(len(GAP)), [name for name, _, _ in GAP], fontsize=16, color=TEXT_PRIMARY)
legend = [plt.Line2D([], [], marker="o", linestyle="", markersize=11, color=c, label=l)
          for l, c in [("關係分群排序", RULE_COLOR), ("LDA 模型", MODEL_COLOR)]]
ax.legend(handles=legend, loc="lower right", bbox_to_anchor=(1, 1.0), ncol=2, frameon=False,
          fontsize=14, labelcolor=TEXT_PRIMARY, handletextpad=0.3, columnspacing=1.4)
fig.savefig("slide/img/chart_group_gap.png", dpi=200, bbox_inches="tight", facecolor=SURFACE)
plt.close(fig)
