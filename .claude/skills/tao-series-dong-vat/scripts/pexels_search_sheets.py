"""Tìm clip dọc trên Pexels cho từng cảnh, lưu JSON + contact sheet ảnh thu nhỏ có đánh số để chọn tay.

Cách dùng: .venv/bin/python -I pexels_search_sheets.py <PEXELS_KEY> <cand_dir> [--landscape] "query 1" "query 2" ...
--landscape: tìm clip ngang (slug có tiền tố land_) — hữu ích cho cảnh ngụy trang/động vật hiếm, vì kết quả dọc
thường ít và sai nhãn; khi dùng trong storyboard nhớ đặt crop_x đúng chỗ con vật.
Mỗi query sinh <cand_dir>/<query_slug>.json và <query_slug>.jpg (12 clip, nhãn "số_thứ_tự thời_lượng").
"""
import sys, json, os, io, requests
from PIL import Image, ImageDraw, ImageFont
KEY = sys.argv[1]; OUT = sys.argv[2]; queries = sys.argv[3:]
LANDSCAPE = "--landscape" in queries
queries = [q for q in queries if q != "--landscape"]
font = ImageFont.truetype("/Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo/resource/fonts/BeVietnamPro-Bold.ttf", 22)
for q in queries:
    r = requests.get("https://api.pexels.com/v1/videos/search", params={"query": q, "per_page": 12, "orientation": "landscape" if LANDSCAPE else "portrait"},
                     headers={"Authorization": KEY}, timeout=60).json()
    vids = r.get("videos", [])
    slug = ("land_" if LANDSCAPE else "") + q.replace(" ", "_")
    json.dump(vids, open(f"{OUT}/{slug}.json", "w"))
    W, H, COLS = (240, 135, 4) if LANDSCAPE else (160, 284, 6)
    sheet = Image.new("RGB", (W * COLS, H * (12 // COLS)), "black")
    for i, v in enumerate(vids[:12]):
        try:
            im = Image.open(io.BytesIO(requests.get(v["image"], timeout=30).content)).convert("RGB")
            im = im.resize((W, H))
            d = ImageDraw.Draw(im); d.rectangle([0, 0, 70, 28], fill="black"); d.text((4, 2), f"{i} {v['duration']}s", fill="yellow", font=font)
            sheet.paste(im, ((i % COLS) * W, (i // COLS) * H))
        except Exception as e:
            print("thumb fail", q, i, e)
    sheet.save(f"{OUT}/{slug}.jpg", quality=80)
    print(q, len(vids))
