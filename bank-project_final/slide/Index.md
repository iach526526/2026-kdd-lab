---
marp: true
theme: uncover
size: 16:9
paginate: true
lang: zh-TW
class: invert
title: 銀行定存電話行銷：SDGs、魚骨圖與 5W1H
style: |
  h1, h2 { letter-spacing: -0.035em; }
  h1 { font-size: 3em;}
  h2 { font-size: 2.4em; }
  h3, strong { color: #52e0dc; }
  p, li { font-size: 1.1em; line-height: 1.45; }
  code, pre { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
  pre { background: #061019; border: 1px solid #17384d; border-radius: 8px; color: #b8f4d2; padding: 24px; }
  .hljs-string { color: #dc9720; }
  table { background: #0d2232; color: #edf7f7; }
  th, td { background: #0d2232; border-color: #17384d; color: #edf7f7; }
  img { max-height: 560px; object-fit: contain; }
  .two-column { display: grid; grid-template-columns: 0.9fr 1.1fr; gap: 56px; align-items: center; min-height: 650px; }
  .two-column__media { display: flex; align-items: center; justify-content: center; margin-right: 48px; padding: 24px; background: #fff; border-radius: 8px; }
  .two-column__media img { width: 100%; max-height: 900px; margin: 0; padding: 0; background: transparent; }
  .no-wrap { white-space: nowrap; }
  .crg { display: grid; grid-template-columns: 160px 460px 460px; gap: 12px; justify-content: center; margin-top: 28px; }
  .crg .axis-y { grid-row: 1 / 3; display: flex; flex-direction: column; justify-content: space-between; align-items: flex-end; padding-right: 14px; border-right: 2px solid #5A5F68; font-size: 22px; line-height: 1.45; color: #AEB8C2; text-align: right; }
  .crg .axis-y b, .crg .axis-x b { color: #edf7f7; }
  .crg .cell { padding: 16px 20px; background: #0d2232; border: 1px solid #17384d; border-radius: 8px; font-size: 24px; line-height: 1.45; color: #edf7f7; text-align: left; }
  .crg .cell b { display: block; margin-bottom: 4px; font-size: 28px; color: #52e0dc; }
  .crg .cell .cond { display: block; margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid #17384d; font-size: 20px; color: #AEB8C2; }
  .wh { display: grid; grid-template-columns: 130px 1fr; gap: 14px 18px; width: 1060px; margin: 32px auto 0; }
  .wh .k { display: flex; align-items: center; justify-content: center; background: #52e0dc; border-radius: 8px; font-size: 26px; font-weight: 700; color: #061019; }
  .wh .v { padding: 10px 24px; background: #0d2232; border: 1px solid #17384d; border-radius: 8px; font-size: 26px; line-height: 1.5; color: #edf7f7; text-align: left; }
  .crg .axis-x { grid-column: 2 / 4; display: flex; justify-content: space-between; padding-top: 8px; border-top: 2px solid #5A5F68; font-size: 22px; color: #AEB8C2; }
  .fields { width: 1120px; margin: 8px auto 0; text-align: left; }
  .fields ol { margin: 0; padding-left: 1.4em; }
  .fields ol > li { margin-top: 10px; font-size: 27px; font-weight: 700; line-height: 1.45; color: #edf7f7; }
  .fields ul { margin: 2px 0 0; padding-left: 1.2em; }
  .fields ul li { font-size: 23px; font-weight: 400; line-height: 1.5; }
  .fields .col { color: #AEB8C2; }
  .goal { box-sizing: border-box; width: 1160px; margin: 20px auto 0; padding: 12px 24px; border-left: 4px solid #52e0dc; background: #0d2232; font-size: 26px; color: #edf7f7; text-align: left; }
  .data2 { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; width: 1160px; margin: 18px auto 0; }
  .data2 .box { padding: 20px 28px; background: #0d2232; border: 1px solid #17384d; border-radius: 8px; text-align: left; }
  .data2 .box b { display: block; font-size: 30px; color: #52e0dc; }
  .data2 .box .file { display: block; margin-bottom: 8px; font-family: ui-monospace, Menlo, monospace; font-size: 20px; color: #AEB8C2; }
  .data2 ul { margin: 0; padding-left: 1.1em; }
  .data2 li { font-size: 23px; line-height: 1.65; color: #edf7f7; }
---

## 資料探勘概論
第 16 組 - 銀行客戶定存預測
4113060005 謝昕倫 / 4114053104 陳奕其
指導教授：蔡孟勳

---

### 使用資料集
- 葡萄牙銀行的電話行銷活動資料

---

### 資料資訊
- 資料檔：bank-additional.csv
- 4,119 筆紀錄，缺失值以 unknown 標記
- 20 個特徵
  - 名目型 10 個
  - 數值型 10 個
- 1 個目標變數(yes,no)
    - Y:N = 10.9% : 89.1%

<!--
bank-additional.csv 是 UCI 從完整資料隨機抽出的 10%，涵蓋 2008/05–2010/11 的行銷紀錄；順序已打亂，沒有時間順序。本組的前處理、PCA 與特徵選取、決策樹（hw5–hw7）都使用這份資料。
資料沒有空值（NaN），但名目欄位以 "unknown" 表示缺失：25.0% 的資料列至少有一個 unknown。
各欄位 unknown 筆數：違約 803（19.5%）、教育 167、房貸 105、個貸 105、職業 39、婚姻 11。
目標變數：申購（yes）451 筆，占 10.9%；未申購（no）3,668 筆，占 89.1%。
-->

---

### 欄位意涵與組合指標

<div class="fields">
<ol>
  <li>客戶指標
    <ul>
      <li><strong>忠誠度</strong> <span class="col">(poutcome、previous、pdays)</span>：是否曾成交、往來頻率與間隔</li>
      <li><strong>獲利潛力</strong> <span class="col">(job、education、default、loan)</span>：收入能力與財務負擔</li>
      <li><strong>生命階段</strong> <span class="col">(age、job、marital)</span>：學生、在職、退休的儲蓄需求不同</li>
    </ul>
  </li>
  <li>外部驅動因子 (External Drivers)
    <ul>
      <li><strong>景氣環境</strong> <span class="col">(euribor3m、emp.var.rate、cons.conf.idx)</span>：影響存款意願與行銷策略</li>
      <li><strong>行銷時間</strong> <span class="col">(month、day_of_week)</span>：反映季節與活動安排</li>
    </ul>
  </li>
  <li>使用限制
    <ul>
      <li><strong>事後資訊</strong> <span class="col">(duration、campaign)</span>：撥打後才知道，不用於事前判斷</li>
      <li><strong>缺失值</strong> <span class="col">(unknown)</span>：視為獨立類別；違約多為 unknown，無法判斷信用</li>
    </ul>
  </li>
</ol>
</div>

<!--
格式依助教範例：每項為「指標（組成欄位）：意涵」，由欄位定義推得，不做資料運算。
忠誠度與獲利潛力是 CRG 四象限的兩軸，見後面 Customer Relationship Groups 頁。
忠誠度：poutcome 是前次活動結果（success、failure、nonexistent）；previous 是本次活動前的接觸次數；pdays 是距上次聯絡的天數，999 表示從未接觸。
獲利潛力：資料沒有存款或收入欄位，以職業、教育反映收入能力，以違約、個貸反映財務負擔。
生命階段：年齡、職業與婚姻共同決定儲蓄需求，例如學生與退休族。
景氣環境：euribor3m 是三個月期歐元利率、emp.var.rate 是就業變動率、cons.conf.idx 是消費者信心指數；另有物價指數（cons.price.idx）與就業人數（nr.employed）。
事後資訊：資料說明指出通話秒數在撥打前未知、且與結果高度相關，建議預測時不使用；campaign 是本次活動的撥打次數，客戶申購後就不再增加。
-->

---

### 研究背景及動機
- 判斷客戶信用、品質

![bg right fit](./img/what-to-do.webp)

---

### Customer Relationship Groups

<div class="crg">
  <div class="axis-y"><span>高</span><span><b>獲利潛力</b><br>職業、教育<br>違約、個貸</span><span>低</span></div>
  <div class="cell"><b>🦋 Butterflies</b><span class="cond">未曾成交｜管理職、退休、大學學歷</span>把握短期申辦機會</div>
  <div class="cell"><b>💚 True Friends</b><span class="cond">前次成功｜管理職、退休、大學學歷</span>VIP 經營、交叉銷售</div>
  <div class="cell"><b>👤 Strangers</b><span class="cond">未曾成交｜藍領、服務業、有個貸</span>降低接觸成本</div>
  <div class="cell"><b>🐚 Barnacles</b><span class="cond">前次成功｜藍領、服務業、有個貸</span>自動化服務、提高客戶價值</div>
  <div class="axis-x"><span>低</span><span><b>忠誠度</b>　前次結果、先前接觸次數、距上次聯絡天數</span><span>高</span></div>
</div>

<!--
四象限的兩軸是忠誠度（預期關係長短）與獲利潛力，由欄位屬性推得。
忠誠度：前次結果（poutcome）為 success 代表曾經成交、已有往來關係；先前接觸次數（previous）與距上次聯絡天數（pdays，999 表示從未接觸）表示往來頻率與間隔。「未曾成交」包含從未接觸與曾拒絕。
獲利潛力：資料沒有存款或收入欄位，以職業、教育反映收入能力，以違約、個貸反映財務負擔。
每格第二行是對應的欄位條件，第三行是建議行銷策略：Butterflies 把握短期申辦機會；True Friends 以 VIP 經營、交叉銷售；Strangers 降低接觸成本；Barnacles 以自動化服務提高客戶價值。
-->

---

### 三、SDGs

- **SDG 8** 就業與經濟成長：以資料提升金融服務效率
- **SDG 10** 減少不平等：監測名單的族群差異
- **SDG 1** 消除貧窮：推廣低風險儲蓄（間接）

<!--
SDGs 是聯合國 2015 年通過的 2030 永續發展議程，共 17 項目標、169 項細項。
SDG 8：對應 8.2（以技術與創新提高生產力）。
SDG 10：對應 10.3（消除歧視性做法）。期末以「族群差異比率」檢查預測名單。
SDG 1：對應 1.4（讓貧窮與弱勢者取得金融服務）。資料沒有收入，無法驗證成效，只列為間接關聯。
-->

---

![bg contain](./img/fishbone_cause.png)

<!--
魚頭在右寫問題：難以事前判斷客戶潛力。大骨是原因類別，小骨是具體原因，皆由欄位屬性推得。
樣本特性：申購（yes）只占 10.9%，全猜「不申購」也有很高的準確度。
財務資訊：只有違約、房貸、個貸三個是否欄位，沒有存款餘額；違約欄位多為 unknown，無法判斷信用。
關係歷史：pdays 為 999 表示從未接觸，多數客戶屬於此類；前次成功的客戶很少。
時間與景氣：欄位有月份與五項景氣指標（就業變動率、物價指數、消費者信心、三個月 Euribor 利率、就業人數）；利率高低會影響定存的吸引力。
接觸紀錄：通話秒數要掛斷後才知道；本次撥打次數會在客戶申購後停止增加。資料說明也建議預測時不使用通話秒數。
客戶屬性：不同職業的申購意願不同；退休與高齡、學生與年輕族群部分重疊。
-->

---

![bg contain](./img/fishbone_strategy.png)

<!--
魚頭在左寫目標：依申購潛力排序撥打名單。同一位置的大骨，對應原因圖同位置的原因。
模型評估：申購者占少數，以 AUC 與名單前段的申購率評估，不看準確度。
缺失資訊處理：unknown 視為獨立類別；資料無法判斷信用，改以是否申購為目標。
關係群組：依忠誠度與獲利潛力分成四群，各群採用對應的行銷策略；也是期末預測模型的比較基準。
景氣與時間：將景氣指標與月份納入特徵。資料為隨機抽樣、沒有時間順序，模型以分層交叉驗證評估。
排除洩漏欄位：通話秒數與本次撥打次數要撥打後才知道，不納入模型。
族群檢查：比較各職業、年齡層的申購者被選入名單的機會，監測族群差異（對應 SDG 10）。
-->

---

### 五、六何法（5W1H）

<div class="wh">
  <div class="k">Who</div><div class="v">葡萄牙銀行與其客戶；使用者為行銷人員，銀行與客戶受益</div>
  <div class="k">What</div><div class="v">預測客戶是否申購定期存款，依申購潛力排序撥打名單</div>
  <div class="k">Where</div><div class="v">葡萄牙，銀行的定期存款電話行銷活動</div>
  <div class="k">When</div><div class="v">利用 2008–2010 年的行銷紀錄，於每次活動前排序名單</div>
  <div class="k">Why</div><div class="v">降低無效通話成本、提升成交率，並避免名單忽略特定族群</div>
  <div class="k">How</div><div class="v">依關係群組與客戶屬性分析潛力，並以機器學習模型預測申購機率</div>
</div>

<!--
格式依助教範例：每項以一句話描述整個專案。
Who：客戶也是受益者，可減少不必要的來電。
What：在銀行已決定撥打的名單中重排，不是從全體客戶中產生新名單。
Why：只有 10.9% 的客戶申購，多數通話沒有成果。對應 SDG 8（提升金融服務效率）與 SDG 10（監測名單的族群差異）。
How：期中以關係群組與客戶屬性分析潛力；期末建立預測模型，須優於依關係群組排序的名單、且族群差異不超過門檻才採用。通話秒數等撥打後才知道的欄位不納入模型。
-->

---

### 結語

<div class="goal">研究目的：以<strong>忠誠度</strong>與<strong>獲利潛力</strong>判斷客戶品質，將行銷資源用在合適的客戶</div>

<div class="data2">
  <div class="box"><b>資料預期可做到</b>
    <ul>
      <li>以前次結果與接觸紀錄衡量忠誠度</li>
      <li>以職業、教育等欄位推估獲利潛力</li>
      <li>區分四類客戶，採取對應行銷策略</li>
    </ul>
  </div>
  <div class="box"><b>後續工作</b>
    <ul>
      <li>完成資料前處理與特徵工程</li>
      <li>建立模型，預測各群客戶的申購機率</li>
      <li>以交叉驗證評估模型與族群差異</li>
    </ul>
  </div>
</div>

<!--
扣回研究背景「判斷客戶信用、品質」：資料無法直接判斷信用（違約欄位多為 unknown），所以改以忠誠度與獲利潛力描述客戶品質，並對應到 Customer Relationship Groups 四象限。
資料預期可做到：忠誠度來自前次結果、先前接觸次數與距上次聯絡天數；獲利潛力來自職業、教育、違約與個貸；兩軸交叉得到四類客戶，各自採取對應的行銷策略。
後續工作：候選模型為邏輯斯迴歸、決策樹與隨機森林；以 AUC 與名單前段的申購率評估，不看準確度；模型須優於依客戶關係群組排序的名單、且族群差異不超過門檻才採用。
限制：沒有日期、客戶 ID、收入與金額；資料只包含銀行已選擇聯絡的客戶，未被聯絡者的反應不明（選擇偏誤）；景氣與銀行策略同時變化，無法分開各自的影響。
-->
