# %% [markdown]
# # 魚骨圖
# 魚頭在右：找原因（問題分析）；魚頭在左：找策略（對策分析）。
# 主軸：事前判斷客戶的申購潛力，重排銀行預定撥打的名單（關係分群為基準，模型須優於規則才採用）。
# 數據來自 bank-additional-full.csv（41,188 位客戶次）；年份由月份回跳切分（資料依日期排序）。
# 圖存到 slide/img/，供 slide/Index.md 使用。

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
    ("樣本特性", ["前兩年申購者不到兩成", "準確度易高估成效"]),
    ("財務資訊", ["無存款餘額資料", "違約欄位 20.9% 未知", "房貸、個貸差異小"]),
    ("關係歷史", ["86.3% 無前次行銷紀錄", "前次成功僅占 3.3%", "最強訊號僅適用少數"]),
    ("時間與景氣", ["各年申購率 4.8%–52.1%", "名單組成逐年改變", "年份與景氣難分開"]),
    ("接觸紀錄", ["通話秒數掛斷後才知道", "撥打次數受結果影響"]),
    ("客戶屬性", ["族群差異隨年度改變", "年齡與職業部分重疊", "部分族群樣本少"]),
]

# 對策只放本組能以現有資料做到，或有資料佐證的建議。
STRATEGY_BONES = [
    ("模型評估", ["以 AUC、lift 評估", "不以準確度評估", "優於分群排序才採用"]),
    ("缺失資訊處理", ["unknown 設為獨立類別", "以申購潛力取代信用"]),
    ("關係分群", ["前次成功者優先", "從未接觸者居中", "曾拒絕者排在最後"]),
    ("同年度比較", ["分年度計算申購率", "滾動式時間驗證", "分年度報告結果"]),
    ("排除洩漏欄位", ["排除通話秒數", "撥打次數不納入模型"]),
    ("族群檢查", ["同年度比較族群", "控制重疊族群", "監測族群差異比率"]),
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
    head_text="難以事前判斷\n哪些客戶\n值得聯繫",
    bones=CAUSE_BONES,
    title="圖 4-1　原因分析（魚頭在右）：為什麼難以事前判斷客戶潛力",
    note="資料：UCI Bank Marketing（41,188 位客戶次，2008/05–2010/11）",
    filename="slide/img/fishbone_cause.png",
    head_colors=("#FBE3E1", "#B03A2E"),
)

draw_fishbone(
    head_side="left",
    head_text="依申購潛力\n重排\n撥打名單",
    bones=STRATEGY_BONES,
    title="圖 4-2　對策分析（魚頭在左）：如何排序撥打名單",
    note="各大骨與圖 4-1 同位置的原因對應",
    filename="slide/img/fishbone_strategy.png",
    head_colors=("#E3F4EA", "#1E7A46"),
)
