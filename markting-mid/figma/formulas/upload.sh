#!/bin/sh
# 將 PNG 上傳到 upload_assets 回傳的 submitUrl（一次性網址，10 分鐘內有效）
cd "$(dirname "$0")" || exit 1
curl -sS -F "file=@eq01_weight.png" "https://mcp.figma.com/mcp/upload/b6fb8c7a-4e12-461d-98bb-bfa6d38b424c/submit?scaleMode=FIT" &
curl -sS -F "file=@eq02_weight_male.png" "https://mcp.figma.com/mcp/upload/5b3c6061-0f7d-4969-8716-5763a6e396ce/submit?scaleMode=FIT" &
curl -sS -F "file=@eq03_weight_female.png" "https://mcp.figma.com/mcp/upload/7cc7bac1-2e6b-4588-8d34-b6ea8b129a66/submit?scaleMode=FIT" &
curl -sS -F "file=@eq04_support.png" "https://mcp.figma.com/mcp/upload/a051aa8b-6464-457c-8de0-54d198f8fd08/submit?scaleMode=FIT" &
curl -sS -F "file=@eq05_confidence.png" "https://mcp.figma.com/mcp/upload/6adac46f-9f65-4102-8ead-c0aeab559811/submit?scaleMode=FIT" &
curl -sS -F "file=@eq06_lift.png" "https://mcp.figma.com/mcp/upload/9669ad34-c8bd-4e25-9d61-b20b6d98e00f/submit?scaleMode=FIT" &
curl -sS -F "file=@eq07_subscribers.png" "https://mcp.figma.com/mcp/upload/5eb1ea1d-847c-43b1-834b-3aaed0f1d44d/submit?scaleMode=FIT" &
curl -sS -F "file=@eq08_initial_users.png" "https://mcp.figma.com/mcp/upload/e6b1c15c-c408-4c65-9cd1-04f68d7dd719/submit?scaleMode=FIT" &
curl -sS -F "file=@eq09_first_year_revenue.png" "https://mcp.figma.com/mcp/upload/c9852cfd-390c-4571-a1c2-834340bdd9d3/submit?scaleMode=FIT" &
wait
