from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager


TIMESTAMP_COL = "時間戳記"
STUDENT_COL = "請問您是大學生嗎？"
GRADE_COL = "您的年級"
GENDER_COL = "您的生理性別"

Q5_COL = "除了白天固定課表外，您有多常在「晚上、假日或空檔」想臨時／彈性約朋友出門？"
Q6_COL = "您通常參加哪些類型的活動（可複選）"
Q7_COL = "過去一個月，您是否曾想參加或舉辦活動，卻因人數不足而無法成行？"
Q8_COL = "平常約朋友或看大家有沒有空，您最常透過哪些方式？"
Q9_COL = "您為了成功確定一次3人以上的聚會時間，從提出到揪團成功，平均需要花費多久時間來回溝通？"
Q10_COL = "過去一個月的時間，您是否曾因「覺得詢問與喬時間太麻煩」或「喬不出彼此有用的時間」，而最終放棄發起活動"
Q11_COL = "當您臨時會隨性想找人吃飯/娛樂時，因為不知道身邊有哪些朋友剛好有空，導致需要一個個私訊詢問的困擾程度"
Q12_COL = "您在使用現行方式揪團，你最常遇到哪些問題？"

MULTI_SELECT_COLUMNS = {
    "Q6": Q6_COL,
    "Q8": Q8_COL,
    "Q12": Q12_COL,
}

ORDERED_COLUMNS = {
    Q5_COL: ["幾乎不會", "每週1～2次", "每週3～4次", "幾乎每天都會"],
    Q9_COL: ["10分鐘內", "半天以內", "1～2天", "3天以上"],
    Q10_COL: ["從不", "很少發生", "偶爾發生", "經常發生"],
    Q11_COL: ["1", "2", "3", "4", "5"],
}

CJK_FONT_PATHS = [
    Path.home() / "Library/Fonts/300.ttf",  # 本機 Noto Sans TC
    Path("/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"),
    Path("/usr/local/share/fonts/4/400.ttf"),
    Path.home() / ".local/share/fonts/t/TW_Kai_98_1.ttf",
]


def split_options(answer: str) -> list[str]:
    """依新版資料的半形分號拆解複選答案。"""
    return [option.strip() for option in str(answer).split(";") if option.strip()]


def load_data(input_path: Path) -> pd.DataFrame:
    """讀取原始資料並保留空白字串，避免誤把空白當成特定答案。"""
    return pd.read_csv(input_path, dtype="string", keep_default_na=False)


def build_clean_data(raw_data: pd.DataFrame) -> pd.DataFrame:
    """建立分析用資料，不改動 raw_data。"""
    clean_data = raw_data.drop(columns=[TIMESTAMP_COL]).copy()
    clean_data.insert(0, "respondent_id", range(1, len(clean_data) + 1))
    return clean_data


def build_multi_select_tables(
    clean_data: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """建立複選題長表與 0/1 寬表。"""
    long_rows: list[dict[str, object]] = []
    binary_options: dict[str, set[str]] = {}

    for question, column in MULTI_SELECT_COLUMNS.items():
        options_for_question: set[str] = set()
        for respondent_id, answer in zip(clean_data["respondent_id"], clean_data[column]):
            options = set(split_options(answer))
            options_for_question.update(options)
            for option in sorted(options):
                long_rows.append(
                    {
                        "respondent_id": respondent_id,
                        "question": question,
                        "option": option,
                        "is_none_option": (
                            question == "Q6" and option == "幾乎不參加"
                        ),
                    }
                )
        binary_options[question] = options_for_question

    long_data = pd.DataFrame(
        long_rows,
        columns=["respondent_id", "question", "option", "is_none_option"],
    )

    binary_data = clean_data[["respondent_id"]].copy()
    for question, column in MULTI_SELECT_COLUMNS.items():
        options = sorted(binary_options[question])
        for option in options:
            output_column = f"{question}__{option}"
            binary_data[output_column] = clean_data[column].map(
                lambda answer, selected=option: int(selected in split_options(answer))
            )
    return long_data, binary_data


def build_codebook(clean_data: pd.DataFrame, long_data: pd.DataFrame) -> pd.DataFrame:
    """保存類別代碼、原始文字與有序類別順序。"""
    rows: list[dict[str, object]] = []
    ordered_lookup = {column: values for column, values in ORDERED_COLUMNS.items()}

    for column in clean_data.columns:
        if column == "respondent_id" or column in MULTI_SELECT_COLUMNS.values():
            continue
        values = (
            ordered_lookup[column]
            if column in ordered_lookup
            else sorted(value for value in clean_data[column].unique() if value != "")
        )
        for code, text in enumerate(values, start=1):
            rows.append(
                {
                    "field": column,
                    "code": code,
                    "text": text,
                    "ordered": column in ordered_lookup,
                }
            )

    for question in MULTI_SELECT_COLUMNS:
        options = sorted(long_data.loc[long_data["question"] == question, "option"].unique())
        for code, option in enumerate(options, start=1):
            rows.append(
                {
                    "field": question,
                    "code": code,
                    "text": option,
                    "ordered": False,
                }
            )
    return pd.DataFrame(rows, columns=["field", "code", "text", "ordered"])


def configure_plot() -> None:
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


def save_bar_chart(
    counts: pd.Series,
    title: str,
    filename: Path,
    xlabel: str = "回答人數",
    color: str = "#3973ac",
) -> None:
    """輸出有序或已排序的單題長條圖。"""
    counts = counts[counts > 0]
    figure_height = max(4.5, len(counts) * 0.48)
    fig, ax = plt.subplots(figsize=(11, figure_height))
    bars = ax.barh(counts.index.astype(str), counts.values, color=color)
    ax.invert_yaxis()
    ax.set_title(title, fontsize=18, pad=14)
    ax.set_xlabel(xlabel, fontsize=12)
    ax.tick_params(axis="both", labelsize=11)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, counts.values):
        ax.text(value + max(counts.values) * 0.01, bar.get_y() + bar.get_height() / 2,
                str(int(value)), va="center", fontsize=10)
    ax.set_xlim(0, max(counts.values) * 1.12)
    fig.tight_layout()
    fig.savefig(filename, dpi=160)
    plt.close(fig)


