"""男女比加權版：分析人物特徵與 Q12 揪團困擾的關聯強度。

已回答性別的男女各占已知性別樣本的一半；「不願透漏」保留原始權重 1，
不把它硬分配到男或女。輸出與未加權版本分開，不修改原始資料。
"""

from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from final_association_rules import (
    MULTI_SELECT_COLUMNS,
    PROFILE_QUESTIONS,
    SINGLE_SELECT_COLUMNS,
    configure_plot_font,
    split_options,
)


GENDER_COL = "您的生理性別"
TARGET_GENDERS = ("男", "女")
PROBLEM_QUESTION = "Q12"


def load_transactions(input_path: Path) -> tuple[list[list[str]], pd.Series]:
    data = pd.read_csv(input_path, dtype="string", keep_default_na=False)
    transactions: list[list[str]] = []
    genders: list[str] = []

    for _, row in data.iterrows():
        transaction: list[str] = []
        for question, column in SINGLE_SELECT_COLUMNS.items():
            answer = str(row[column]).strip()
            if answer:
                transaction.append(f"{question}:{answer}")
        for question, column in MULTI_SELECT_COLUMNS.items():
            transaction.extend(
                f"{question}:{option}" for option in set(split_options(row[column]))
            )
        transactions.append(sorted(set(transaction)))
        genders.append(str(row[GENDER_COL]).strip())
    return transactions, pd.Series(genders, name=GENDER_COL)


def build_gender_weights(genders: pd.Series) -> tuple[pd.Series, pd.DataFrame]:
    """使已知性別的男女各占一半，並保留不願透漏者的原始權重。"""
    known_count = genders.isin(TARGET_GENDERS).sum()
    weights = pd.Series(1.0, index=genders.index, name="weight")
    weight_rows = []

    for gender in (*TARGET_GENDERS, "不願透漏"):
        count = int((genders == gender).sum())
        if gender in TARGET_GENDERS and count:
            weight = known_count / (2 * count)
            weights.loc[genders == gender] = weight
        else:
            weight = 1.0
        weight_rows.append(
            {
                "性別": gender,
                "原始人數": count,
                "每人權重": weight,
                "加權後人數": float(weights[genders == gender].sum()),
            }
        )
    return weights, pd.DataFrame(weight_rows)


def item_sets(transactions: list[list[str]]) -> tuple[list[str], list[str]]:
    items = sorted({item for transaction in transactions for item in transaction})
    profile_items = [
        item for item in items if item.split(":", 1)[0] in PROFILE_QUESTIONS
    ]
    problem_items = [
        item for item in items if item.startswith(f"{PROBLEM_QUESTION}:")
    ]
    return profile_items, problem_items


def build_weighted_rules(
    transactions: list[list[str]],
    genders: pd.Series,
    min_support: float,
    min_confidence: float,
    min_lift: float,
) -> pd.DataFrame:
    weights, _ = build_gender_weights(genders)
    total_weight = weights.sum()
    profile_items, problem_items = item_sets(transactions)
    matrix = pd.DataFrame(False, index=range(len(transactions)), columns=sorted(set(profile_items + problem_items)))

    for row_index, transaction in enumerate(transactions):
        matrix.loc[row_index, list(transaction)] = True

    problem_support = {
        problem: float(weights[matrix[problem]].sum() / total_weight)
        for problem in problem_items
    }
    rows: list[dict[str, object]] = []

    for antecedent_size in (1, 2):
        for antecedent_tuple in combinations(profile_items, antecedent_size):
            antecedent = list(antecedent_tuple)
            antecedent_mask = matrix[antecedent].all(axis=1)
            antecedent_support = float(weights[antecedent_mask].sum() / total_weight)
            if antecedent_support == 0:
                continue

            for problem in problem_items:
                joint_mask = antecedent_mask & matrix[problem]
                support = float(weights[joint_mask].sum() / total_weight)
                if support < min_support:
                    continue
                confidence = support / antecedent_support
                lift = confidence / problem_support[problem]
                if confidence < min_confidence or lift < min_lift:
                    continue
                rows.append(
                    {
                        "人物特徵組合": " + ".join(antecedent),
                        "困擾": problem,
                        "支持度": support,
                        "信賴度": confidence,
                        "關聯強度_lift": lift,
                        "共同人數_原始": int(joint_mask.sum()),
                        "加權共同人數": float(weights[joint_mask].sum()),
                    }
                )

    return pd.DataFrame(rows).sort_values(
        ["關聯強度_lift", "信賴度", "支持度"], ascending=False
    ).reset_index(drop=True)


def save_strength_chart(rules: pd.DataFrame, output_path: Path, image_path: Path) -> None:
    report = rules.head(20).copy()
    report.to_csv(output_path, index=False, encoding="utf-8-sig")
    if report.empty:
        return

    chart = report.head(5)
    labels = (chart["人物特徵組合"] + " → " + chart["困擾"]).iloc[::-1]
    values = chart["關聯強度_lift"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(14, max(6, len(labels) * 0.7)))
    bars = ax.barh(labels, values, color="#E65E07")
    ax.axvline(1, color="black", linestyle="--", linewidth=1, label="Lift = 1（無關聯）")
    ax.set_xlabel("Lift（男女比加權關聯強度）", fontsize=15)
    ax.set_title("男女比加權：人物特徵與揪團困擾", fontsize=17)
    ax.tick_params(axis="y", labelsize=13)
    ax.tick_params(axis="x", labelsize=12)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values):
        ax.text(value + 0.02, bar.get_y() + bar.get_height() / 2, f"{value:.2f}", va="center", fontsize=13)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(image_path, dpi=160)
    plt.close(fig)


def analyze(input_path: Path, output_dir: Path, min_support: float, min_confidence: float, min_lift: float) -> None:
    configure_plot_font()
    output_dir.mkdir(parents=True, exist_ok=True)
    transactions, genders = load_transactions(input_path)
    weights, weight_table = build_gender_weights(genders)
    rules = build_weighted_rules(
        transactions, genders, min_support, min_confidence, min_lift
    )
    weight_table.to_csv(output_dir / "gender_weights.csv", index=False, encoding="utf-8-sig")
    save_strength_chart(
        rules,
        output_dir / "person_problem_strength_gender_weighted.csv",
        output_dir / "person_problem_strength_gender_weighted.png",
    )
    print(f"交易筆數：{len(transactions)}")
    print(f"男女比加權規則：{len(rules)}")
    print(f"輸出目錄：{output_dir}")
    if not rules.empty:
        print(rules.head(10).to_string(index=False))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("final-sample.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("final_association_gender_weighted_output"))
    parser.add_argument("--min-support", type=float, default=0.10)
    parser.add_argument("--min-confidence", type=float, default=0.60)
    parser.add_argument("--min-lift", type=float, default=1.10)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    analyze(args.input, args.output_dir, args.min_support, args.min_confidence, args.min_lift)
