import pandas as pd
import numpy as np
from math import log2, floor

data_q2 = {
    "Instance": range(1, 10),
    "A1": ["F", "T", "F", "F", "F", "F", "T", "T", "T"],
    "A2": ["T", "F", "F", "T", "T", "F", "F", "T", "T"],
    "A3": [5, 7, 8, 3, 7, 4, 5, 6, 1],
    "Target class": ["-", "+", "-", "-", "-", "+", "-", "+", "+"],
}
df_q2 = pd.DataFrame(data_q2)
print("\n=== Question 2 DataFrame ===")
display(df_q2)


# %%
# Entropy
def entropy(y):
    probabilities = y.value_counts(normalize=True)
    return -sum(p * log2(p) for p in probabilities if p > 0)


# Information Gain
def information_gain(df, feature, target="Target class", threshold=None):
    parent_entropy = entropy(df[target])

    if threshold is None:
        groups = [group[target] for _, group in df.groupby(feature)]
    else:
        groups = [
            df[df[feature] <= threshold][target],
            df[df[feature] > threshold][target],
        ]

    weighted_entropy = sum(
        len(group) / len(df) * entropy(group) for group in groups if len(group) > 0
    )

    return parent_entropy - weighted_entropy


# Split Information
def split_info(df, feature):
    probabilities = df[feature].value_counts(normalize=True)
    return -sum(p * log2(p) for p in probabilities if p > 0)


# Gain Ratio
def gain_ratio(df, feature):
    ig = information_gain(df, feature)
    si = split_info(df, feature)
    return ig / si if si > 0 else 0


# 無條件捨去至小數點後三位
def truncate3(value):
    return floor(value * 1000) / 1000


# (a) Entropy
print("=== (a) Entropy ===")
base_entropy = entropy(df_q2["Target class"])
print(f"Entropy(S) = {base_entropy:.6f}")


# (b) Information Gain
print("\n=== (b) Information Gain ===")

results = []

for feature in ["A1", "A2"]:
    ig = information_gain(df_q2, feature)
    results.append((feature, None, ig))

# A3 是數值型，尋找最佳二元切分點
values = sorted(df_q2["A3"].unique())

thresholds = [(values[i] + values[i + 1]) / 2 for i in range(len(values) - 1)]

for threshold in thresholds:
    ig = information_gain(df_q2, "A3", threshold=threshold)
    results.append(("A3", threshold, ig))

ig_df = pd.DataFrame(results, columns=["Feature", "Threshold", "Information Gain"])

display(ig_df)

best_split = ig_df.loc[ig_df["Information Gain"].idxmax()]

print(f"Best Split: {best_split['Feature']}")
print(f"Information Gain = {best_split['Information Gain']:.6f}")

if pd.notna(best_split["Threshold"]):
    print(f"Threshold = {best_split['Threshold']}")


# (c) Gain Ratio
print("\n=== (c) Gain Ratio ===")

gr_results = []

for feature in ["A1", "A2"]:
    ig = information_gain(df_q2, feature)
    si = split_info(df_q2, feature)
    gr = gain_ratio(df_q2, feature)

    gr_results.append(
        {
            "Feature": feature,
            "Information Gain": truncate3(ig),
            "Split Information": truncate3(si),
            "Gain Ratio": truncate3(gr),
        }
    )

gr_df = pd.DataFrame(gr_results)

display(gr_df)

best_feature = gr_df.loc[gr_df["Gain Ratio"].idxmax(), "Feature"]

print(f"Best Feature by Gain Ratio: {best_feature}")
