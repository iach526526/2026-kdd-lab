# %% [markdown]
# # 魚骨圖
# 魚頭在右：找原因（問題分析）；魚頭在左：找策略（對策分析）。
# 原因圖數據來自 bank-additional-full.csv（41,188 筆接觸紀錄），「成交」指客戶申購定存（y = yes）。
# 對策圖的命中率來自 Lun/ 時序 LDA 模型的後段評估（第 32,000 筆之後）。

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
    ("資料與模型", ["通話秒數要掛斷後才知道", "成交僅 11.3%，準確度失真", "景氣變動，舊模型失準"]),
    ("撥打方式", ["打超過 10 次僅 3.1% 成交", "18.5% 客戶被打 4 次以上", "未先排序就依名單撥打"]),
    ("客戶名單", ["96.3% 無前次接觸紀錄", "藍領占 22.5%，成交 6.9%", "學生、退休族只占 6.3%"]),
    ("總體環境", ["就業人數高時成交 4.8%", "Euribor > 4% 時成交 4.8%", "金融海嘯前後需求劇變"]),
    ("聯絡通路", ["市話成交率僅 5.2%", "市話仍占 36.5% 的接觸", "手機號碼未完整建檔"]),
    ("撥打時機", ["5 月占 33.4%，成交 6.4%", "3、9、10、12 月成交 44–51%", "高成交月份只占 4.8%"]),
]

STRATEGY_BONES = [
    ("正確建模", ["排除通話秒數等事後資訊", "改用 log loss、lift 評估", "依時間順序切分驗證"]),
    ("撥打上限", ["同一客戶 3 次未成交即停", "未成交名單冷卻後再聯絡", "省下人力撥打新名單"]),
    ("名單排序", ["接觸前模型排序前 10%", "命中 44.2%（隨機 28.2%）", "前次成功客戶優先 65.1%"]),
    ("動態校準", ["每 250 筆更新機率校準", "結果晚回報仍勝過基準", "追蹤利率與就業指標"]),
    ("通路轉換", ["優先以手機聯絡", "更新客戶手機號碼", "市話客戶改用簡訊邀約"]),
    ("時機調整", ["分散 5 月集中撥打", "高成交月份加碼名單", "依月份設定撥打配額"]),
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
    head_text="電話行銷成交率\n僅 11.3%\n約 23 通成交 1 筆",
    bones=CAUSE_BONES,
    title="圖 4-1　原因分析魚骨圖（魚頭在右）：定存電話行銷為什麼成交率低",
    note="資料來源：UCI Bank Marketing（bank-additional-full.csv，41,188 筆，2008/05–2010/11）；未標數字者為小組推論",
    filename="fishbone_cause.png",
    head_colors=("#FBE3E1", "#B03A2E"),
)

draw_fishbone(
    head_side="left",
    head_text="用更少通話\n成交更多定存",
    bones=STRATEGY_BONES,
    title="圖 4-2　對策分析魚骨圖（魚頭在左）：如何提升定存電話行銷成交率",
    note="各大骨與圖 4-1 同位置的原因一一對應；命中率來自本組時序 LDA 模型後段評估（第 32,000 筆之後）",
    filename="fishbone_strategy.png",
    head_colors=("#E3F4EA", "#1E7A46"),
)
