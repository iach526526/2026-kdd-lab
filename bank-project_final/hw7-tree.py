import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder, LabelEncoder
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
import matplotlib.pyplot as plt

# 1. 讀取資料
MAIN_PATH = "./bank-additional/"
DATA_FILE = "bank-additional-full.csv"  # 完整資料集
RANDOM_STATE = 42
MAX_DEPTH = 2  # 調整決策樹層數，最後發現兩層就很足夠
# %%
bank_data = pd.read_csv(MAIN_PATH + DATA_FILE, sep=";")
bank_data.head()
# %%
# 2. 前處理：把文字型欄位編碼成整數
X = bank_data.drop(columns=["y"]).copy()
y = bank_data["y"].copy()
# 目標變數 yes/no -> 1/0
y_encoded = LabelEncoder().fit_transform(y)
# 類別特徵（如 job='blue-collar'）轉成整數編碼
categorical_cols = X.select_dtypes(include=["object", "string"]).columns
encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
X[categorical_cols] = encoder.fit_transform(X[categorical_cols])

# 印出類別編碼對照表，方便解讀決策樹節點
print("\n類別特徵編碼對照：")
for col, cats in zip(categorical_cols, encoder.categories_):
    print(f"  {col}: {dict(enumerate(cats))}")


# %%
# 3. 資料分割
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=RANDOM_STATE, stratify=y_encoded
)
# %%
# 4. 訓練決策樹
clf = DecisionTreeClassifier(random_state=RANDOM_STATE, max_depth=MAX_DEPTH)
clf.fit(X_train, y_train)

# %%
# 5. 測試集評估
y_train_pred = clf.predict(X_train)
y_test_pred = clf.predict(X_test)

print(f"訓練集準確度：{accuracy_score(y_train, y_train_pred):.4f}")
print(f"測試集準確度：{accuracy_score(y_test, y_test_pred):.4f}")

print("\nClassification Report（測試集）：")
print(classification_report(y_test, y_test_pred, target_names=["no", "yes"]))
print("\nConfusion Matrix（測試集）：")
print(confusion_matrix(y_test, y_test_pred))

# ROC-AUC（用 predict_proba 的正向機率）
print(f"\nROC-AUC（訓練集）：{roc_auc_score(y_train, clf.predict_proba(X_train)[:, 1]):.4f}")
print(f"ROC-AUC（測試集）：{roc_auc_score(y_test, clf.predict_proba(X_test)[:, 1]):.4f}")

# %%
# 特徵重要性
importances = pd.Series(clf.feature_importances_, index=X.columns).sort_values(
    ascending=False
)
print("\n特徵重要性：")
print(importances)

# %%
# 完整文字規則存成檔案（最清楚，可放大看）
rules = export_text(clf, feature_names=list(X.columns), show_weights=True)
with open(f"decision_tree_rules_depth{MAX_DEPTH}.txt", "w", encoding="utf-8") as f:
    f.write(rules)
print(f"\n完整決策樹規則已儲存到 decision_tree_rules_depth{MAX_DEPTH}.txt")

# %%
plt.figure(figsize=(30, 12))
plot_tree(
    clf,
    feature_names=X.columns,
    class_names=["no", "yes"],
    filled=True,
    rounded=True,
    fontsize=20,
    max_depth=MAX_DEPTH,
)
plt.title(f"Decision Tree for Bank Marketing (Depth = {MAX_DEPTH})", fontsize=24)
plt.tight_layout()
plt.savefig(f"decision_tree_depth{MAX_DEPTH}.png", dpi=200)
plt.show()
