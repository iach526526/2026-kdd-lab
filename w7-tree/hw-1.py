# %%

import pandas as pd

data = {
    "Customer ID": list(range(1, 21)),
    "Customer Type": [
        "Returning",
        "Returning",
        "Returning",
        "Returning",
        "Returning",
        "Returning",
        "New",
        "New",
        "New",
        "New",
        "Returning",
        "Returning",
        "Returning",
        "Returning",
        "New",
        "New",
        "New",
        "New",
        "New",
        "New",
    ],
    "Product Category": [
        "Electronics",
        "Clothing",
        "Clothing",
        "Clothing",
        "Clothing",
        "Clothing",
        "Clothing",
        "Clothing",
        "Clothing",
        "Groceries",
        "Electronics",
        "Electronics",
        "Electronics",
        "Groceries",
        "Groceries",
        "Groceries",
        "Groceries",
        "Groceries",
        "Groceries",
        "Groceries",
    ],
    "Price Tier": [
        "Budget",
        "Standard",
        "Standard",
        "Premium",
        "Luxury",
        "Luxury",
        "Budget",
        "Budget",
        "Standard",
        "Premium",
        "Premium",
        "Luxury",
        "Standard",
        "Luxury",
        "Budget",
        "Budget",
        "Standard",
        "Standard",
        "Standard",
        "Premium",
    ],
    "Class": ["R0"] * 10 + ["R1"] * 10,
}
print(
    len(data),
    len(data["Customer ID"]),
    len(data["Class"]),
    len(data["Price Tier"]),
    len(data["Product Category"]),
)
df = pd.DataFrame(data)

print(df)
# %%

import pandas as pd


def gini(series):
    probabilities = series.value_counts(normalize=True)
    return 1 - sum(probabilities**2)


def weighted_gini(df, feature, target="Class"):
    total = len(df)
    result = 0

    for value, group in df.groupby(feature):
        weight = len(group) / total
        group_gini = gini(group[target])

        result += weight * group_gini

        print(
            f"{value}: Samples={len(group)}, Gini={group_gini:.5f}, Weight={weight:.2f}"
        )

    return result


# (a) Overall Gini Index
overall_gini = gini(df["Class"])

# (b) Product Category Gini Index
product_gini = weighted_gini(df, "Product Category")

# (c) Customer Type Gini Index
customer_gini = weighted_gini(df, "Customer Type")

print("\n=== Results ===")
print(f"(a) Overall Gini Index: {overall_gini:.4f}")
print(f"(b) Product Category Gini Index: {product_gini:.4f}")
print(f"(c) Customer Type Gini Index: {customer_gini:.4f}")
