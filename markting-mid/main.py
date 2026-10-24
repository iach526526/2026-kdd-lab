# %% [markdown]
# # 問卷資料前處理
# # 目前只在記憶體中建立與整理 DataFrame；不輸出檔案或繪圖。

# %%
import numpy as np
import pandas as pd

from preprocessing import (
    build_multi_select_long,
    clean_basic,
    create_balanced_gender_sample,
    drop_q4_q5_anomaly,
    encode_data,
    load_data,
    split_options,
    unify_multi_select_text,
)

# %% [markdown]
# ## 載入原始資料

# %%
sample_data = load_data()
sample_data.shape

# %% [markdown]
# ## 基本檢查與欄位整理
#
# 移除提交時間，以及全數皆為「是」的 Q1。Q4、Q5 的「4」與 Q6 的
# 「超過2～4小時」先保留，避免未確認前自行猜測答案。

# %%
clean_data, timestamp_col, student_col = clean_basic(sample_data)
clean_data = drop_q4_q5_anomaly(clean_data)

print(f"原始資料：{sample_data.shape[0]} 筆、{sample_data.shape[1]} 欄")
print(f"分析資料：{clean_data.shape[0]} 筆、{clean_data.shape[1]} 欄")
clean_data.shape

# %% [markdown]
# ## 統一複選答案的已知文字差異
#
# 只修正已確認的同義／拼寫差異。原始 `sample_data` 不變；Q4、Q5、Q6
# 的異常答案保留原值，待確認後再決定如何處理。

# %%
clean_data = unify_multi_select_text(clean_data)
clean_data.shape

# %% [markdown]
# ## 複選題整理為長表
#
# 每列代表一位回答者在一題中選擇的一個選項。`is_none_option` 標記
# 「幾乎不參加／沒有遇到困難／沒有疑慮」等答案，後續可選擇是否納入分析。

# %%
multi_select_long = build_multi_select_long(clean_data)
multi_select_long.head()

# %% [markdown]
# ## 性別平衡樣本
#
# 僅供男女分組比較：以較少的男性樣本數為基準，固定亂數種子抽取女性；
# 「不願透漏」不納入這個二組平衡樣本，但仍保留在 `clean_data` 全體資料中。
# 不要用平衡樣本呈現全體回答分布。

# %%
balanced_gender_data = create_balanced_gender_sample(clean_data)
balanced_gender_data["您的生理性別"].value_counts()

# ## 前處理檢查

# %%
assert len(clean_data) == len(sample_data)
assert timestamp_col not in clean_data.columns
assert student_col not in clean_data.columns
assert balanced_gender_data["您的生理性別"].value_counts().nunique() == 1
assert len(multi_select_long) > len(clean_data)

# %%
balanced_gender_data[["respondent_id", "您的生理性別"]].head()

# %% [markdown]
# ## 類別文字轉編號
#
# 建立 `encoded_data` 作為平衡樣本的編碼副本，原本的文字資料不變。
# `OrdinalEncoder` 產生的編號只是類別 ID，不代表類別之間有大小或順序；
# 缺值／未見類別為 0。`category_codebook` 保存編號與原文字的對照；
# 複選答案逐選項編號，不把整組組合視為一類。

# %%
encoded_data, category_codebook = encode_data(
    clean_data, balanced_gender_data, multi_select_long, sample_data
)
encoded_preview = encoded_data.head().set_index("respondent_id").T
encoded_preview

# %% [markdown]
# ## 產品定位圖：陌生人接受度 × 平台使用意願 × 疑慮程度
#
# 使用已編碼的 `encoded_data` 繪製泡泡圖。Q13、Q17 先從
# `category_codebook` 的編碼對應，轉回正確的五級態度量表分數；
# Q18 只計算實質疑慮選項數，排除「沒有特別疑慮」「沒有需求」。
# 泡泡大小為該組合人數，顏色為平均實質疑慮選項數。

