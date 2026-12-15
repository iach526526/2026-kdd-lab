# %% [markdown]
# # 敘述性統計（bank-additional-full.csv）
# 產出四張圖到 eda_img/：目標分布、數值欄位直方圖、類別欄位次數、數值相關係數熱圖。
# 注意：duration 只有通話結束才知道，僅供描述、不可作為建模特徵；pdays=999 代表從未聯絡過。

# %%
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = [
    "Arial Unicode MS",
    "PingFang TC",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False

OUT = "eda_img"
os.makedirs(OUT, exist_ok=True)

# %% 1. 讀取資料與基本摘要
bank = pd.read_csv("./bank-additional/bank-additional-full.csv", sep=";")
num_cols = bank.select_dtypes(include="number").columns.tolist()
cat_cols = bank.select_dtypes(include=["object", "str"]).columns.drop("y").tolist()

print(f"shape: {bank.shape}")
print(bank["y"].value_counts(normalize=True).map("{:.1%}".format))
print(bank[num_cols].describe().T.round(2))

# %% 2. 目標變數分布（類別不平衡 88.7% vs 11.3%）
counts = bank["y"].value_counts()
fig, ax = plt.subplots(figsize=(5, 4))
bars = ax.bar(counts.index, counts.values, color=["#3987e5", "#e55339"])
for bar, n in zip(bars, counts.values):
    ax.text(bar.get_x() + bar.get_width() / 2, n, f"{n:,}\n({n / len(bank):.1%})",
            ha="center", va="bottom")
ax.set_title("目標 y 分布（申購定存）")
ax.set_ylim(0, counts.max() * 1.15)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(f"{OUT}/target_dist.png", dpi=150)

# %% 3. 數值欄位直方圖 — 拆成兩張（客戶與活動 / 總體經濟），字放大供簡報用
NUM_SLIDES = [
    ("numeric_activity", "客戶與行銷活動欄位分布（pdays=999 為「從未聯絡」）",
     ["age", "duration", "campaign", "pdays", "previous"]),
    ("numeric_macro", "總體經濟指標分布",
     ["emp.var.rate", "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed"]),
]
for name, title, cols in NUM_SLIDES:
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    for ax, col in zip(axes.flat, cols):
        ax.hist(bank[col], bins=40, color="#3987e5", edgecolor="white", linewidth=0.3)
        ax.set_title(col, fontsize=22)
        ax.tick_params(labelsize=16)
    axes.flat[-1].set_visible(False)  # 每張 5 欄，最後一格留白
    fig.suptitle(title, fontsize=26)
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.png", dpi=150)

# %% 4. 類別欄位次數圖 — 拆成兩張（客戶屬性 / 行銷接觸屬性），字放大供簡報用
# yes/no 二元欄位（default/housing/loan）另開一張，不在此重複
CAT_SLIDES = [
    ("categorical_client", "客戶屬性次數（unknown 代表缺值）",
     ["job", "marital", "education"], (1, 3)),
    ("categorical_campaign", "行銷接觸屬性次數（unknown 代表缺值）",
     ["contact", "month", "day_of_week", "poutcome"], (2, 2)),
]
for name, title, cols, (rows, cols_per_row) in CAT_SLIDES:
    fig, axes = plt.subplots(rows, cols_per_row, figsize=(6.5 * cols_per_row, 5 * rows + 2))
    for ax, col in zip(axes.flat, cols):
        vc = bank[col].value_counts()
        ax.bar(vc.index.astype(str), vc.values, color="#f28e2b")
        ax.set_title(col, fontsize=22)
        ax.tick_params(axis="x", labelrotation=45, labelsize=16)
        ax.tick_params(axis="y", labelsize=16)
    for ax in axes.flat[len(cols):]:
        ax.set_visible(False)
    fig.suptitle(title, fontsize=26)
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.png", dpi=150)

# %% 5. 二元欄位（yes/no）分布 — 綠色柱狀，標題與類別值中文化
BIN_COLS = {"default": "信用違約（default）", "housing": "房貸（housing）", "loan": "個人貸款（loan）"}
VALUE_CN = {"yes": "是", "no": "否", "unknown": "unknown"}
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
for ax, (col, cn) in zip(axes.flat, BIN_COLS.items()):
    vc = bank[col].value_counts()
    ax.bar([VALUE_CN.get(v, v) for v in vc.index], vc.values, color="#4caf50")
    ax.set_title(cn, fontsize=22)
    ax.tick_params(axis="x", labelsize=16)
    ax.tick_params(axis="y", labelsize=16)
fig.suptitle("二元欄位分布（unknown 代表缺值）", fontsize=26)
fig.tight_layout()
fig.savefig(f"{OUT}/binary_dist.png", dpi=150)

# %% 6. 數值欄位相關係數熱圖
corr = bank[num_cols].corr()
fig, ax = plt.subplots(figsize=(9, 7))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right", fontsize=8)
ax.set_yticks(range(len(corr)), corr.index, fontsize=8)
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=6,
                color="black")
fig.colorbar(im, ax=ax, shrink=0.8)
ax.set_title("數值欄位 Pearson 相關係數")
fig.tight_layout()
fig.savefig(f"{OUT}/numeric_corr.png", dpi=150)

print(f"\n圖已輸出至 {OUT}/")
