"""分析人物特徵與實際揪團困擾的關聯強度。

每位受訪者是一筆交易；只保留「人物特徵 → Q12 困擾」的規則，排除 Q7
這種會直接把需求寫進結果的變項。原始 final-sample.csv 不會被修改。

需要套件：pandas、matplotlib、mlxtend。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder


TIMESTAMP_COL = "時間戳記"

MULTI_SELECT_COLUMNS = {
    "Q6": "您通常參加哪些類型的活動（可複選）",
    "Q8": "平常約朋友或看大家有沒有空，您最常透過哪些方式？",
    "Q12": "您在使用現行方式揪團，你最常遇到哪些問題？",
}

CJK_FONT_PATHS = [
    Path.home() / "Library/Fonts/300.ttf",  # 本機 Noto Sans TC
    Path("/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"),
    Path("/usr/local/share/fonts/4/400.ttf"),
    Path.home() / ".local/share/fonts/t/TW_Kai_98_1.ttf",
]

SINGLE_SELECT_COLUMNS = {
    "Q4": "過去一個月，您是否想參加課外以外的實體活動，例如打球、打麻將、讀書會、夜唱等？",
    "Q5": "除了白天固定課表外，您有多常在「晚上、假日或空檔」想臨時／彈性約朋友出門？",
    "Q9": "您為了成功確定一次3人以上的聚會時間，從提出到揪團成功，平均需要花費多久時間來回溝通？",
    "Q10": "過去一個月的時間，您是否曾因「覺得詢問與喬時間太麻煩」或「喬不出彼此有用的時間」，而最終放棄發起活動",
    "Q11": "當您臨時會隨性想找人吃飯/娛樂時，因為不知道身邊有哪些朋友剛好有空，導致需要一個個私訊詢問的困擾程度",
}

PROFILE_QUESTIONS = set(SINGLE_SELECT_COLUMNS) | {"Q6", "Q8"}
PROBLEM_QUESTION = "Q12"


def split_options(answer: str) -> list[str]:
    return [option.strip() for option in str(answer).split(";") if option.strip()]


def configure_plot_font() -> None:
    """優先直接載入可用的中文字型，避免 Matplotlib 退回無中文字型。"""
    for font_path in CJK_FONT_PATHS:
        if font_path.exists():
            font_manager.fontManager.addfont(str(font_path))
            font_name = font_manager.FontProperties(fname=str(font_path)).get_name()
            plt.rcParams["font.family"] = font_name
            plt.rcParams["font.sans-serif"] = [font_name]
            plt.rcParams["axes.unicode_minus"] = False
            return
    raise FileNotFoundError(
        "找不到中文字型，請安裝 Noto Sans CJK TC 或修改 CJK_FONT_PATHS。"
    )


def load_transactions(input_path: Path) -> list[list[str]]:
    data = pd.read_csv(input_path, dtype="string", keep_default_na=False)
    transactions: list[list[str]] = []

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
    return transactions


def format_itemset(items: frozenset[str] | set[str]) -> str:
    return " + ".join(sorted(items))


def make_rule_tables(
    transactions: list[list[str]],
    min_support: float,
    min_confidence: float,
    min_lift: float,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    encoder = TransactionEncoder()
    encoded = encoder.fit(transactions).transform(transactions)
    matrix = pd.DataFrame(encoded, columns=encoder.columns_)

    itemsets = apriori(
        matrix,
        min_support=min_support,
        use_colnames=True,
        max_len=3,
    )
    itemsets["itemset_count"] = (itemsets["support"] * len(transactions)).round().astype(int)
    itemsets["itemsets"] = itemsets["itemsets"].map(format_itemset)
    itemsets = itemsets.sort_values(
        ["support", "itemset_len"], ascending=[False, True]
    ) if "itemset_len" in itemsets else itemsets.sort_values("support", ascending=False)

    rules = association_rules(
        apriori(
            matrix,
            min_support=min_support,
            use_colnames=True,
            max_len=3,
        ),
        metric="confidence",
        min_threshold=min_confidence,
    )
    rules = rules[
        (rules["lift"] >= min_lift)
        & (rules["consequents"].map(len) == 1)
        & (rules["antecedents"].map(len) >= 1)
        & rules["consequents"].map(
            lambda items: all(item.startswith(f"{PROBLEM_QUESTION}:") for item in items)
        )
        & rules["antecedents"].map(
            lambda items: all(item.split(":", 1)[0] in PROFILE_QUESTIONS for item in items)
        )
    ].copy()
    rules["antecedents"] = rules["antecedents"].map(format_itemset)
    rules["consequents"] = rules["consequents"].map(format_itemset)
    rules["support_count"] = (rules["support"] * len(transactions)).round().astype(int)
    rules = rules.sort_values(["lift", "confidence", "support"], ascending=False)

    return matrix, itemsets, rules


def save_strength_chart(rules: pd.DataFrame, output_path: Path, image_path: Path) -> None:
    """輸出以 lift 排序的「人物特徵 → 困擾」表格與一維圖。"""
    top_rules = rules.head(20).copy()
    if top_rules.empty:
        pd.DataFrame().to_csv(output_path, index=False, encoding="utf-8-sig")
        return

    report = top_rules[
        ["antecedents", "consequents", "support", "confidence", "lift", "support_count"]
    ].rename(
        columns={
            "antecedents": "人物特徵組合",
            "consequents": "困擾",
            "support": "支持度",
            "confidence": "信賴度",
            "lift": "關聯強度_lift",
            "support_count": "共同人數",
        }
    )
    report.to_csv(output_path, index=False, encoding="utf-8-sig")

    labels = (report["人物特徵組合"] + " → " + report["困擾"]).iloc[::-1]
    values = report["關聯強度_lift"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(13, max(6, len(labels) * 0.42)))
    bars = ax.barh(labels, values, color="#E65E07")
    ax.axvline(1, color="black", linestyle="--", linewidth=1, label="Lift = 1（無關聯）")
    ax.set_xlabel("Lift（關聯強度）")
    ax.set_title("人物特徵與揪團困擾的關聯強度")
    ax.tick_params(axis="y", labelsize=9)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values):
        ax.text(value + 0.02, bar.get_y() + bar.get_height() / 2, f"{value:.2f}", va="center", fontsize=9)
    ax.legend(loc="lower right")

    fig.tight_layout()
    fig.savefig(image_path, dpi=160)
    plt.close(fig)


def analyze(
    input_path: Path,
    output_dir: Path,
    min_support: float,
    min_confidence: float,
    min_lift: float,
) -> None:
    configure_plot_font()
    output_dir.mkdir(parents=True, exist_ok=True)
    transactions = load_transactions(input_path)
    transaction_data, itemsets, rules = make_rule_tables(
        transactions, min_support, min_confidence, min_lift
    )

    save_strength_chart(
        rules,
        output_dir / "person_problem_strength.csv",
        output_dir / "person_problem_strength.png",
    )

    print(f"交易筆數：{len(transaction_data)}")
    print(f"頻繁項目集：{len(itemsets)}")
    print(f"符合條件的關聯規則：{len(rules)}")
    print(f"輸出目錄：{output_dir}")
    if not rules.empty:
        print("\nTop 10 rules:")
        print(rules[["antecedents", "consequents", "support", "confidence", "lift", "support_count"]].head(10).to_string(index=False))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("final-sample.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("final_association_output"))
    parser.add_argument("--min-support", type=float, default=0.10)
    parser.add_argument("--min-confidence", type=float, default=0.60)
    parser.add_argument("--min-lift", type=float, default=1.10)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    analyze(
        args.input,
        args.output_dir,
        args.min_support,
        args.min_confidence,
        args.min_lift,
    )
