# %% [markdown]
# # 簡報佐證圖：客戶關係群組的申購率（同年比較）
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
