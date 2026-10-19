# %% 1. 匯入資料
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn import feature_selection as fs
from sklearn.manifold import TSNE
from sklearn import preprocessing as pp


pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

MAIN_PATH = "./bank-additional/"
DATA_FILE = "bank-additional.csv"
DEMO_SIZE = 100
RANDOM_STATE = 42

bank_data = pd.read_csv(MAIN_PATH + DATA_FILE, sep=";")

# %% 2. 拆分數值型與文字型資料
# 三個主要 DataFrame：完整資料、數值欄位、文字欄位。
numeric_bank_data = bank_data.select_dtypes(include=["number"]).copy()
text_bank_data = bank_data.select_dtypes(
    include=["object", "string", "category"]
).copy()

bank_data.head()
bank_data.info()
numeric_bank_data.info()
numeric_bank_data.head()
text_bank_data.head()

# %% 3. 建立 demo 資料
# 先從完整資料抽樣，再從同一批資料拆分，確保三個 demo DataFrame 的列彼此對齊。
demo_bank_data = bank_data.sample(
    n=min(DEMO_SIZE, len(bank_data)),
    random_state=RANDOM_STATE,
).copy()
demo_numeric_bank_data = demo_bank_data.select_dtypes(include=["number"]).copy()
demo_text_bank_data = demo_bank_data.select_dtypes(
    include=["object", "string", "category"]
).copy()

# %% 4. 標準化數值資料
# StandardScaler 對每個欄位做 z-score： (x - 平均值) / 標準差。
# 保留 DataFrame 的欄名與索引，後續可以直接和原資料對照。
numeric_scaler = pp.StandardScaler()

numeric_bank_data_standardized = pd.DataFrame(
    numeric_scaler.fit_transform(numeric_bank_data),
    columns=numeric_bank_data.columns,
    index=numeric_bank_data.index,
)

# demo 使用完整資料的 scaler，避免 demo 與完整資料使用不同的標準。
demo_numeric_bank_data_standardized = pd.DataFrame(
    numeric_scaler.transform(demo_numeric_bank_data),
    columns=demo_numeric_bank_data.columns,
    index=demo_numeric_bank_data.index,
)

numeric_bank_data_standardized.head()
demo_numeric_bank_data_standardized.head()

# %% 5. 其他 preprocessing 操作
# 對 duration 欄位做 z-score 標準化，輸出為二維陣列（n x 1）。
duration_z = pp.scale(numeric_bank_data[["duration"]])
duration_z

# 對每一列做向量正規化（normalization）。
numeric_bank_data_normalized = pp.normalize(numeric_bank_data, axis=1)

# 將 duration 的 z-score 二值化。
duration_binary = pp.binarize(duration_z, threshold=0.7)

# %% 6. 類別欄位編碼與 unknown 處理
label_encoder = pp.LabelEncoder()
label_encoder.fit(text_bank_data["housing"])
print(label_encoder.classes_)
housing_encoded = label_encoder.transform(text_bank_data["housing"])


def replace_unknown(df, attr: str):
    """將指定欄位的 unknown 視為 no。"""
    result = df.copy()
    result[attr] = result[attr].replace("unknown", "no")
    return result


unknown_transformer = pp.FunctionTransformer(
    replace_unknown,
    kw_args={"attr": "housing"},
)
text_bank_data_without_unknown = unknown_transformer.transform(text_bank_data)

# %% 7. 年齡裝箱
k = 5
age_bins = pd.cut(bank_data["age"], k, labels=range(k))
age_bins.hist()
plt.show()

bank_data["age"].hist(bins=5, edgecolor="black")
plt.xlabel("Age")
plt.ylabel("Frequency")
plt.show()

age_ranges = pd.cut(bank_data["age"], bins=5)
age_ranges.value_counts().sort_index().plot.bar()
plt.xlabel("Age Range")
plt.ylabel("Frequency")
plt.xticks(rotation=45)
plt.show()

# %% 8. 特徵選擇
# 原本有 10 個屬性，刪到只剩 9 個屬性
selector = fs.SelectKBest(fs.f_classif, k=9)
selector.fit(numeric_bank_data, bank_data["y"])
feature_pvalues = pd.Series(
    selector.pvalues_,
    index=numeric_bank_data.columns,
    name="p_value",
)
feature_pvalues

selected_features = selector.get_feature_names_out(numeric_bank_data.columns)
removed_features = [
    column for column in numeric_bank_data.columns if column not in selected_features
]
print("刪除的屬性：", removed_features)

# %% 9. t-SNE


print("銀行資料形狀：", numeric_bank_data.shape)
print("選取的特徵：", selected_features)
print("t-SNE 輸入形狀：", demo_selected_numeric.shape)
print("是否有缺失值：", demo_selected_numeric.isna().sum().sum())
print("y 類別分布：")
print(bank_data.loc[demo_selected_numeric.index, "y"].value_counts())

# %%
# 使用標準化後且通過特徵選擇的 demo 資料降到二維，方便觀察 y 的分群情形。
demo_selected_numeric = demo_numeric_bank_data_standardized[selected_features]
tsne = TSNE(
    n_components=2,
    perplexity=30,
    init="pca",
    learning_rate="auto",
    random_state=RANDOM_STATE,
)
demo_tsne_values = tsne.fit_transform(demo_selected_numeric)
demo_tsne = pd.DataFrame(
    demo_tsne_values,
    columns=["tsne_1", "tsne_2"],
    index=demo_selected_numeric.index,
)
demo_tsne["y"] = bank_data.loc[demo_tsne.index, "y"]

plt.figure(figsize=(8, 6))
for label, group in demo_tsne.groupby("y"):
    plt.scatter(
        group["tsne_1"],
        group["tsne_2"],
        label=str(label),
        alpha=0.7,
    )
plt.xlabel("t-SNE 1")
plt.ylabel("t-SNE 2")
plt.title("t-SNE of selected numeric features")
plt.legend(title="y")
plt.show()
# 其實顯著性都很高也可以不刪除


# %%