def save_q7_by_q5_chart(clean_data: pd.DataFrame, filename: Path) -> None:
    """輸出 Q5 頻率與 Q7 人數不足未成行的列百分比交叉圖。"""
    frame = clean_data.copy()
    frame[Q5_COL] = pd.Categorical(
        frame[Q5_COL], categories=ORDERED_COLUMNS[Q5_COL], ordered=True
    )
    table = pd.crosstab(frame[Q5_COL], frame[Q7_COL])
    table = table.reindex(index=ORDERED_COLUMNS[Q5_COL], columns=["否", "是"], fill_value=0)
    percentages = table.div(table.sum(axis=1), axis=0).mul(100)

    fig, ax = plt.subplots(figsize=(11, 6))
    percentages.plot(
        kind="bar",
        stacked=True,
        ax=ax,
        color=["#b8c7d9", "#e07a5f"],
        width=0.7,
    )
    ax.set_title("臨時約朋友頻率 × 曾因人數不足未成行", fontsize=18, pad=14)
    ax.set_xlabel("Q5 臨時／彈性約朋友頻率", fontsize=12)
    ax.set_ylabel("比例 (%)", fontsize=12)
    ax.set_xticklabels(ORDERED_COLUMNS[Q5_COL], rotation=0, fontsize=11)
    ax.set_ylim(0, 110)
    ax.legend(title="Q7", loc="upper left", bbox_to_anchor=(1.01, 1))
    for index, total in enumerate(table.sum(axis=1)):
        ax.text(index, 102, f"n={int(total)}", ha="center", fontsize=10)
    fig.tight_layout()
    fig.savefig(filename, dpi=160)
    plt.close(fig)


def analyze(input_path: Path, output_dir: Path) -> None:
    configure_plot()
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_data = load_data(input_path)
    clean_data = build_clean_data(raw_data)
    long_data, binary_data = build_multi_select_tables(clean_data)
    codebook = build_codebook(clean_data, long_data)

    clean_data.to_csv(output_dir / "clean_data.csv", index=False, encoding="utf-8-sig")
    long_data.to_csv(output_dir / "multi_select_long.csv", index=False, encoding="utf-8-sig")
    binary_data.to_csv(output_dir / "multi_select_binary.csv", index=False, encoding="utf-8-sig")
    codebook.to_csv(output_dir / "category_codebook.csv", index=False, encoding="utf-8-sig")

    q5_counts = clean_data[Q5_COL].value_counts().reindex(ORDERED_COLUMNS[Q5_COL], fill_value=0)
    save_bar_chart(q5_counts, "Q5 臨時／彈性約朋友頻率", output_dir / "q5_frequency.png", color="#b4896b")

    for question, column, title, filename, color in [
        ("Q6", Q6_COL, "Q6 通常參加的活動類型（複選）", "q6_activity_types.png", "#3973ac"),
        ("Q8", Q8_COL, "Q8 最常使用的約團方式（複選）", "q8_meeting_methods.png", "#E65E07"),
        ("Q12", Q12_COL, "Q12 現行揪團方式遇到的問題（複選）", "q12_current_problems.png", "#3973ac"),
    ]:
        counts = long_data.loc[long_data["question"] == question, "option"].value_counts()
        save_bar_chart(counts.sort_values(), title, output_dir / filename, color=color)

    save_q7_by_q5_chart(clean_data, output_dir / "q5_by_q7.png")

    print(f"原始資料：{len(raw_data)} 筆、{raw_data.shape[1]} 欄")
    print(f"Q1 空白：{(raw_data[STUDENT_COL] == '').sum()} 筆；Q1 否：{(raw_data[STUDENT_COL] == '否').sum()} 筆")
    print(f"複選長表：{len(long_data)} 列；輸出目錄：{output_dir}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("final-sample.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("final_analysis_output"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    analyze(args.input, args.output_dir)
