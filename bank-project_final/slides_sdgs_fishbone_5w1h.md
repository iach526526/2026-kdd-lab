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
  section.sdg > h3:nth-of-type(1) { grid-column: 1; grid-row: 2; }
  section.sdg > ul { grid-column: 1; grid-row: 3 / span 2; list-style: none; padding: 0; }
  section.sdg > ul li { margin: 0 0 28px; font-size: 28px; line-height: 1.5; }
  section.sdg > ul li strong { display: block; color: var(--accent); font-size: 44px; line-height: 1.2; margin-bottom: 4px; }
  section.sdg > h3:nth-of-type(2) { grid-column: 2; grid-row: 2; }
  section.sdg > p, section.sdg > blockquote { grid-column: 2; }
  section.sdg > p { grid-row: 3; }
  section.sdg > blockquote { grid-row: 4; align-self: start; margin-top: 12px; }

  section.figure { padding: 0; background: #FFFFFF; }
  section.dense table { font-size: 25px; }
  section.dense table th, section.dense table td { padding: 13px 20px; }
---

<!-- _class: lead -->

# 銀行定存電話行銷

## SDGs｜魚骨圖｜六何法 5W1H

KDD Lab 期末專案
資料：UCI Bank Marketing（葡萄牙零售銀行，2008/05–2010/11）

---

<!-- _class: stats -->

## 問題：平均 23 通電話才成交 1 筆定存

- *41,188* 筆客戶接觸紀錄，涵蓋金融海嘯前後
- *11.27%* 成交率，共 4,640 筆申購定存
- *約 10.6 萬通* 電話，平均 23 通成交 1 筆
- *18.5%* 的客戶被打了 4 次以上

> 目標：在撥打之前，就找出最可能申購的客戶。

---

## 三、使用到的 SDGs

| SDG | 對應細項 | 與本專案的連結 |
|---|---|---|
| **8** 尊嚴就業與經濟發展 | 8.2、8.10 | 用模型排序名單，提升電訪人力的生產力 |
| **1** 消除貧窮 | 1.4、1.5 | 推廣低風險儲蓄，提升面對經濟衝擊的韌性 |
| **10** 減少不平等 | 10.2 | 讓需求高、卻較少被接觸的族群獲得適合的服務 |

---

<!-- _class: sdg -->

## SDG 8｜尊嚴就業與經濟發展

### 對應細項

- **8.2** 透過技術升級與創新提高生產力
- **8.10** 擴大所有人取得銀行與金融服務的管道

### 與本專案的連結

電話行銷是人力密集的工作：約 10.6 萬通電話才換到 4,640 筆定存。先打模型排序較前面的客戶，同樣的人力可以接觸到更多真正有需求的人。

> 只撥模型排序前 10%，命中率 *44.2%*；隨機撥打是 28.2%，約 1.57 倍。

---

<!-- _class: sdg -->

## SDG 1｜消除貧窮

### 對應細項

- **1.4** 確保所有人都能平等取得經濟資源與金融服務
- **1.5** 提升弱勢者面對經濟衝擊的韌性

### 與本專案的連結

定期存款是低風險的儲蓄工具，能幫助家庭建立應對經濟衝擊的緩衝。這份資料剛好涵蓋 2008 年金融海嘯前後。

> 就業人數低的時期成交率 *24.5%*，就業人數高的時期只有 4.8%；景氣不穩時，安全儲蓄的需求可能更高。

---

<!-- _class: sdg -->

## SDG 10｜減少不平等

### 對應細項

- **10.2** 促進所有人的經濟融合，不因年齡或其他身分而被排除

### 與本專案的連結

成交率最高的是學生（*31.4%*）和退休族（*25.2%*），合計卻只占撥打名單的 6.3%，名單集中在 30–49 歲的上班族。

> 注意：模型用到年齡與職業欄位，要監測是否系統性排除特定族群，也要避免對退休族過度推銷。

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
| **客戶名單** | 96.3% 無前次接觸紀錄；藍領占名單 22.5%，成交率僅 *6.9%* |
| **撥打方式** | 打 1 次成交率 13.0%，超過 10 次只剩 *3.1%* |
| **撥打時機** | 5 月占 33.4% 撥打量，成交率僅 *6.4%*；3、9、10、12 月達 44–51% |
| **聯絡通路** | 市話成交率 *5.2%*，手機 14.7%；市話仍占 36.5% 的接觸 |
| **總體環境** | 就業人數高、Euribor 利率高於 4% 時，成交率都只有 *4.8%* |
| **資料與模型** | 通話秒數要掛斷後才知道；全猜「不會申購」準確度也有 88.7% |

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
| 客戶名單 | **名單排序** | 先打模型排序前 10%；前次成功客戶（成交率 65.1%）優先 |
| 撥打方式 | **撥打上限** | 3 次未成交就停（第 4 次成交率剩 9.4%），人力改打新名單 |
| 撥打時機 | **時機調整** | 分散 5 月的集中撥打，在高成交月份加碼名單 |
| 聯絡通路 | **通路轉換** | 優先用手機聯絡，更新手機號碼，市話客戶改用簡訊邀約 |
| 總體環境 | **動態校準** | 每 250 筆依最新結果重新校準機率 |
| 資料與模型 | **正確建模** | 排除事後資訊；用 log loss、lift 評估；依時間順序切分 |

---

<!-- _class: dense -->

## 五、六何法 5W1H（1/2）

| 項目 | 內容 |
|---|---|
| **Who** 何人 | 行銷方：葡萄牙零售銀行的電話行銷團隊<br>成交率最高的客戶：前次行銷成功者 65.1%、學生 31.4%、退休族 25.2% |
| **What** 何事 | 銀行以電話推銷定期存款；本組在撥打前預測客戶是否申購，排出撥打順序 |
| **When** 何時 | 資料期間 2008/05–2010/11；預測必須在撥打前，所以不能用通話秒數<br>5 月成交率 6.4%，3、9、10、12 月達 44–51%；星期幾差異很小 |

---

<!-- _class: dense -->

## 五、六何法 5W1H（2/2）

| 項目 | 內容 |
|---|---|
| **Where** 何地 | 葡萄牙，總體經濟指標來自葡萄牙央行<br>手機占 63.5%（成交率 14.7%），市話占 36.5%（成交率 5.2%） |
| **Why** 為何 | 成交率只有 11.27%，平均 23 通成交 1 筆<br>18.5% 的客戶被打 4 次以上，浪費人力也影響客戶觀感 |
| **How** 如何 | 前處理 → 降維與特徵選取 → 決策樹 → 時序模型 → 落地建議（下一頁） |

---

## How：從資料到行動

1. **前處理（hw5）**：類別編碼、保留 unknown、年齡裝箱、t-SNE
2. **降維與切分（hw6）**：資料分割、PCA、兩種特徵選取方法
3. **決策樹（hw7）**：可解釋的規則；發現通話秒數主導分類，事前預測必須排除
4. **時序 LDA 模型**：只用撥打前可知的欄位，依時間滾動訓練並定期校準
5. **落地建議**：名單排序、撥打上限、手機優先、依月份分配撥打量

---

## How：時序模型成效

後段評估：第 32,000 筆之後，共 9,188 筆

| 指標 | 時序 LDA 模型 | 對照 |
|---|---|---|
| 排序前 10% 命中率 | *44.2%* | 隨機撥打 28.2% |
| Lift | *1.57* | 1.00 |
| Log loss（越低越好） | *0.487* | 基準 0.512 |
| 成交結果晚 1,000 筆才回報 | 三個版本仍勝過基準 | — |

---

## 限制

- 資料沒有確切日期與客戶 ID，以列的順序代表時間
- 沒有成本與金額資料，無法直接換算獲利
- 後段評估期整體成交率 28.2%，高於全期平均，命中率要跟同期的隨機撥打比較
- 魚骨圖中沒有附數字的項目（例如「手機號碼未完整建檔」）為小組推論
