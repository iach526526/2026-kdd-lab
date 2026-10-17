
#%%
x = np.arange(10)
# https://people.duke.edu/~ccc14/sta-663/Optimization_Bakeoff.html#distance-between-scalars
x
# array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
x[:, np.newaxis].shape
x[:, np.newaxis]
x[:, None].shape  #新增維度
x[:, None]
x.shape

x[:, None] - x

b = np.array([[1, 2, 3, 4, 5, 6]])
c = np.array([1, 2, 3, 4, 5, 6]) # 一維陣列六個元素
b.shape
c.shape
#%%
# 歐基理德距離速解，一樣新增維度 bordcast
x = np.arange(10).reshape(5,2)
x
delta = x[:, None, :] - x

delta
# summ =-1 相當於 axis =2 即第二個維度（總共有三個）
pdist = np.sqrt((delta**2).sum(-1))
#%% 來做第二提

pdist
#%%

#%%
data = [
    ["id", "性別", "科別", "癌症級數", "是否手術"],
    ["01", "男", "小兒血液腫瘤科", 1, "否"],
    ["02", "女", "胸腔外科", 3, "是"],
    ["03", "男", "泌尿料", 3, "否"],
    ["04", "男", "胸腔外科", 2, "否"],
    ["05", "女", "小兒血液腫瘤科", 1, "是"],
    ["06", "女", "胸腔外科", 2, "否"],
    ["07", "男", "小兒血液腫瘤科", 1, "是"],
]
import numpy as np
import pandas as pd

# 從第一個 row 開始，因為第零筆是屬性
df = pd.DataFrame(data[1:], columns=data[0])
df = df.set_index("id")

X = df.to_numpy()
X

# X[:, None, :].shape     # (3, 1, 4)     → (n, 1, d)
# X[None, :, :].shape     # (1, 3, 4)     → (1, n, d)
# none 是新插入的維度
dist = (X[:, None, :] != X[None, :, :]).sum(axis=2)
# 變成  (7, 7)  表格

dist_df = pd.DataFrame(
    dist,
    index=df.index,
    columns=df.index
)

print(dist_df)

#%%
from math import log
# 找出冗餘維度，可以拿資訊量是 0 或 1 的就是

def infor_mea(column):
    # 計算每個類別的機率
    probabilities = column.value_counts(normalize=True)

    entropy = 0

    for p in probabilities:
        if p == 0 or p == 1:
            continue

        entropy -= p * log(p, 2)

    return entropy
entropy = df.apply(infor_mea)

print(entropy)

