#!/bin/sh
# 將 src/*.tex 編譯成透明底的 PNG（300 dpi，裁切留白後加 20px 白邊）
cd "$(dirname "$0")/src" || exit 1
for tex in *.tex; do
  name="${tex%.tex}"
  # 含中文（fontspec）的檔案用 xelatex，其餘維持 pdflatex
  engine=pdflatex
  grep -q fontspec "$tex" && engine=xelatex
  $engine -interaction=nonstopmode -halt-on-error "$tex" >/dev/null || { echo "LaTeX failed: $name"; exit 1; }
  pdftoppm -png -r 300 -singlefile "$name.pdf" "$name"
  magick "$name.png" -trim +repage -bordercolor white -border 20 "../$name.png"
  echo "ok: $name.png"
done
