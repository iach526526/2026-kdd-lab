# %% [markdown]
# # 魚骨圖
# 魚頭在右：找原因（問題分析）；魚頭在左：找策略（對策分析）。
# 依助教範例：每根大骨兩根小骨，小骨用短詞、不放數字，內容由欄位屬性推得。
# 圖存到 slide/img/，供 slide/Index.md 使用。

# %%
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

plt.rcParams["font.sans-serif"] = [
    "PingFang TC",  # 有 semibold 字重，標籤才能加粗
    "Arial Unicode MS",
    "Heiti TC",
    "SimHei",
]
plt.rcParams["axes.unicode_minus"] = False

# 前三根為上排、後三根為下排，皆由魚尾往魚頭排列；
# 原因圖與對策圖同位置的大骨互相對應。
CAUSE_BONES = [
    ("樣本特性", ["申購者占少數", "準確度容易失真"]),
    ("財務資訊", ["缺少存款餘額", "違約多為未知"]),
    ("關係歷史", ["多數未曾接觸", "前次成功稀少"]),
    ("時間與景氣", ["利率影響存款意願", "月份季節差異"]),
    ("接觸紀錄", ["通話秒數事後才知", "撥打次數受結果影響"]),
    ("客戶屬性", ["職業族群差異", "年齡與職業重疊"]),
]

STRATEGY_BONES = [
    ("模型評估", ["以 AUC 評估", "不以準確度評估"]),
    ("缺失資訊處理", ["unknown 獨立類別", "以申購潛力取代信用"]),
    ("關係群組", ["依忠誠與獲利分群", "各群採對應策略"]),
    ("景氣與時間", ["納入景氣指標", "納入月份特徵"]),
    ("排除洩漏欄位", ["排除通話秒數", "排除本次撥打次數"]),
    ("族群檢查", ["比較各族群名單", "監測族群差異"]),
]

BONE_COLOR = "#7A8290"  # 大骨、小骨同一個中性灰，和範例一樣不以顏色區分
INK = "#222222"

WIDTH = 20
JUNCTIONS = [6.0, 10.4, 14.8]
BONE_HEIGHT = 4.6
BONE_SLANT = 2.6
SUB_LENGTH = 3.0
TEXT_GAP = 0.55  # 文字在橫線上方，要讓開往上斜的大骨
SPINE_START, SPINE_END = 1.3, 16.2


def draw_fishbone(head_side, head_text, bones, title, filename, head_colors):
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
    ax.plot([mx(SPINE_START), mx(SPINE_END)], [0, 0], color=BONE_COLOR, lw=9, zorder=2,
            solid_capstyle="butt")
    tail = [(1.3, 0), (0.35, 1.1), (0.7, 0), (0.35, -1.1)]
    ax.add_patch(Polygon([(mx(x), y) for x, y in tail], color=BONE_COLOR, zorder=2))
    head = [(16.2, -1.9), (18.6, -1.9), (19.7, 0), (18.6, 1.9), (16.2, 1.9)]
    face, edge = head_colors
    ax.add_patch(
        Polygon([(mx(x), y) for x, y in head], facecolor=face, edgecolor=edge, lw=3, zorder=3)
    )
    ax.text(mx(17.75), 0, head_text, ha="center", va="center", fontsize=19,
            fontweight="semibold", color=edge, linespacing=1.5, zorder=4)

    for i, (label, items) in enumerate(bones):
        sign = 1 if i < 3 else -1
        junction = JUNCTIONS[i % 3]
        tip_x, tip_y = junction - BONE_SLANT, sign * BONE_HEIGHT

        # 大骨與類別名稱（純文字，放在骨端外側）
        ax.plot([mx(junction), mx(tip_x)], [0, tip_y], color=BONE_COLOR, lw=3, zorder=2)
        ax.text(mx(tip_x), tip_y + sign * 0.25, label, ha="center",
                va="bottom" if sign > 0 else "top", fontsize=24, fontweight="semibold", color=INK)

        # 小骨：文字放在橫線上方，靠近大骨那一端對齊
        for k, item in enumerate(items):
            y = sign * BONE_HEIGHT * (0.74 - k * 0.36)
            bone_x = junction - BONE_SLANT * abs(y) / BONE_HEIGHT
            ax.plot([mx(bone_x), mx(bone_x - SUB_LENGTH)], [y, y], color=BONE_COLOR, lw=2.2, zorder=1)
            ax.text(mx(bone_x - TEXT_GAP), y + 0.1, item, ha=text_ha,
                    va="bottom", fontsize=17, fontweight="semibold", color=INK)

    ax.text(mx(0.35) if head_side == "right" else 0.35, 6.5, title,
            ha="left", va="center", fontsize=30, fontweight="semibold", color=INK)
    fig.savefig(filename, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# %%
draw_fishbone(
    head_side="right",
    head_text="難以事前判斷\n客戶潛力",
    bones=CAUSE_BONES,
    title="魚骨圖：原因分析",
    filename="slide/img/fishbone_cause.png",
    head_colors=("#FBE3E1", "#B03A2E"),
)

draw_fishbone(
    head_side="left",
    head_text="依申購潛力\n排序名單",
    bones=STRATEGY_BONES,
    title="魚骨圖：對策分析",
    filename="slide/img/fishbone_strategy.png",
    head_colors=("#E3F4EA", "#1E7A46"),
)
