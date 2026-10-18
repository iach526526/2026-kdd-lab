# %% 1D
# import 必要的套件
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
# import seaborn as sns


# %%
# 顯示全部資料
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)
# %%
# 讀資料集
MAIN_PATH = "./bank-additional/"
# bank.csv 是10%抽樣，bank-full 是全部資料
bank_data = pd.read_csv(MAIN_PATH + "bank-additional.csv", sep=";")
term_deposits = bank_data.copy()
bank_data.head()
bank_data
# %% 2D
# w5 sklearn 處理
from sklearn import preprocessing as pp

# 只選取數值型欄位
numeric_bank_data = term_deposits.select_dtypes(include=["number"])
numeric_bank_data.head()
numeric_bank_data
# numeric_bank_data= numeric_bank_data.head().copy()
# %% 只要文字型的欄位
des_bank_data = term_deposits.select_dtypes(include=["str"])
des_bank_data.head()
des_bank_data = des_bank_data.head().copy()
# %% 3D
# 做直行（相同屬性）做 z 分佈正歸化
# duration 屬性代表上次電訪的時間長度，單位秒）
duration_z = pp.scale(numeric_bank_data[["duration"]])

# 讓 duration_z 是輸出二維（n*1)
duration_z

# %% 4D
# 做正歸化，但這個銀行資料不像 Iris 同一橫列是同一朵花的比例，
# 因此選擇對直列做正歸化
pp.normalize(numeric_bank_data, axis=0)
# %% 5D
# 設定門檻 threshold ，高於設定為 1
pp.binarize(duration_z, threshold=0.7)

# %%
# 把 housing 這個屬性（yes,no）換成 0 和 1
lable_en = pp.LabelEncoder()
des_bank_data
lable_en.fit(des_bank_data["housing"])
# 印出存在欄位中不重複的值集合
print(lable_en.classes_)
print(lable_en.transform(des_bank_data["housing"]))


# %% missing value
# 這個資料集其實沒有缺失資料，但我注意到 housing 有一個人的欄位是 unknow
# 所以來試試把它預設當成沒有房子
def replace_unknow(df, attr: str):
    df = df.copy()
    df[attr] = df[attr].replace("unknown", "no")
    return df


known_all = pp.FunctionTransformer(replace_unknow, kw_args={"attr": "housing"})
des_bank_data_no_unknow = known_all.transform(des_bank_data)
des_bank_data_no_unknow
des_bank_data


# %% 裝箱
# 看年齡分佈
k = 5
bank_data.head()
sl_cut = pd.cut(bank_data["age"], k, labels=range(k))
sl_cut.hist()
plt.show()

# %% 另一種年齡分布的寫法
# 這樣寫可以保留年齡而不是單純分五組（x 軸和函式庫的差別）
import matplotlib.pyplot as plt

bank_data["age"].hist(bins=5, edgecolor="black")
plt.xlabel("Age")
plt.ylabel("Frequency")
plt.show()

# %%
s1_cut = pd.cut(bank_data["age"], bins=5)

s1_cut.value_counts().sort_index().plot.bar()

plt.xlabel("Age Range")
plt.ylabel("Frequency")
plt.xticks(rotation=45)
plt.show()


# %% w6 PCA

from sklearn import feature_selection as fs

skb = fs.SelectKBest(fs.f_classif, k=3)
numeric_bank_data = numeric_bank_data.head().copy()
predict_res = bank_data["y"].head().copy()
skb.fit(numeric_bank_data, bank_data["y"])
skb.pvalues_
