"""新版問卷的一般統計量男女比加權分析。

已知性別的男女各占一半；「不願透漏」保留原始權重 1。原始資料不會被修改，
結果寫入 final_weighted_analysis_output/。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from final_analysis import (
    MULTI_SELECT_COLUMNS,
    ORDERED_COLUMNS,
    Q5_COL,
    Q7_COL,
    configure_plot,
    split_options,
)


GENDER_COL = "您的生理性別"
TARGET_GENDERS = ("男", "女")
Q4_COL = "過去一個月，您是否想參加課外以外的實體活動，例如打球、打麻將、讀書會、夜唱等？"
Q9_COL = "您為了成功確定一次3人以上的聚會時間，從提出到揪團成功，平均需要花費多久時間來回溝通？"
Q10_COL = "過去一個月的時間，您是否曾因「覺得詢問與喬時間太麻煩」或「喬不出彼此有用的時間」，而最終放棄發起活動"
Q11_COL = "當您臨時會隨性想找人吃飯/娛樂時，因為不知道身邊有哪些朋友剛好有空，導致需要一個個私訊詢問的困擾程度"


def load_data(input_path: Path) -> pd.DataFrame:
    return pd.read_csv(input_path, dtype="string", keep_default_na=False)


def add_gender_weights(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """使已知性別的男女各占一半，保留不願透漏者的原始權重。"""
    weighted = data.copy()
    known_count = weighted[GENDER_COL].isin(TARGET_GENDERS).sum()
    weighted["weight"] = 1.0
    rows = []

    for gender in (*TARGET_GENDERS, "不願透漏"):
        mask = weighted[GENDER_COL] == gender
        count = int(mask.sum())
        weight = known_count / (2 * count) if gender in TARGET_GENDERS and count else 1.0
        weighted.loc[mask, "weight"] = weight
        rows.append(
            {
                "性別": gender,
                "原始人數": count,
                "每人權重": weight,
                "加權後人數": float(weighted.loc[mask, "weight"].sum()),
            }
        )
    return weighted, pd.DataFrame(rows)


def single_choice_summary(data: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    total_weight = data["weight"].sum()
    columns = [column for column in data.columns if column not in MULTI_SELECT_COLUMNS.values()]
    columns = [column for column in columns if column not in {"時間戳記", GENDER_COL, "weight"}]

    for column in columns:
        for option, group in data.groupby(column, dropna=False, sort=False):
            label = str(option) if str(option) else "空白"
            rows.append(
                {
                    "question": column,
                    "option": label,
                    "raw_n": len(group),
                    "weighted_n": group["weight"].sum(),
                    "weighted_pct": group["weight"].sum() / total_weight * 100,
                }
            )
    return pd.DataFrame(rows)


def multi_choice_summary(data: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    total_weight = data["weight"].sum()

    for question, column in MULTI_SELECT_COLUMNS.items():
        option_rows: dict[str, list[int]] = {}
        for index, answer in data[column].items():
            for option in set(split_options(answer)):
                option_rows.setdefault(option, []).append(index)
        for option, indices in option_rows.items():
            selected = data.loc[indices]
            rows.append(
                {
                    "question": question,
                    "option": option,
                    "raw_n": len(selected),
                    "weighted_n": selected["weight"].sum(),
                    "weighted_pct": selected["weight"].sum() / total_weight * 100,
                }
            )
    return pd.DataFrame(rows)


def save_weighted_bar(
    summary: pd.DataFrame,
    question: str,
    title: str,
    path: Path,
    order: list[str] | None = None,
) -> None:
    plot_data = summary[summary["question"] == question].copy()
    if order:
        plot_data["option"] = pd.Categorical(plot_data["option"], categories=order, ordered=True)
        plot_data = plot_data.sort_values("option")
    else:
        plot_data = plot_data.sort_values("weighted_n")
    fig, ax = plt.subplots(figsize=(12, max(5, len(plot_data) * 0.48)))
    bars = ax.barh(plot_data["option"], plot_data["weighted_n"], color="#537895")
    ax.set_title(title)
    ax.set_xlabel("加權人數")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, (_, row) in zip(bars, plot_data.iterrows()):
        ax.text(
            bar.get_width() + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{row['weighted_n']:.1f} ({row['weighted_pct']:.1f}%)",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, plot_data["weighted_n"].max() * 1.18)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def save_q5_q7_crosstab(data: pd.DataFrame, path: Path) -> None:
    frame = data.copy()
    frame[Q5_COL] = pd.Categorical(
        frame[Q5_COL], categories=ORDERED_COLUMNS[Q5_COL], ordered=True
    )
    weighted_counts = frame.pivot_table(
        index=Q5_COL,
        columns=Q7_COL,
        values="weight",
        aggfunc="sum",
        observed=False,
        fill_value=0,
    ).reindex(index=ORDERED_COLUMNS[Q5_COL], columns=["否", "是"], fill_value=0)
    weighted_pct = weighted_counts.div(weighted_counts.sum(axis=1), axis=0).mul(100)
    weighted_counts.to_csv(path.with_name("q5_by_q7_weighted_counts.csv"), encoding="utf-8-sig")
    weighted_pct.to_csv(path.with_name("q5_by_q7_weighted_percent.csv"), encoding="utf-8-sig")

    ax = weighted_pct.plot(
        kind="bar",
        stacked=True,
        figsize=(11, 6),
        color=["#b8c7d9", "#e07a5f"],
        width=0.7,
    )
    ax.set_title("男女比加權：Q5 約朋友頻率 × Q7 人數不足未成行")
    ax.set_xlabel("Q5 臨時／彈性約朋友頻率")
    ax.set_ylabel("加權比例 (%)")
    ax.set_xticklabels(ORDERED_COLUMNS[Q5_COL], rotation=0)
    ax.set_ylim(0, 110)
    ax.legend(title="Q7", loc="upper left", bbox_to_anchor=(1.01, 1))
    for index, total in enumerate(weighted_counts.sum(axis=1)):
        ax.text(index, 102, f"加權 n={total:.1f}", ha="center", fontsize=9)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=160)
    plt.close(ax.figure)


def analyze(input_path: Path, output_dir: Path) -> None:
    configure_plot()
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_data = load_data(input_path)
    data, weight_table = add_gender_weights(raw_data)
    single_summary = single_choice_summary(data)
    multi_summary = multi_choice_summary(data)

    weight_table.to_csv(output_dir / "gender_weights.csv", index=False, encoding="utf-8-sig")
    single_summary.to_csv(output_dir / "weighted_single_choice_summary.csv", index=False, encoding="utf-8-sig")
    multi_summary.to_csv(output_dir / "weighted_multi_choice_summary.csv", index=False, encoding="utf-8-sig")

    save_weighted_bar(
        single_summary,
        Q5_COL,
        "男女比加權：Q5 臨時／彈性約朋友頻率",
        output_dir / "q5_frequency_gender_weighted.png",
        ORDERED_COLUMNS[Q5_COL],
    )
    for column, title, filename, order in [
        (Q4_COL, "男女比加權：Q4 是否想參加實體活動", "q4_interest_gender_weighted.png", ["否", "是"]),
        (Q7_COL, "男女比加權：Q7 曾因人數不足未成行", "q7_failure_gender_weighted.png", ["否", "是"]),
        (Q9_COL, "男女比加權：Q9 揪團溝通時間", "q9_communication_gender_weighted.png", ORDERED_COLUMNS[Q9_COL]),
        (Q10_COL, "男女比加權：Q10 放棄發起活動頻率", "q10_abandon_gender_weighted.png", ORDERED_COLUMNS[Q10_COL]),
        (Q11_COL, "男女比加權：Q11 臨時找人的困擾程度", "q11_distress_gender_weighted.png", ORDERED_COLUMNS[Q11_COL]),
    ]:
        save_weighted_bar(single_summary, column, title, output_dir / filename, order)
    for question, title, filename in [
        ("Q6", "男女比加權：Q6 活動類型", "q6_activity_types_gender_weighted.png"),
        ("Q8", "男女比加權：Q8 約團方式", "q8_meeting_methods_gender_weighted.png"),
        ("Q12", "男女比加權：Q12 現行揪團困擾", "q12_problems_gender_weighted.png"),
    ]:
        save_weighted_bar(multi_summary, question, title, output_dir / filename)
    save_q5_q7_crosstab(data, output_dir / "q5_by_q7_gender_weighted.png")

    print(f"原始資料：{len(raw_data)} 筆")
    print(f"總加權人數：{data['weight'].sum():.1f}")
    print(f"輸出目錄：{output_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("final-sample.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("final_weighted_analysis_output"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    analyze(args.input, args.output_dir)
