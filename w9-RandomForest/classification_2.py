# %% [markdown]
# # Random Forest Classification
#
# Compare a two-feature Random Forest with a PCA + Random Forest model.

# %%
"""Imports and configuration."""

from pathlib import Path
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn import decomposition, ensemble, metrics, model_selection, preprocessing


# ``__file__`` is unavailable when cells are pasted into IPython/Jupyter.
DATA_FILE = Path(__file__).with_name("bank.csv") if "__file__" in globals() else Path("bank.csv")
RANDOM_STATE = 42
TEST_SIZE = 0.4
SEARCH_ESTIMATORS = 10
FINAL_ESTIMATORS = 100
FEATURE_SCORES_FILE = "feature_pair_scores.csv"


# %% [markdown]
# ## Data Preparation

# %%
def load_data(data_file):
    """Load the CSV and convert the target labels to 0/1."""
    bank = pd.read_csv(data_file)
    y = bank["y"].map({"no": 0, "yes": 1})
    if y.isna().any():
        raise ValueError("The target column contains values other than 'no' and 'yes'.")
    return bank, y


def split_data(bank, y):
    """Create one stratified split shared by every model."""
    indices = np.arange(len(bank))
    train_indices, test_indices = model_selection.train_test_split(
        indices,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    return train_indices, test_indices, y.iloc[train_indices], y.iloc[test_indices]


def encode_features(bank):
    """One-hot encode categorical input columns and return numeric features."""
    return pd.get_dummies(bank.drop(columns=["y"]), dtype=float)


# %% [markdown]
# ## Model Training

# %%
def find_best_feature_pair(encoded_features, train_indices, y_train):
    """Find the encoded feature pair with the best validation-set AUC."""
    feature_columns = encoded_features.columns
    feature_scores = []
    search_train, search_validation = model_selection.train_test_split(
        np.arange(len(train_indices)),
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=y_train,
    )
    search_features = encoded_features.iloc[train_indices]
    search_y = y_train.reset_index(drop=True)

    for feature_pair in combinations(feature_columns, 2):
        model = ensemble.RandomForestClassifier(
            n_estimators=SEARCH_ESTIMATORS,
            random_state=RANDOM_STATE,
        )
        model.fit(
            search_features.iloc[search_train][list(feature_pair)],
            search_y.iloc[search_train],
        )
        probability = model.predict_proba(
            search_features.iloc[search_validation][list(feature_pair)]
        )[:, 1]
        score = metrics.roc_auc_score(search_y.iloc[search_validation], probability)
        feature_scores.append((feature_pair, score))

    feature_scores.sort(key=lambda result: result[1], reverse=True)
    scores_table = pd.DataFrame(
        [
            {"feature_1": pair[0], "feature_2": pair[1], "validation_auc": score}
            for pair, score in feature_scores
        ]
    )
    scores_table.to_csv(FEATURE_SCORES_FILE, index=False)
    print(f"Feature-pair validation results saved to {FEATURE_SCORES_FILE}")
    print("Top 20 feature pairs:")
    for feature_pair, score in feature_scores[:20]:
        print(f"{feature_pair}: AUC={score:.3f}")
    return feature_scores[0][0]


def train_raw_model(encoded_features, feature_pair, train_indices, test_indices, y_train):
    """Train a Random Forest using the selected two encoded features."""
    features = encoded_features[list(feature_pair)].to_numpy()
    model = ensemble.RandomForestClassifier(
        n_estimators=FINAL_ESTIMATORS,
        n_jobs=-1,
        random_state=RANDOM_STATE,
    )
    model.fit(features[train_indices], y_train)
    return model, features[test_indices]


def train_pca_model(encoded_features, train_indices, test_indices, y_train):
    """Scale and reduce all encoded input columns before training a forest."""
    train_features = encoded_features.iloc[train_indices]
    test_features = encoded_features.iloc[test_indices]

    scaler = preprocessing.StandardScaler()
    train_scaled = scaler.fit_transform(train_features)
    test_scaled = scaler.transform(test_features)

    pca = decomposition.PCA(n_components=2, random_state=RANDOM_STATE)
    train_pca = pca.fit_transform(train_scaled)
    test_pca = pca.transform(test_scaled)

    model = ensemble.RandomForestClassifier(
        n_estimators=FINAL_ESTIMATORS,
        n_jobs=-1,
        random_state=RANDOM_STATE,
    )
    model.fit(train_pca, y_train)
    return model, test_pca


# %% [markdown]
# ## Visualization

# %%
def plot_decision_region(ax, classifier, x, y, title, x_label, y_label):
    """Plot a classifier's prediction region and the test observations."""
    padding = 0.05
    x_min, x_max = x[:, 0].min(), x[:, 0].max()
    y_min, y_max = x[:, 1].min(), x[:, 1].max()
    x_range = x_max - x_min
    y_range = y_max - y_min
    xx, yy = np.meshgrid(
        np.linspace(x_min - padding * x_range, x_max + padding * x_range, 300),
        np.linspace(y_min - padding * y_range, y_max + padding * y_range, 300),
    )
    grid_predictions = classifier.predict(np.c_[xx.ravel(), yy.ravel()])
    ax.contourf(xx, yy, grid_predictions.reshape(xx.shape), alpha=0.25, cmap="coolwarm")
    ax.scatter(x[:, 0], x[:, 1], c=y, cmap="coolwarm", edgecolor="k", alpha=0.65)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_title(title)


def plot_decision_regions(models, y_test, output_file):
    """Save the 2D decision regions for all supplied models."""
    figure, axes = plt.subplots(1, 2, figsize=(14, 5), constrained_layout=True)
    plot_decision_region(
        axes[0], models["raw"]["model"], models["raw"]["features"], y_test.to_numpy(),
        f"Random Forest: {models['raw']['label']}",
        models["raw"]["feature_pair"][0], models["raw"]["feature_pair"][1]
    )
    plot_decision_region(
        axes[1], models["pca"]["model"], models["pca"]["features"], y_test.to_numpy(),
        "PCA + Random Forest", "PCA component 1", "PCA component 2"
    )
    figure.savefig(output_file, dpi=150)
    plt.show()
    plt.close(figure)


def plot_roc_curves(models, y_test, output_file):
    """Save comparable ROC curves and return each model's AUC."""
    figure, axis = plt.subplots(figsize=(7, 6))
    auc_scores = {}
    for name, model_data in models.items():
        probability = model_data["model"].predict_proba(model_data["features"])[:, 1]
        fpr, tpr, _ = metrics.roc_curve(y_test, probability)
        auc_scores[name] = metrics.roc_auc_score(y_test, probability)
        axis.plot(fpr, tpr, label=f"{model_data['label']} (AUC = {auc_scores[name]:.3f})")
    axis.plot([0, 1], [0, 1], "k--", label="Random classifier")
    axis.set_xlabel("False positive rate")
    axis.set_ylabel("True positive rate")
    axis.set_title("ROC curve comparison")
    axis.legend(loc="lower right")
    axis.grid(alpha=0.3)
    figure.savefig(output_file, dpi=150)
    plt.show()
    plt.close(figure)
    return auc_scores


# %% [markdown]
# ## Evaluation

# %%
def print_metrics(models, y_test, auc_scores):
    """Print accuracy, AUC and the classification report for each model."""
    for name, model_data in models.items():
        predictions = model_data["model"].predict(model_data["features"])
        print(f"{model_data['label']}: accuracy={metrics.accuracy_score(y_test, predictions):.3f}, "
              f"AUC={auc_scores[name]:.3f}")
        print(metrics.classification_report(y_test, predictions, zero_division=0))


# %% [markdown]
# ## Run All

# %%
def main():
    bank, y = load_data(DATA_FILE)
    train_indices, test_indices, y_train, y_test = split_data(bank, y)
    encoded_features = encode_features(bank)
    best_pair = find_best_feature_pair(encoded_features, train_indices, y_train)
    raw_model, raw_test = train_raw_model(
        encoded_features, best_pair, train_indices, test_indices, y_train
    )
    pca_model, pca_test = train_pca_model(
        encoded_features, train_indices, test_indices, y_train
    )

    models = {
        "raw": {
            "label": " + ".join(best_pair),
            "model": raw_model,
            "features": raw_test,
            "feature_pair": best_pair,
        },
        "pca": {"label": "PCA", "model": pca_model, "features": pca_test},
    }
    plot_decision_regions(models, y_test, "decision_regions.png")
    auc_scores = plot_roc_curves(models, y_test, "roc_comparison.png")
    print_metrics(models, y_test, auc_scores)


# %%
if __name__ == "__main__":
    main()
