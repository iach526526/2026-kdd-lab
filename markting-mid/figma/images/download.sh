#!/bin/sh
# 下載 HackMD 文件中的圖片到本資料夾
cd "$(dirname "$0")" || exit 1
curl -sSL -o q5_frequency_1.png "https://hackmd.io/_uploads/HkD9k8C1Qe.png"
curl -sSL -o q5_frequency_2.png "https://hackmd.io/_uploads/BJLlrICy7x.png"
curl -sSL -o lift_top20.png "https://hackmd.io/_uploads/ByaR8PRJ7g.png"
curl -sSL -o market_positioning.png "https://hackmd.io/_uploads/Hku37ehgmg.png"
curl -sSL -o wireflow.png "https://hackmd.io/_uploads/r1w4Fl2eQg.png"
curl -sSL -o lifecycle_pricing.jpg "https://hackmd.io/_uploads/Skf_UZheQe.jpg"
curl -sSL -o competitor_price.jpg "https://hackmd.io/_uploads/ByL7z-2lXg.jpg"
curl -sSL -o cost_ovh.png "https://hackmd.io/_uploads/SkJDxKpkmx.png"
magick identify -format "%f %w %h\n" *.png *.jpg
