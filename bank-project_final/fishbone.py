# %% [markdown]
# # 魚骨圖
# 魚頭在右：找原因（問題分析）；魚頭在左：找策略（對策分析）。
# 原因圖數據來自 bank-additional-full.csv：41,188 筆，每筆是一位客戶在一次行銷活動中的結果（客戶次），
# 「成交」指申購定存（y = yes）；通數以 campaign 加總（105,754 通）。資料依日期排序，年份由月份回跳切分。
# 對策圖的命中率來自 Lun/ 時序 LDA 模型的後段評估（第 32,000 筆之後），每 250 筆取排序前 10%。

# %%
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

plt.rcParams["font.sans-serif"] = [
    "Arial Unicode MS",
    "PingFang TC",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False

# 前三根為上排、後三根為下排，皆由魚尾往魚頭排列；
# 原因圖與對策圖同位置的大骨互相對應。
CAUSE_BONES = [
    ("事前評分", ["通話秒數要掛斷後才知道", "全猜不會也有 88.7% 準確度", "缺少撥打前的名單評分"]),
    ("撥打方式", ["第 4 通起每通成交 2.0%", "前 3 通每通成交 5.3%", "18.5% 客戶被打 4 次以上"]),
    ("客戶名單", ["86.3% 未在先前活動接觸過", "前次成功者僅占 3.3%", "藍領占 22.5%，成交 6.9%"]),
    ("產品與人員", ["未提供存款利率與期限", "未記錄電訪人員與話術", "重複來電可能影響觀感"]),
    ("聯絡通路", ["同年比較，市話成交率較低", "2008 年市話 3.9%、手機 5.7%", "2008 年 5–6 月全用市話"]),
    ("時間與景氣", ["2008 年占 67%，成交 4.8%", "2010 年升至 52.1%", "量大的月份成交率較低"]),
]

STRATEGY_BONES = [
    ("事前評分", ["只用撥打前可知的欄位", "用 lift、log loss 評估", "依時間順序切分驗證"]),
    ("撥打上限", ["第 3 通未成交即停", "省 26.5% 通數、少 12.0% 成交", "省下的通數改打高分名單"]),
    ("名單排序", ["前次成功優先：命中 43.0%", "LDA 模型：命中 44.2%", "依電訪產能決定名單長度"]),
    ("產品與人員", ["補收存款利率與話術資料", "以 A/B 測試比較話術", "依適合度推薦，不過度推銷"]),
    ("通路轉換", ["優先以手機聯絡", "收集客戶手機號碼", "市話客戶改用 email 邀約"]),
    ("產能調配", ["依高分名單數量決定撥打量", "量大時先打高分客戶", "以校準機率預估成交數"]),
]

BONE_COLORS = ["#4E79A7", "#F28E2B", "#59A14F", "#B07AA1", "#E15759", "#76B7B2"]

WIDTH = 20
JUNCTIONS = [6.0, 10.4, 14.8]
BONE_HEIGHT = 4.6
BONE_SLANT = 2.6
SUB_LENGTH = 3.3
TEXT_GAP = 0.55  # 文字在橫線上方，要讓開往上斜的大骨
SPINE_START, SPINE_END = 1.3, 16.2


def draw_fishbone(head_side, head_text, bones, title, note, filename, head_colors):
    """以魚頭在右的座標繪製，head_side="left" 時左右鏡像。"""

    def mx(x):
        return WIDTH - x if head_side == "left" else x

    # 小骨文字往遠離魚頭的方向延伸，所以對齊靠近大骨的那一端
    text_ha = "left" if head_side == "left" else "right"

    fig, ax = plt.subplots(figsize=(18, 10))
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(-6.4, 6.9)
    ax.axis("off")

    # 主骨、魚尾、魚頭
    ax.plot([mx(SPINE_START), mx(SPINE_END)], [0, 0], color="#333333", lw=4, zorder=2)
    tail = [(1.3, 0), (0.35, 1.1), (0.7, 0), (0.35, -1.1)]
    ax.add_patch(Polygon([(mx(x), y) for x, y in tail], color="#333333", zorder=2))
    head = [(16.2, -1.9), (18.6, -1.9), (19.7, 0), (18.6, 1.9), (16.2, 1.9)]
    face, edge = head_colors
    ax.add_patch(
        Polygon([(mx(x), y) for x, y in head], facecolor=face, edgecolor=edge, lw=2.5, zorder=3)
    )
    ax.text(mx(17.7), 0, head_text, ha="center", va="center", fontsize=16,
            fontweight="bold", color=edge, linespacing=1.5, zorder=4)

    for i, (label, items) in enumerate(bones):
        sign = 1 if i < 3 else -1
        junction = JUNCTIONS[i % 3]
        tip_x, tip_y = junction - BONE_SLANT, sign * BONE_HEIGHT
        color = BONE_COLORS[i]

        # 大骨與類別標籤
        ax.plot([mx(junction), mx(tip_x)], [0, tip_y], color="#444444", lw=2.2, zorder=2)
        ax.text(
            mx(tip_x), tip_y + sign * 0.15, label,
            ha="center", va="bottom" if sign > 0 else "top",
            fontsize=15, fontweight="bold", color="#222222",
            bbox=dict(boxstyle="round,pad=0.4", facecolor=color + "33", edgecolor=color, lw=2),
        )

        # 小骨：文字放在橫線上方，靠近大骨那一端對齊
        for k, item in enumerate(items):
            y = sign * BONE_HEIGHT * (0.82 - k * 0.25)
            bone_x = junction - BONE_SLANT * abs(y) / BONE_HEIGHT
            ax.plot([mx(bone_x), mx(bone_x - SUB_LENGTH)], [y, y], color=color, lw=1.6, zorder=1)
            ax.text(mx(bone_x - TEXT_GAP), y + 0.08, item, ha=text_ha,
                    va="bottom", fontsize=12.5, color="#222222")

    ax.text(WIDTH / 2, 6.45, title, ha="center", va="center", fontsize=19, fontweight="bold")
    ax.text(WIDTH / 2, -6.05, note, ha="center", va="center", fontsize=11.5, color="#666666")
    fig.savefig(filename, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# %%
draw_fishbone(
    head_side="right",
    head_text="電話行銷效率低\n每通成交 4.4%\n約 23 通成交 1 筆",
    bones=CAUSE_BONES,
    title="圖 4-1　原因分析魚骨圖（魚頭在右）：定存電話行銷為什麼效率低",
    note="資料：UCI Bank Marketing（bank-additional-full.csv，41,188 位客戶次，2008/05–2010/11）；年份依月份順序切分；未標數字者為資料定義或小組推論",
    filename="fishbone_cause.png",
    head_colors=("#FBE3E1", "#B03A2E"),
)

draw_fishbone(
    head_side="left",
    head_text="把電訪產能\n集中在較可能\n成交的客戶",
    bones=STRATEGY_BONES,
    title="圖 4-2　對策分析魚骨圖（魚頭在左）：如何把電訪產能用在對的客戶",
    note="各大骨與圖 4-1 同位置的原因對應；命中率為本組模型後段評估（第 32,000 筆起）每 250 筆取排序前 10% 的結果",
    filename="fishbone_strategy.png",
    head_colors=("#E3F4EA", "#1E7A46"),
)
