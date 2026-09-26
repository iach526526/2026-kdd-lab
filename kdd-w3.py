#%% 1D
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

#%% 2D
# 複製 PDF 讓 AI 產生出來的 List 格式
data = [
    [1, 170, "Baseball"],
    [2, 173, "Soccer"],
    [3, 160, "Baseball"],
    [4, 172, "Basketball"],
    [5, 167, "Soccer"],
    [6, 179, "Baseball"],
    [7, 175, "Basketball"],
    [8, 168, "Baseball"],
    [9, 183, "Soccer"],
    [10, 165, "Basketball"],
    [11, 178, "Tennis"],
    [12, 156, "Soccer"],
    [13, 162, "Basketball"],
    [14, 180, "Tennis"],
    [15, 167, "Baseball"],
    [16, 187, "Tennis"],
    [17, 163, "Basketball"],
    [18, 165, "Soccer"],
    [19, 188, "Basketball"],
    [20, 169, "Soccer"],
    [21, 170, "Basketball"],
]

df = pd.DataFrame(data, columns=["ID", "Height", "Sport"])
df
#%% 3D
# draw a grapth
fig = plt.figure()
ax = fig.add_subplot(1,2,1) 
# ax: 直方圖
ax.hist(df["Height"], bins=5,rwidth=0.85)
ax.set_xlabel("Height")
ax.set_ylabel("Frequency")
#ax.bar(df["Height"], df["Sport"])

ax2=fig.add_subplot(1,2,2)
df["Sport"].value_counts().plot(kind="bar")
plt.show()
#ax2 長條圖

plt.show()

#%% 4D
#畫散佈圖
X=[1,2,3,4,5,3,4,4,8,5] 
Y=[5,20,7,7,10,6,7,10,8,3]
distribute_points = pd.DataFrame({
    "X":X,
    "Y":Y,
})
distribute_points
fig, ax = plt.subplots()
ax.scatter(distribute_points["X"],distribute_points["Y"])
fig.show()

#%% 5D
# 第三題計算相關矩陣
# see: https://matplotlib.org/stable/gallery/images_contours_and_fields/image_annotated_heatmap.html
stock_income = pd.DataFrame({
    "A": [2.1, -0.5, 3.2, 1.8, -1.2, 1.5],
    "B": [1.5, -0.8, 2.7, 1.3, -0.5, 1.8],
    "C": [0.8, 1.2, -1.0, 0.5, 1.0, -0.8]
}, index=[
    "DAY1",
    "DAY2",
    "DAY3",
    "DAY4",
    "DAY5",
    "DAY6"
])
stock_income
corr = stock_income.corr()
corr
fig=plt.figure()
ax=fig.add_subplot(1,1,1)
im = ax.imshow(corr)
cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Correlation Coefficient")
ax.set_xticks(range(len(corr.columns)))
ax.set_yticks(range(len(corr.columns)))

ax.set_xticklabels(corr.columns)
ax.set_yticklabels(corr.columns)

# 在每個格子寫上相關係數
for i in range(len(corr.columns)):
    for j in range(len(corr.columns)):
        ax.text(
            j, i,
            f"{corr.iloc[i, j]:.2f}",
            ha="center",
            va="center"
        )
plt.show()
#%% 6D
#課堂練習
test=[12, 19, 25, 35, 40, 21, 29, 30, 15]
fig = plt.figure()
# box plot: Q1,MID,Q3,IQR
Q1 = np.percentile(test,25)
MID = np.percentile(test,50)
Q3 = np.percentile(test,75)
IQR=Q3-Q1
ax1=fig.add_subplot(1,2,1)
ax1.boxplot(test)
ax1.annotate(
    f"Q1 = {Q1:.2f}",
    xy=(1, Q1),               
    xytext=(30, Q1),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"},
    va="center"
)
ax1.annotate(
    f"MID = {MID:.2f}",
    xy=(1, MID),               
    xytext=(30, MID),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"},
    va="center"
)

ax1.annotate(
    f"Q3= {Q3:.2f}",
    xy=(1, Q3),               
    xytext=(30, Q3),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"},
    va="center"
)
# max interval (Q3+1.5*IQR)
# min interval (Q3-1.5*IQR)
Outlier = [4, 8, 12, 50, 18, 22, 100, 28, -25]
Q1 = np.percentile(Outlier,25)
MID = np.percentile(Outlier,50)
Q3 = np.percentile(Outlier,75)
IQR = Q3-Q1
upper = Q3 + 1.5*IQR
lower = Q3 - 1.5*IQR
print("Maximum range =", upper)
print("Minimum range =", lower)
ax2=fig.add_subplot(1,2,2)
ax2.annotate(
    f"Q1 = {Q1:.2f}",
    xy=(1, Q1),               
    xytext=(30, Q1),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"},
    va="center"
)
ax2.annotate(
    f"MID = {MID:.2f}",
    xy=(1, MID),               
    xytext=(30, MID),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"},
    va="center"
)

ax2.annotate(
    f"Q3= {Q3:.2f}",
    xy=(1, Q3),               
    xytext=(30, Q3),
    textcoords="offset points",
    arrowprops={"arrowstyle": "->"},
    va="center"
)
ax2.boxplot(Outlier,showfliers=True)
fig.show()
