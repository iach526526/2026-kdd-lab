# %% [markdown]
# # 問卷資料前處理
# # 目前只在記憶體中建立與整理 DataFrame；不輸出檔案或繪圖。

# %%
import pandas as pd

from preprocessing import (
    build_multi_select_long,
    clean_basic,
    create_balanced_gender_sample,
    encode_data,
    load_data,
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

plt.rcParams["font.sans-serif"] = ["Arial Unicode MS", "PingFang TC", "Heiti TC", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

q13_col = "如果有隨機的陌生同性和您同行，您的接受度為？"
q17_col = "若有一個平台能讓您尋找或發布各類實體活動，並協助補足活動所需人數，您的使用意願為何？"

q13_order = ["非常不願意", "不願意", "普通", "願意", "非常願意"]
q17_order = ["完全不願意", "不太願意", "普通", "願意", "非常願意"]

# 從 category_codebook 建立 encoded code -> 正確有序分數 的映射
q13_codebook = category_codebook[category_codebook["field"] == q13_col].set_index("code")["text"]
q17_codebook = category_codebook[category_codebook["field"] == q17_col].set_index("code")["text"]

q13_score_map = {
    code: q13_order.index(text) + 1 for code, text in q13_codebook.items()
}
q17_score_map = {
    code: q17_order.index(text) + 1 for code, text in q17_codebook.items()
}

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

bubble_data = (
    plot_frame.groupby(["q13_score", "q17_score"], as_index=False)
    .agg(n=("respondent_id", "count"), avg_concern=("concern_count", "mean"))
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
