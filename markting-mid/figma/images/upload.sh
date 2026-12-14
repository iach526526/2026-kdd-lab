#!/bin/sh
# 將圖片上傳到 upload_assets 回傳的 submitUrl（一次性網址，10 分鐘內有效）
cd "$(dirname "$0")" || exit 1
curl -sS -F "file=@q5_frequency_1.png" "https://mcp.figma.com/mcp/upload/37110ba2-793f-4235-9a52-07b0f7cb644b/submit?scaleMode=FIT" &
curl -sS -F "file=@q5_frequency_2.png" "https://mcp.figma.com/mcp/upload/a784b459-6d9f-480a-a8ad-fee490874428/submit?scaleMode=FIT" &
curl -sS -F "file=@lift_top20.png" "https://mcp.figma.com/mcp/upload/d44f83f7-1fae-4cc7-8c42-cf5264272d57/submit?scaleMode=FIT" &
curl -sS -F "file=@market_positioning.png" "https://mcp.figma.com/mcp/upload/5c3e6f48-bbe3-4e06-bc07-bed65077bbd4/submit?scaleMode=FIT" &
curl -sS -F "file=@cost_ovh.png" "https://mcp.figma.com/mcp/upload/e4317931-9aa6-40a2-bc66-0e587af5ca1c/submit?scaleMode=FIT" &
curl -sS -F "file=@wireflow.png" "https://mcp.figma.com/mcp/upload/fb070dc5-79c0-476e-982b-9ecd79d76c93/submit?scaleMode=FIT" &
curl -sS -F "file=@lifecycle_pricing.jpg" "https://mcp.figma.com/mcp/upload/d8c5b6f1-28b1-4ed8-9cf4-b556330e2a7b/submit?scaleMode=FIT" &
curl -sS -F "file=@competitor_price.jpg" "https://mcp.figma.com/mcp/upload/4b6a74a1-4326-4756-83e0-1b447d7228de/submit?scaleMode=FIT" &
wait
