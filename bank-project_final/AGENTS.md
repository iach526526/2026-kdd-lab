# Bank Marketing Project

## Dataset

UCI Bank Marketing dataset (Moro, Cortez & Rita, 2014): phone telemarketing campaigns of a Portuguese bank (May 2008 – Nov 2010). Binary classification: predict whether a client subscribes to a term deposit (`y` = yes/no).

Use `bank-additional/bank-additional-full.csv` (41,188 rows, 20 features + target, semicolon-separated, quoted strings). The other files are legacy/derived:

- `bank/` — older 16-feature version (has `balance`, no macro indicators). Prefer `bank-additional/`.
- `bank.csv` / `bank-additional.csv` — random 10% samples for quick tests only.
- `*-names.txt` — original dataset descriptions.

## Class imbalance

`no` 36,548 (88.7%) vs `yes` 4,640 (11.3%). Evaluate with AUC / F1 / recall, not accuracy.

## Features (20)

- Numeric (10): `age`, `duration`, `campaign`, `pdays` (999 = never previously contacted), `previous`, `emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`
- Categorical (10): `job`, `marital`, `education`, `default`, `housing`, `loan`, `contact`, `month`, `day_of_week`, `poutcome`
- Macro indicators (last 5 numeric) are the addition over the old `bank/` version and strongly improve prediction (per Moro et al. 2014).

## Gotchas

- `duration` leaks the target (a call's length is only known after it ends). Discard it for any realistic model; keep it only for benchmarking.
- Missing values are coded as the literal string `"unknown"` in categorical columns — no NaNs.
- Separator is `;`, values are double-quoted. Read with `pd.read_csv(path, sep=';')`.
