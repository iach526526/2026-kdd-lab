---
marp: true
theme: default
size: 16:9
paginate: true
lang: zh-TW
title: 銀行定存電話行銷：SDGs、魚骨圖與 5W1H
footer: KDD Lab｜UCI Bank Marketing
style: |
  section {
    --navy: #1F3A5F;
    --ink: #22323F;
    --muted: #5B6B7B;
    --accent: #B03A2E;
    --line: #D3DBE4;
    --panel: #EDF1F6;
    font-family: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", "Heiti TC", sans-serif;
    font-size: 30px;
    line-height: 1.6;
    color: var(--ink);
    background: #FAFAF7;
    padding: 56px 80px 72px;
    place-content: start !important;
    font-variant-numeric: tabular-nums;
  }
  h1 { color: var(--navy); font-size: 64px; line-height: 1.2; margin: 0 0 20px; }
  h2 {
    color: var(--navy); font-size: 42px; line-height: 1.3; font-weight: 700;
    margin: 0 0 36px; padding-bottom: 16px; border-bottom: 1px solid var(--line);
    text-wrap: balance;
  }
  h3 { color: var(--muted); font-size: 24px; font-weight: 700; letter-spacing: 0.04em; margin: 0 0 10px; }
  p { margin: 0 0 16px; text-wrap: pretty; }
  strong { color: var(--navy); font-weight: 700; }
  em { color: var(--accent); font-style: normal; font-weight: 700; }
  ul, ol { margin: 0; padding-left: 1.2em; }
  li { margin: 0 0 14px; }
  li::marker { color: var(--navy); font-weight: 700; }
  table { font-size: 28px; line-height: 1.5; border-collapse: collapse; width: 100%; display: table; }
  table tr, table tr:nth-child(2n) { background: transparent; border: none; }
  table th, table td { padding: 16px 22px; text-align: left; vertical-align: top; border: none; background: transparent; }
  table th { color: var(--navy); font-size: 22px; font-weight: 700; letter-spacing: 0.04em; border-bottom: 2px solid var(--navy); }
  table td { border-bottom: 1px solid var(--line); }
  table tr:last-child td { border-bottom: none; }
  table td:first-child { white-space: nowrap; }
  blockquote {
    margin: 28px 0 0; padding: 22px 30px; border: none; border-radius: 12px;
    background: var(--panel); color: var(--ink); font-size: 30px; line-height: 1.55;
  }
  blockquote p { margin: 0; }
  footer { color: var(--muted); font-size: 18px; left: 80px; bottom: 26px; }
  section::after { color: var(--muted); font-size: 18px; right: 80px; bottom: 26px; }

  section.lead { place-content: safe center start !important; background: var(--navy); color: #FFFFFF; padding: 0 120px; }
  section.lead h1 { color: #FFFFFF; font-size: 76px; margin-bottom: 24px; }
  section.lead h2 { color: #D6E4F2; font-size: 36px; font-weight: 400; border: none; padding: 0; margin: 0 0 56px; }
  section.lead p { color: #C3D3E4; font-size: 24px; line-height: 1.7; }
  section.lead footer, section.lead::after { display: none; }

  section.stats ul { list-style: none; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 36px 72px; }
  section.stats li { margin: 0; font-size: 26px; color: var(--muted); line-height: 1.45; }
  section.stats li em { display: block; font-size: 68px; line-height: 1.15; margin-bottom: 6px; }

  section.sdg { display: grid; grid-template-columns: 5fr 7fr; grid-template-rows: auto auto auto 1fr; column-gap: 72px; }
  section.sdg > h2 { grid-column: 1 / -1; }
  section.sdg > p.goal { grid-column: 1 / -1; grid-row: 2; }
  section.sdg > h3:nth-of-type(1) { grid-column: 1; grid-row: 3; }
  section.sdg > ul { grid-column: 1; grid-row: 4 / span 2; list-style: none; padding: 0; }
  section.sdg > ul li { margin: 0 0 28px; font-size: 28px; line-height: 1.5; }
  section.sdg > ul li strong { display: block; color: var(--accent); font-size: 44px; line-height: 1.2; margin-bottom: 4px; }
  section.sdg > h3:nth-of-type(2) { grid-column: 2; grid-row: 3; }
  section.sdg > p:not(.goal), section.sdg > blockquote { grid-column: 2; }
  section.sdg > p:not(.goal) { grid-row: 4; }
  section.sdg > blockquote { grid-row: 5; align-self: start; margin-top: 12px; }
  p.goal { color: var(--muted); font-size: 24px; margin: -16px 0 28px; }

  section.figure { padding: 0; background: #FFFFFF; }
  section.dense table { font-size: 25px; }
  section.dense table th, section.dense table td { padding: 13px 20px; }
  section.dense blockquote { font-size: 26px; padding: 18px 26px; margin-top: 22px; }
  section.compact { font-size: 26px; }
  section.compact h3 { margin-top: 6px; }
  section.compact li { margin-bottom: 8px; }
  section.tight table { font-size: 24px; }
  section.tight table th, section.tight table td { padding: 8px 18px; }
  section.chart p { text-align: center; margin: 0; }
---

<!-- _class: lead -->

# 銀行定存電話行銷

## SDGs｜魚骨圖｜六何法 5W1H

KDD Lab 期末專案
資料：UCI Bank Marketing（葡萄牙零售銀行，2008/05–2010/11）

---

<!-- _class: stats -->

## 問題：每通電話成交只有 4.4%

- *41,188* 位客戶次（一位客戶 × 一次行銷活動）
- *11.3%* 每位客戶的成交率
- *4.4%* 每通電話的成交率，約 23 通成交 1 筆
- *4.8% → 52.1%* 2008 年到 2010 年的成交率

> 目標：電訪產能有限時，先打最可能成交的客戶。

---

<!-- _class: dense -->

## 先釐清：年份是最大的干擾

| 年份 | 客戶次 | 成交率 | 前次成功客戶 | 市話占比 | 學生與退休族 |
|---|---:|---:|---:|---:|---:|
| 2008 | 27,690 | *4.8%* | 0.1% | 49.5% | 3.6% |
| 2009 | 11,440 | *19.5%* | 6.0% | 8.2% | 9.8% |
| 2010 | 2,058 | *52.1%* | 31.5% | 18.9% | 23.5% |

> 月份、景氣與通路的差異大多和年份重疊；銀行後期也已縮量並精選名單。成交率上升無法單獨歸因於景氣或銀行策略。

---

<!-- _class: dense -->

## 三、使用到的 SDGs

SDGs 是聯合國 2015 年通過的 2030 永續發展議程，共 17 項目標、169 項細項。本組挑出與「銀行用資料決定先打給誰」最相關的三項。

| SDG | 細項 | 關聯 | 與本專案的連結 |
|---|---|---|---|
| **8** 尊嚴就業與經濟發展 | 8.2 | 主要 | 產能有限時，把電訪集中在較可能成交的客戶 |
| | 8.10 | 間接 | 向既有客戶推定存，不會擴大金融服務覆蓋率 |
| **10** 減少不平等 | 10.3、10.5 | 主要 | 名單排序是差別待遇，需監測各族群被選比例 |
| **1** 消除貧窮 | 1.4 | 間接 | 定存是低風險儲蓄，但沒有收入資料可驗證 |

---

<!-- _class: sdg -->

## SDG 8｜尊嚴就業與經濟發展

<p class="goal">目標：促進持續、包容且永續的經濟成長，以及人人都有充分、有生產力且有尊嚴的工作。</p>

### 對應細項

- **8.2** 透過技術升級與創新提高生產力（主要）
- **8.10** 擴大所有人取得金融服務的管道（間接）

### 與本專案的連結

前 3 通每通成交 5.3%，第 4 通起只剩 2.0%。名單比產能多時，先打排序較前的客戶，能提高每通電話的產出。

> 前 10% 命中 *44.2%*，同批隨機 28.2%；但「前次成功優先」規則也有 43.0%，且前 10% 只涵蓋 15.7% 的成交。

---

<!-- _class: dense tight -->

## SDG 10｜減少不平等（10.3、10.5）

<p class="goal">目標：減少國家內部與國家之間的不平等。細項 10.3 談消除歧視性做法，10.5 談加強金融機構監理。</p>

| 族群 | 占該期名單 | 占模型前 10% | 被選入前 10% 的比例 |
|---|---:|---:|---:|
| 全體 | 100% | 100% | 10.0% |
| 學生與退休族 | 13.9% | 41.5% | *29.9%* |
| 25 歲以下 | 5.9% | 15.1% | *25.8%* |
| 藍領 | 17.9% | 6.3% | *3.5%* |

> 同年內各職業成交率差距小得多（2010 年學生 52.2%、藍領 49.3%）。做法：定期公開各族群被選比例，高齡客戶先確認適合度，尊重拒絕行銷的權利。

---

<!-- _class: sdg -->

## SDG 1｜消除貧窮（間接關聯）

<p class="goal">目標：消除各地一切形式的貧窮。</p>

### 對應細項

- **1.4** 確保所有人，特別是貧窮與弱勢者，平等取得經濟資源與金融服務

### 與本專案的連結

定存是低風險的儲蓄工具，有助於家庭建立應對衝擊的緩衝。但資料沒有收入，客戶也都已有帳戶。

> 依成交機率排序可能更偏向已有存款的人，和 1.4 方向相反；需要收入或資產資料才能主張這項關聯。

---

<!-- _class: tight -->

## 四、魚骨圖怎麼讀

魚頭在右（圖 4-1）寫問題，往左長出原因；魚頭在左（圖 4-2）寫目標，同一位置的大骨就是對應的對策。大骨參考 5M1E 分類，改寫成電話行銷的情境：

| 5M1E 分類 | 本組大骨 | 問的是 |
|---|---|---|
| 料 Material | **客戶名單** | 打給誰 |
| 法 Method | **撥打方式** | 一位客戶打幾次 |
| 機 Machine | **聯絡通路** | 用手機還是市話 |
| 測 Measurement | **事前評分** | 撥打前怎麼挑名單、怎麼評估 |
| 環 Environment | **時間與景氣** | 什麼時期、什麼景氣 |
| 人 Man | **產品與人員** | 賣什麼條件、誰來打 |

---

<!-- _class: figure -->
<!-- _paginate: false -->
<!-- _footer: "" -->

![bg contain](fishbone_cause.png)

---

<!-- _class: dense -->

## 四、原因分析：六根大骨

| 大骨 | 關鍵數據 |
|---|---|
| **客戶名單** | 86.3% 未在先前活動接觸過；前次成功者成交 65.1%，卻只占 3.3% |
| **撥打方式** | 前 3 通每通成交 5.3%，第 4 通起 *2.0%*（次數受結果影響，非因果） |
| **時間與景氣** | 2008 年 *4.8%*、2010 年 52.1%；景氣指標與年份無法分開 |
| **聯絡通路** | 同年比較市話都較低，例如 2008 年市話 3.9%、手機 5.7% |
| **事前評分** | 通話秒數要掛斷後才知道；全猜「不會」也有 88.7% 準確度 |
| **產品與人員** | 存款利率、電訪話術未提供，影響無法驗證（推論） |

---

<!-- _class: chart -->

## 四、佐證：撥打次數與聯絡通路

![w:1060](chart_calls_channel.png)

---

<!-- _class: figure -->
<!-- _paginate: false -->
<!-- _footer: "" -->

![bg contain](fishbone_strategy.png)

---

<!-- _class: dense -->

## 四、原因 → 對策

| 原因 | 對策 | 做法 |
|---|---|---|
| 客戶名單 | **名單排序** | 規則前 10% 命中 43.0%、LDA 44.2%；名單長度依產能決定 |
| 撥打方式 | **撥打上限** | 3 通未成交即停：省 26.5% 通數、少 12.0% 成交 |
| 時間與景氣 | **產能調配** | 依高分名單數量決定撥打量；用校準機率預估成交數 |
| 聯絡通路 | **通路轉換** | 手機優先、收集手機號碼；市話客戶改用 email 邀約 |
| 事前評分 | **事前評分** | 只用撥打前欄位；用 lift、log loss 評估；依時間切分 |
| 產品與人員 | **產品與人員** | 補收利率與話術資料、A/B 測試；依適合度推薦 |

---

<!-- _class: dense -->

## 四、對策的優先順序

| 時程 | 對策 | 理由 |
|---|---|---|
| **立即可做** | 前次成功優先的排序規則、撥打上限 3 通、手機優先 | 不需新資料，規則前 10% 就有 43.0% 命中 |
| **建置系統後** | LDA 排序與機率校準、依產能調配撥打量、監測各族群被選比例 | 模型多約 1 個百分點，並能預估成交數 |
| **需要補資料** | 存款利率與話術的 A/B 測試、收集手機號碼 | 目前資料沒有這些欄位，無法評估 |

> 關鍵要因：高潛力的前次成功客戶只占 3.3%；第 4 通起每通成交率從 5.3% 降到 2.0%。年份差距最大但無法控制，只能用產能調配因應。

---

<!-- _class: dense -->

## 五、六何法 5W1H（1/2）

| 項目 | 銀行的行銷活動 | 本組的專案 |
|---|---|---|
| **Who** 何人 | 葡萄牙零售銀行的電訪團隊，聯絡既有客戶 | 本組；使用者是安排電訪名單的行銷主管 |
| **What** 何事 | 以電話推銷定期存款 | 撥打前預測是否申購、排出順序，並以簡單規則對照 |
| **When** 何時 | 2008/05–2010/11，共 26 個月有紀錄 | 每次撥打前評分；每 250 筆依最新結果重新校準 |

---

<!-- _class: dense -->

## 五、六何法 5W1H（2/2）

| 項目 | 銀行的行銷活動 | 本組的專案 |
|---|---|---|
| **Where** 何地 | 葡萄牙；手機占 63.5%、市話占 36.5% | 電訪名單系統中的排序步驟（設想） |
| **Why** 為何 | 每通成交 4.4%；18.5% 客戶被打 4 次以上 | 銀行已在精選名單，但沒有可重現的評分方式 |
| **How** 如何 | 依名單撥打，未成交再撥 | 只用撥打前欄位，依時間滾動訓練 LDA（下兩頁） |

---

<!-- _class: compact -->

## How：課程探索與最終方法

### 課程探索（hw5–hw7：10% 抽樣、隨機切分）

- **hw5 前處理**：類別編碼、housing 的 unknown 視為 no、年齡裝箱、t-SNE
- **hw6**：資料分割、PCA、兩種特徵選取方法
- **hw7 決策樹**：根節點是就業人數（約等於年份）；拿掉通話秒數後準確度 90.2%，沒有下降

### 最終方法（`Lun/`：全量資料、依時間順序）

- 只用撥打前可知的欄位，unknown 保留為獨立類別
- 不用通話秒數、本次撥打次數、月份、星期與總體經濟指標
- LDA 排序，再用最近的成交結果校準機率

---

<!-- _class: dense -->

## How：模型成效（後段評估，第 32,000 筆起）

| 方法 | 前 10% 命中率 | Lift |
|---|---:|---:|
| 同批隨機撥打 | 28.2% | 1.00 |
| 簡單規則：前次成功 > 曾被聯絡 > 其他 | 43.0% | 1.53 |
| LDA 模型 | *44.2%* | *1.57* |

> 模型前 10% 有 63% 是前次成功客戶，比規則多約 1 個百分點。前 10% 只涵蓋 15.7% 的成交；各 2,000 筆區段 lift 1.40–1.65。

---

## 限制

- 沒有日期、客戶 ID、成本與金額；年份由月份順序推得
- 名單只含銀行已選擇撥打的客戶，無法推論能找到「更多」需求
- 年份、景氣與銀行策略同時變化，無法分開各自的影響
- 評估期成交率 28.2% 高於全期；2008 年只用於訓練，沒有被評估
- 魚骨圖中未附數字的項目是資料定義或小組推論

---

## 小結

1. **先釐清分母與年份**：每通成交只有 4.4%；年份造成的差異最大，因此不做因果推論
2. **SDGs**：8.2 是主要貢獻；10.3、10.5 提醒排序要監測公平；8.10、1.4 只算間接
3. **對策**：先用「前次成功優先」排序並設 3 通上限；模型再多約 1 個百分點，並協助預估產能
