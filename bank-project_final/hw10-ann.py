# %% 1. 匯入套件與設定
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    RocCurveDisplay,
    accuracy_score,
    average_precision_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "bank-additional" / "bank-additional-full.csv"
OUTPUT_DIR = BASE_DIR / "ann_results"
RANDOM_STATE = 42
TEST_SIZE = 0.2

# %% 2. 讀取完整資料、分離特徵與預測目標
df = pd.read_csv(DATA_FILE, sep=";")
if not df["y"].isin(["no", "yes"]).all():
    raise ValueError("目標欄位 y 必須只有 no / yes，且不可缺值。")

# duration 在通話結束後才知道，不能拿來預測是否申購。
X = df.drop(columns=["y", "duration"])
y = df["y"].map({"no": 0, "yes": 1})
print(f"資料筆數：{len(df):,}；輸入特徵：{X.shape[1]} 個（編碼前）")
print("目標分布：\n", df["y"].value_counts())

# %% 3. 先分割再學習前處理，避免測試集資訊洩漏
# ponytail: 作業採分層隨機切分；正式預測未來活動時改用時間切分驗證。
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
)
numeric_cols = X.select_dtypes(include="number").columns.tolist()
categorical_cols = X.select_dtypes(include=["object", "string"]).columns.tolist()

# MinMax 將訓練集數值縮放至 0～1，並不是轉成百分比。
# unknown 保留為獨立類別；測試集若出現新類別，不會導致程式中斷。
preprocessor = ColumnTransformer(
    [
        ("numeric", MinMaxScaler(), numeric_cols),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            categorical_cols,
        ),
    ]
)

# mlp = MLPClassifier(
#    hidden_layer_sizes=(32, 16),
#    activation="relu",
#    solver="adam",
#    max_iter=200,
#    early_stopping=True,
#    validation_fraction=0.15,
#    n_iter_no_change=15,
#    random_state=RANDOM_STATE,
# )
mlp = MLPClassifier()
model = Pipeline([("preprocessor", preprocessor), ("ann", mlp)])
model.fit(X_train, y_train)
print(f"\n訓練集：{len(X_train):,}；測試集：{len(X_test):,}")
print(f"編碼後輸入維度：{mlp.n_features_in_}；訓練迭代次數：{mlp.n_iter_}")
print("Early stopping 使用訓練資料內部驗證集的 accuracy。")

# %% 5. 預測與評估（預設申購機率 >= 0.5 判為 yes）
# mlp.score 回傳 accuracy；直接使用 mlp 時，須先套用已訓練的前處理。
# 也可用 model.score(X_test, y_test)，Pipeline 會自動完成前處理。
print(
    f"\nmlp.score 訓練集準確率：{mlp.score(preprocessor.transform(X_train), y_train):.4f}"
)
print(
    f"mlp.score 測試集準確率：{mlp.score(preprocessor.transform(X_test), y_test):.4f}"
)
y_train_prob = model.predict_proba(X_train)[:, 1]
y_test_prob = model.predict_proba(X_test)[:, 1]
y_test_pred = model.predict(X_test)

scores = []
for name, actual, probability in [
    ("ANN train", y_train, y_train_prob),
    ("ANN test", y_test, y_test_prob),
    ("Always no test", y_test, np.zeros(len(y_test))),
]:
    predicted = (probability >= 0.5).astype(int)
    scores.append(
        {
            "dataset": name,
            "accuracy": accuracy_score(actual, predicted),
            "precision": precision_score(actual, predicted, zero_division=0),
            "recall": recall_score(actual, predicted, zero_division=0),
            "f1": f1_score(actual, predicted, zero_division=0),
            "roc_auc": roc_auc_score(actual, probability),
            "average_precision": average_precision_score(actual, probability),
        }
    )
metrics = pd.DataFrame(scores).set_index("dataset")
print("\n評估結果（precision / recall / F1 以 yes 為正類）：")
print(metrics.round(4).to_string())
report = classification_report(
    y_test,
    y_test_pred,
    labels=[0, 1],
    target_names=["no", "yes"],
    digits=4,
    zero_division=0,
)
print("\n測試集分類報告：\n", report)

# 最小可執行檢查：分割不重疊、無目標洩漏、預測機率與類別一致。
assert X_train.index.intersection(X_test.index).empty
assert len(X_train) + len(X_test) == len(df)
assert "y" not in X.columns and "duration" not in X.columns
assert (
    np.isfinite(y_test_prob).all() and ((0 <= y_test_prob) & (y_test_prob <= 1)).all()
)
assert np.array_equal(y_test_pred, (y_test_prob >= 0.5).astype(int))

# %% 6. 匯出測試集預測，保留原始欄位與列索引，方便核對
OUTPUT_DIR.mkdir(exist_ok=True)
predictions = X_test.copy()
predictions["actual_y"] = y_test.map({0: "no", 1: "yes"})
predictions["predicted_y"] = np.where(y_test_pred == 1, "yes", "no")
predictions["probability_yes"] = y_test_prob
predictions.sort_index().to_csv(
    OUTPUT_DIR / "test_predictions.csv",
    index_label="source_index",
    encoding="utf-8-sig",
)
metrics.to_csv(OUTPUT_DIR / "metrics.csv", encoding="utf-8-sig")
(OUTPUT_DIR / "classification_report.txt").write_text(report, encoding="utf-8")

# %% 7. 繪製訓練損失、混淆矩陣與 ROC 曲線
fig, axes = plt.subplots(1, 3, figsize=(17, 5))
axes[0].plot(range(1, len(mlp.loss_curve_) + 1), mlp.loss_curve_)
axes[0].set(title="ANN Training Loss", xlabel="Epoch", ylabel="Log Loss")
axes[0].grid(alpha=0.3)
ConfusionMatrixDisplay.from_predictions(
    y_test,
    y_test_pred,
    labels=[0, 1],
    display_labels=["no", "yes"],
    cmap="Blues",
    colorbar=False,
    ax=axes[1],
)
axes[1].set_title("Test Confusion Matrix (threshold=0.5)")
RocCurveDisplay.from_predictions(y_test, y_test_prob, name="ANN", ax=axes[2])
axes[2].plot([0, 1], [0, 1], "k--", label="Random (AUC=0.5)")
axes[2].set_title("Test ROC Curve")
axes[2].legend(loc="lower right")
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "ann_evaluation.png", dpi=180)
plt.close(fig)
print(f"\n結果已儲存至：{OUTPUT_DIR}")
