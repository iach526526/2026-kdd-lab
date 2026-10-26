from sklearn import tree, model_selection, metrics, preprocessing
import matplotlib.pyplot as plt

# X：輸入特徵（不包含 Customer ID 和 Class）
X = df.drop(columns=["Customer ID", "Class"])

# 對 X 的每個欄位進行 Label Encoding
le = preprocessing.LabelEncoder()

for col in X.columns:
    X[col] = le.fit_transform(X[col])

X
# Y：預測目標
y = df["Class"]

# 分割訓練與測試資料
x_train, x_test, y_train, y_test = model_selection.train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 建立 Decision Tree，使用 Gini Index
dtc = tree.DecisionTreeClassifier(criterion="gini", random_state=42)

# 訓練模型
dtc.fit(x_train, y_train)

# 預測
y_pred = dtc.predict(x_test)

print("預測結果：", y_pred)
print("正確答案：", y_test.values)
print("Accuracy：", metrics.accuracy_score(y_test, y_pred))

# 畫出決策樹
plt.figure(figsize=(14, 8))
tree.plot_tree(
    dtc, feature_names=X.columns, class_names=dtc.classes_, filled=True, rounded=True
)
plt.show()
metrics.confusion_matrix(y_true=y_test, y_pred=y_pred)
