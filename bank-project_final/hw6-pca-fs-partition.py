# %% 1. 匯入資料
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn import feature_selection as fs
from sklearn import preprocessing as pp


pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

MAIN_PATH = "./bank-additional/"
DATA_FILE = "bank-additional.csv"
DEMO_SIZE = 100
RANDOM_STATE = 42

bank_data = pd.read_csv(MAIN_PATH + DATA_FILE, sep=";")  # %%

# %%


# %%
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


demo_bank_data.shape
demo_numeric_bank_data.shape
demo_text_bank_data.shape

# %%
# %% 9. 資料分割 (Data Partition)
# 先分割再 fit 標準化、PCA、特徵選取，避免測試集資料洩漏。
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier

OUTPUT_DIR = Path("./preprocessing_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
X = numeric_bank_data.copy()
y = bank_data["y"].copy()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=100, stratify=y
)
print(f"訓練集：{X_train.shape}；測試集：{X_test.shape}")

# %% 10. 標準化、PCA (n_components=2) 與視覺化
train_scaler = pp.StandardScaler()
X_train_standardized = pd.DataFrame(
    train_scaler.fit_transform(X_train), columns=X.columns, index=X_train.index
)
X_test_standardized = pd.DataFrame(
    train_scaler.transform(X_test), columns=X.columns, index=X_test.index
)

pca = PCA(n_components=2)
X_train_pca = pd.DataFrame(
    pca.fit_transform(X_train_standardized), columns=["pc1", "pc2"], index=X_train.index
)
X_test_pca = pd.DataFrame(
    pca.transform(X_test_standardized), columns=["pc1", "pc2"], index=X_test.index
)
pca_train_with_target = X_train_pca.assign(y=y_train)
print("PCA 各主成分解釋變異比例：", pca.explained_variance_ratio_)
print("PCA 累積解釋變異比例：", pca.explained_variance_ratio_.sum())

fig, ax = plt.subplots(figsize=(8, 6))
for category in sorted(y_train.unique()):
    group = pca_train_with_target[pca_train_with_target["y"] == category]
    ax.scatter(group["pc1"], group["pc2"], s=25, alpha=0.6, label=str(category))
ax.set(xlabel="pc1", ylabel="pc2", title="Bank Marketing PCA (Training Set)")
ax.legend(title="y")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "pca_visualization.png", dpi=160)
plt.show()

# %% 11. 兩種特徵選取方法（分別示範）
# ANOVA：依照 PDF 的 k=2，挑出兩個數值特徵。
selector_pdf = fs.SelectKBest(score_func=fs.f_classif, k=2)
X_train_anova = pd.DataFrame(
    selector_pdf.fit_transform(X_train, y_train),
    columns=selector_pdf.get_feature_names_out(X.columns),
    index=X_train.index,
)
X_test_anova = pd.DataFrame(
    selector_pdf.transform(X_test), columns=X_train_anova.columns, index=X_test.index
)
anova_results = pd.DataFrame(
    {
        "feature": X.columns,
        "F_score": selector_pdf.scores_,
        "p_value": selector_pdf.pvalues_,
        "selected": selector_pdf.get_support(),
    }
).sort_values("F_score", ascending=False)
print("ANOVA 選取欄位：", X_train_anova.columns.tolist())
print(anova_results.to_string(index=False))

# SelectFromModel
forest_selector = fs.SelectFromModel(
    RandomForestClassifier(n_estimators=1000, random_state=100, n_jobs=-1),
    threshold=0.03,
)
forest_selector.fit(X_train, y_train)
forest_columns = X.columns[forest_selector.get_support()].tolist()
X_train_forest = pd.DataFrame(
    forest_selector.transform(X_train), columns=forest_columns, index=X_train.index
)
X_test_forest = pd.DataFrame(
    forest_selector.transform(X_test), columns=forest_columns, index=X_test.index
)
forest_importances = pd.DataFrame(
    {
        "feature": X.columns,
        "importance": forest_selector.estimator_.feature_importances_,
        "selected": forest_selector.get_support(),
    }
).sort_values("importance", ascending=False)
print("SelectFromModel 選取欄位：", forest_columns)
print(forest_importances.to_string(index=False))


# %% 12. 匯出結果（各方法互相獨立，保留原始 y 標籤）
def export_xy(train_features, test_features, prefix):
    train_features.assign(y=y_train).to_csv(
        OUTPUT_DIR / f"{prefix}_train.csv", index=False, encoding="utf-8-sig"
    )
    test_features.assign(y=y_test).to_csv(
        OUTPUT_DIR / f"{prefix}_test.csv", index=False, encoding="utf-8-sig"
    )


export_xy(X_train_standardized, X_test_standardized, "standardized")
export_xy(X_train_pca, X_test_pca, "pca")
export_xy(X_train_anova, X_test_anova, "anova")
export_xy(X_train_forest, X_test_forest, "selectfrommodel")
anova_results.to_csv(OUTPUT_DIR / "anova_scores.csv", index=False, encoding="utf-8-sig")
forest_importances.to_csv(
    OUTPUT_DIR / "forest_importances.csv", index=False, encoding="utf-8-sig"
)
print(f"處理完成，結果存放位置：{OUTPUT_DIR.resolve()}")

# %%
print("PC1 解釋變異比例:", pca.explained_variance_ratio_[0])
print("PC2 解釋變異比例:", pca.explained_variance_ratio_[1])
print("前兩個主成分累積解釋變異比例:", pca.explained_variance_ratio_.sum())