# %%
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = [
    "Arial Unicode MS",
    "PingFang TC",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False

q13_col = "如果有隨機的陌生同性和您同行，您的接受度為？"
q17_col = "若有一個平台能讓您尋找或發布各類實體活動，並協助補足活動所需人數，您的使用意願為何？"

q13_order = ["非常不願意", "不願意", "普通", "願意", "非常願意"]
q17_order = ["完全不願意", "不太願意", "普通", "願意", "非常願意"]

# 從 category_codebook 建立 encoded code -> 正確有序分數 的映射
q13_codebook = category_codebook[category_codebook["field"] == q13_col].set_index(
    "code"
)["text"]
q17_codebook = category_codebook[category_codebook["field"] == q17_col].set_index(
    "code"
)["text"]

q13_score_map = {code: q13_order.index(text) + 1 for code, text in q13_codebook.items()}
q17_score_map = {code: q17_order.index(text) + 1 for code, text in q17_codebook.items()}

# Q18 非疑慮選項的編碼（從 codebook 的 Q18 區段取得）
q18_none_codes = set(
    category_codebook.loc[
        (category_codebook["field"] == "Q18")
        & (category_codebook["text"].isin({"沒有特別疑慮", "沒有需求"})),
        "code",
    ]
)


def count_real_concerns_from_codes(answer):
    if pd.isna(answer) or not answer:
        return 0
    codes = [int(code.strip()) for code in answer.split(", ") if code.strip()]
    return sum(1 for code in codes if code not in q18_none_codes)


plot_frame = encoded_data.copy()
plot_frame["q13_score"] = plot_frame["Q13"].map(q13_score_map)
plot_frame["q17_score"] = plot_frame["Q17"].map(q17_score_map)
plot_frame["concern_count"] = plot_frame["Q18"].apply(count_real_concerns_from_codes)

bubble_data = plot_frame.groupby(["q13_score", "q17_score"], as_index=False).agg(
    n=("respondent_id", "count"), avg_concern=("concern_count", "mean")
)

fig, ax = plt.subplots(figsize=(9, 7))
scatter = ax.scatter(
    bubble_data["q13_score"],
    bubble_data["q17_score"],
    s=bubble_data["n"] * 35,
    c=bubble_data["avg_concern"],
    cmap="YlOrRd",
    alpha=0.7,
    edgecolors="black",
    linewidths=0.5,
)

ax.set_xticks(range(1, 6))
ax.set_xticklabels(q13_order, rotation=15, ha="right")
ax.set_yticks(range(1, 6))
ax.set_yticklabels(q17_order, rotation=0, ha="right")
ax.set_xlabel("與陌生人同行接受度 (Q13)")
ax.set_ylabel("平台使用意願 (Q17)", rotation=0, ha="right", labelpad=15)
ax.set_title("產品定位圖：陌生人接受度 × 平台使用意願 × 疑慮程度")
ax.axhline(3, color="gray", linestyle="--", linewidth=0.8)
ax.axvline(3, color="gray", linestyle="--", linewidth=0.8)

cbar = plt.colorbar(scatter, ax=ax)
cbar.ax.set_title("平均實質疑慮選項數", pad=10)

for _, row in bubble_data.iterrows():
    ax.annotate(
        int(row["n"]),
        (row["q13_score"], row["q17_score"]),
        textcoords="offset points",
        xytext=(0, 0),
        ha="center",
        va="center",
        fontsize=8,
        color="black",
    )

plt.tight_layout()
plt.savefig("product_positioning.png", dpi=150)
plt.show()

print(f"總樣本數：{len(plot_frame)}")
print("Q13 code -> score:", q13_score_map)
print("Q17 code -> score:", q17_score_map)
print("Q18 non-concern codes:", q18_none_codes)
bubble_data.sort_values("n", ascending=False)

# %%
# Q4 × Q5 熱力圖：想參加 vs 實際參加天數
#
# 觀察「想參加天數多於實際參加天數」的族群

# %%
q4_col = "過去一個月，您平均每週有幾天想參加課外以外的實體活動，例如打球、打麻將、讀書會、夜唱等？"
q5_col = "過去一個月，您平均每週實際參與幾天課外活動"
q4_q5_order = ["0天", "1～3天", "4～6天", "7天"]
q4_q5_labels = ["0天", "1～3天", "4～6天", "7天"]


def plot_q4_q5_heatmap(data, title, filename):
    frame = data.copy()
    frame[q4_col] = pd.Categorical(frame[q4_col], categories=q4_q5_order, ordered=True)
    frame[q5_col] = pd.Categorical(frame[q5_col], categories=q4_q5_order, ordered=True)
    ctab = pd.crosstab(frame[q4_col], frame[q5_col])
    ctab = ctab.reindex(index=q4_q5_order, columns=q4_q5_order, fill_value=0)

    fig, ax = plt.subplots(figsize=(12, 9))
    im = ax.imshow(ctab.values, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(range(len(q4_q5_order)))
    ax.set_yticks(range(len(q4_q5_order)))
    ax.set_xticklabels(q4_q5_labels, rotation=0, ha="center", fontsize=20)
    ax.set_yticklabels(q4_q5_labels, rotation=0, ha="right", fontsize=20)
    ax.set_xlabel("Q5 實際參加天數", fontsize=20, labelpad=20)
    ax.set_ylabel("Q4 想參加天數", fontsize=20, labelpad=20, rotation=0, ha="right")
    ax.set_title(title, fontsize=22, pad=20)

    for i in range(len(q4_q5_order)):
        for j in range(len(q4_q5_order)):
            ax.text(
                j,
                i,
                int(ctab.iloc[i, j]),
                ha="center",
                va="center",
                color="black",
                fontsize=36,
            )

    cbar = plt.colorbar(im, ax=ax)
    cbar.ax.set_ylabel("人數", rotation=0, ha="left", labelpad=15, fontsize=20)

    plt.tight_layout(pad=3.0)
    plt.savefig(filename, dpi=150)
    plt.show()
    return ctab


full_q4_q5 = plot_q4_q5_heatmap(
    clean_data, "全資料：Q4 想參加天數 × Q5 實際參加天數", "q4_q5_heatmap_full.png"
)
balanced_q4_q5 = plot_q4_q5_heatmap(
    balanced_gender_data,
    "性別平衡樣本：Q4 想參加天數 × Q5 實際參加天數",
    "q4_q5_heatmap_balanced.png",
)

# 計算「想參加 > 實際參加」的人數
q4_q5_score_map = {"0天": 1, "1～3天": 2, "4～6天": 3, "7天": 4}

for label, data in [("全資料", clean_data), ("性別平衡樣本", balanced_gender_data)]:
    valid = data[
        data[q4_col].isin(q4_q5_score_map) & data[q5_col].isin(q4_q5_score_map)
    ]
    wants_more = (
        valid[q4_col].map(q4_q5_score_map) > valid[q5_col].map(q4_q5_score_map)
    ).sum()
    print(
        f"{label}：Q4 想參加 > Q5 實際參加：{wants_more} 人 / {len(valid)} 人"
        f"（{wants_more / len(valid) * 100:.1f}%）"
    )

# %%
# Q9 × Q17：成團困難與平台使用意願的 100% 堆疊長條圖
#
# 以 Q9「人數不足次數」為橫軸，觀察不同成團困難程度下 Q17 使用意願的分布。

# %%
q9_col = "過去一個月，您有幾次曾想參加或舉辦活動，卻因人數不足而無法成行？"
q17_col = "若有一個平台能讓您尋找或發布各類實體活動，並協助補足活動所需人數，您的使用意願為何？"
q9_order = ["0次", "1次", "2～3次", "4～5次", "6次以上", "不記得"]
q17_order = ["完全不願意", "不太願意", "普通", "願意", "非常願意"]


def plot_q9_q17_stacked(data, title, filename):
    frame = data.copy()
    frame[q9_col] = pd.Categorical(frame[q9_col], categories=q9_order, ordered=True)
    frame[q17_col] = pd.Categorical(frame[q17_col], categories=q17_order, ordered=True)

    ctab = pd.crosstab(frame[q9_col], frame[q17_col])
    ctab = ctab.reindex(index=q9_order, columns=q17_order, fill_value=0)
    prop = ctab.div(ctab.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(16, 8))
    prop.plot(
        kind="bar",
        stacked=True,
        color=plt.cm.tab10(np.linspace(0, 1, len(q17_order))),
        ax=ax,
        width=0.65,
    )
    ax.set_xticklabels(q9_order, rotation=0, fontsize=20)
    ax.tick_params(axis="y", labelsize=20)
    ax.set_xlabel("Q9 人數不足次數", fontsize=22)
    ax.set_ylabel("比例 (%)", fontsize=22, rotation=0, ha="right", labelpad=25)
    ax.set_title(title, fontsize=24, pad=20)
    ax.legend(
        title="Q17 使用意願",
        bbox_to_anchor=(1.02, 1),
        loc="upper left",
        fontsize=20,
        title_fontsize=20,
    )
    ax.set_ylim(0, 108)

    for i, total in enumerate(ctab.sum(axis=1)):
        ax.text(i, 100 + 2, f"n={total}", ha="center", va="bottom", fontsize=19)

    plt.tight_layout(pad=3.0, rect=[0.12, 0.05, 0.95, 0.95])
    plt.savefig(filename, dpi=150)
    plt.show()
    return ctab, prop


full_q9_q17 = plot_q9_q17_stacked(
    clean_data, "全資料：Q9 人數不足次數 × Q17 平台使用意願", "q9_q17_stacked_full.png"
)
balanced_q9_q17 = plot_q9_q17_stacked(
    balanced_gender_data,
    "性別平衡樣本：Q9 人數不足次數 × Q17 平台使用意願",
    "q9_q17_stacked_balanced.png",
)

for label, (ctab, prop) in [
    ("全資料", full_q9_q17),
    ("性別平衡樣本", balanced_q9_q17),
]:
    print(f"\n{label}：Q9 × Q17 交叉表（人數）")
    print(ctab)
    print(f"\n{label}：Q9 × Q17 列百分比")
    print(prop.round(1))

# %%
# Q10 × Q17：活動困難與平台使用意願的分組橫條圖
#
# 對每個 Q10 實質困難選項，比較「選了此困難」與「沒選此困難」的人
# 在 Q17 表達高意願（願意／非常願意）的比例，觀察哪種困難最能區分
# 高意願使用者。

# %%
q10_col = "您在安排或參與活動時曾遇過哪些問題？（可複選）"
q17_col = "若有一個平台能讓您尋找或發布各類實體活動，並協助補足活動所需人數，您的使用意願為何？"
q17_high = {"願意", "非常願意"}


def plot_q10_q17_grouped(data, title, filename):
    frame = data.copy()

    # 收集實質困難選項，排除「沒有遇到困難」
    options = sorted(
        {
            opt
            for answer in frame[q10_col].dropna()
            for opt in split_options(answer)
            if opt != "沒有遇到困難"
        }
    )

    rows = []
    for option in options:
        selected_mask = frame[q10_col].apply(
            lambda x: option in split_options(x) if pd.notna(x) else False
        )
        selected = frame[selected_mask]
        not_selected = frame[~selected_mask]

        selected_high = selected[q17_col].isin(q17_high).mean() * 100
        not_selected_high = not_selected[q17_col].isin(q17_high).mean() * 100

        rows.append(
            {
                "困難": option,
                "選了此困難": selected_high,
                "沒選此困難": not_selected_high,
                "差異": selected_high - not_selected_high,
                "選了人數": len(selected),
            }
        )

    plot_df = pd.DataFrame(rows).sort_values("選了人數", ascending=True)
    y_labels = [
        "{} (n={})".format(row["困難"], int(row["選了人數"]))
        for _, row in plot_df.iterrows()
    ]

    fig, ax = plt.subplots(figsize=(14, 10))
    y = np.arange(len(plot_df))
    height = 0.35

    bars1 = ax.barh(
        y - height / 2,
        plot_df["選了此困難"],
        height,
        label="選了此困難",
        color="steelblue",
    )
    bars2 = ax.barh(
        y + height / 2,
        plot_df["沒選此困難"],
        height,
        label="沒選此困難",
        color="darkorange",
    )

    ax.set_yticks(y)
    ax.set_yticklabels(y_labels, fontsize=16)
    ax.tick_params(axis="x", labelsize=16)
    ax.set_xlabel("Q17 高意願比例 (%)", fontsize=18)
    ax.set_title(title, fontsize=20, pad=20)
    ax.legend(fontsize=16, loc="lower right")
    ax.set_xlim(0, 110)

    for bar in bars1:
        width = bar.get_width()
        ax.text(
            width + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.1f}%",
            va="center",
            ha="left",
            fontsize=12,
        )
    for bar in bars2:
        width = bar.get_width()
        ax.text(
            width + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.1f}%",
            va="center",
            ha="left",
            fontsize=12,
        )

    plt.tight_layout(pad=3.0)
    plt.savefig(filename, dpi=150)
    plt.show()
    return plot_df


