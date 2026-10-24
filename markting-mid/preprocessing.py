"""問卷資料前處理模組。"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.preprocessing import OrdinalEncoder
from sklearn.utils import resample

MULTI_SELECT_COLUMNS = {
    "Q7": "您通常參加哪些類型的活動（可複選）",
    "Q8": "您通常與誰一起參加課外活動（可複選）",
    "Q10": "您在安排或參與活動時曾遇過哪些問題？（可複選）",
    "Q14": "哪些因素會影響您與陌生人共同參與活動的意願？（可複選）",
    "Q18": "您對這類線上揪團平台最大的疑慮是什麼？（可複選）",
}

GENDER_COL = "您的生理性別"


def split_options(answer):
    """將逗號分隔的複選答案拆成選項列表。"""
    if pd.isna(answer) or not answer:
        return []
    return [option.strip() for option in answer.split(", ") if option.strip()]


def load_data(path="std-sample.csv"):
    """載入原始 CSV 並回傳 DataFrame。"""
    data_file = Path(path)
    return pd.read_csv(data_file)


def clean_basic(sample_data):
    """移除時間戳記與全數皆為「是」的 Q1，並加入 respondent_id。"""
    timestamp_col = sample_data.columns[0]
    student_col = "請問您是大學生嗎？"
    clean_data = sample_data.drop(columns=[timestamp_col, student_col]).copy()
    clean_data.insert(0, "respondent_id", range(1, len(clean_data) + 1))
    return clean_data, timestamp_col, student_col


def drop_q4_q5_anomaly(clean_data):
    """將 Q4、Q5 中未確認的異常值「4」轉為缺漏，不納入分析與繪圖。"""
    q4_col = (
        "過去一個月，您平均每週有幾天想參加課外以外的實體活動，"
        "例如打球、打麻將、讀書會、夜唱等？"
    )
    q5_col = "過去一個月，您平均每週實際參與幾天課外活動"
    cleaned = clean_data.copy()
    cleaned.loc[cleaned[q4_col] == "4", q4_col] = np.nan
    cleaned.loc[cleaned[q5_col] == "4", q5_col] = np.nan
    return cleaned


def unify_multi_select_text(clean_data):
    """統一複選題中已確認的同義／拼寫差異。"""
    option_replacements = {
        MULTI_SELECT_COLUMNS["Q10"]: {"遇到颱風": "天氣因素"},
        MULTI_SELECT_COLUMNS["Q14"]: {"個性": "性格"},
        MULTI_SELECT_COLUMNS["Q18"]: {"擔心人生安全": "擔心人身安全"},
    }

    for column, replacements in option_replacements.items():
        clean_data[column] = clean_data[column].apply(
            lambda answer: (
                ", ".join(
                    replacements.get(option, option) for option in split_options(answer)
                )
                if pd.notna(answer)
                else answer
            )
        )
    return clean_data


def build_multi_select_long(clean_data):
    """將複選題整理為長表，每列代表一位回答者選擇的一個選項。"""
    none_options = {
        "Q7": {"幾乎不參加"},
        "Q10": {"沒有遇到困難"},
        "Q18": {"沒有特別疑慮", "沒有需求"},
    }

    multi_select_long = (
        clean_data[["respondent_id", *MULTI_SELECT_COLUMNS.values()]]
        .melt(
            id_vars="respondent_id",
            var_name="question_column",
            value_name="answer",
        )
        .assign(option=lambda frame: frame["answer"].map(split_options))
        .explode("option")
        .dropna(subset=["option"])
        .drop(columns="answer")
    )
    multi_select_long["question"] = multi_select_long["question_column"].map(
        {column: question for question, column in MULTI_SELECT_COLUMNS.items()}
    )
    multi_select_long["is_none_option"] = [
        option in none_options.get(question, set())
        for question, option in zip(
            multi_select_long["question"], multi_select_long["option"]
        )
    ]
    multi_select_long = multi_select_long[
        ["respondent_id", "question", "option", "is_none_option"]
    ].reset_index(drop=True)
    return multi_select_long


def create_balanced_gender_sample(clean_data, random_state=42):
    """以較少性別樣本數為基準，建立性別平衡的樣本。"""
    male_data = clean_data[clean_data[GENDER_COL] == "男"]
    female_data = clean_data[clean_data[GENDER_COL] == "女"]
    balanced_n = min(len(male_data), len(female_data))
    balanced_gender_data = (
        pd.concat(
            [
                male_data,
                resample(
                    female_data,
                    replace=False,
                    n_samples=balanced_n,
                    random_state=random_state,
                ),
            ]
        )
        .sort_values("respondent_id")
        .reset_index(drop=True)
    )
    return balanced_gender_data


def encode_data(clean_data, balanced_gender_data, multi_select_long, sample_data):
    """將單選與複選答案編碼，回傳 encoded_data 與 category_codebook。"""
    single_choice_columns = [
        column
        for column in balanced_gender_data.select_dtypes(
            include=["object", "str"]
        ).columns
        if column not in MULTI_SELECT_COLUMNS.values()
    ]

    encoder = OrdinalEncoder(
        handle_unknown="use_encoded_value",
        unknown_value=-1,
        encoded_missing_value=-1,
        dtype=int,
    )
    encoder.fit(clean_data[single_choice_columns])

    encoded_data = balanced_gender_data.copy()
    encoded_data[single_choice_columns] = (
        encoder.transform(balanced_gender_data[single_choice_columns]) + 1
    )

    codebook_rows = []
    for column, categories in zip(single_choice_columns, encoder.categories_):
        codebook_rows.extend(
            {"field": column, "code": code, "text": text}
            for code, text in enumerate(categories, start=1)
            if pd.notna(text)
        )

    for question, column in MULTI_SELECT_COLUMNS.items():
        options = multi_select_long.loc[
            multi_select_long["question"] == question, "option"
        ].unique()
        options = sorted(options)
        option_encoder = OrdinalEncoder(dtype=int)
        option_encoder.fit(pd.DataFrame({"option": options}))
        option_codes = {
            option: code
            for code, option in enumerate(option_encoder.categories_[0], start=1)
        }
        encoded_data[column] = balanced_gender_data[column].apply(
            lambda answer: ", ".join(
                str(option_codes[option]) for option in split_options(answer)
            )
        )
        codebook_rows.extend(
            {"field": question, "code": code, "text": option}
            for option, code in option_codes.items()
        )

    category_codebook = pd.DataFrame(codebook_rows)
    short_names = {
        column: f"Q{sample_data.columns.get_loc(column)}"
        for column in encoded_data.columns
        if column in sample_data.columns
    }
    encoded_data = encoded_data.rename(columns=short_names)
    return encoded_data, category_codebook