full_q10_q17 = plot_q10_q17_grouped(
    clean_data,
    "全資料：Q10 活動困難 × Q17 平台使用意願",
    "q10_q17_grouped_full.png",
)
balanced_q10_q17 = plot_q10_q17_grouped(
    balanced_gender_data,
    "性別平衡樣本：Q10 活動困難 × Q17 平台使用意願",
    "q10_q17_grouped_balanced.png",
)

for label, result_df in [
    ("全資料", full_q10_q17),
    ("性別平衡樣本", balanced_q10_q17),
]:
    print(f"\n{label}：Q10 困難對 Q17 高意願的區分度")
    print(result_df.sort_values("差異", ascending=False).round(1))
    top_diff = result_df.loc[result_df["差異"].idxmax()]
    print(
        f"最能區分高意願使用者的困難：「{top_diff['困難']}」"
        f"（選了：{top_diff['選了此困難']:.1f}% vs 沒選：{top_diff['沒選此困難']:.1f}%"
        f"，差異 +{top_diff['差異']:.1f}pp，n={int(top_diff['選了人數'])}）"
    )
    reliable = result_df[result_df["選了人數"] >= 10].sort_values("差異", ascending=False)
    if not reliable.empty:
        top_reliable = reliable.iloc[0]
        print(
            f"樣本數 ≥10 中最能區分的困難：「{top_reliable['困難']}」"
            f"（選了：{top_reliable['選了此困難']:.1f}% vs 沒選：{top_reliable['沒選此困難']:.1f}%"
            f"，差異 +{top_reliable['差異']:.1f}pp，n={int(top_reliable['選了人數'])}）"
        )
