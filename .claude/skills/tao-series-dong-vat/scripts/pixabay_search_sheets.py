"""Tìm clip trên Pixabay khi Pexels thiếu cảnh, lưu JSON cùng định dạng với pexels_search_sheets.py
(dùng thẳng được trong build_storyboard.py) + contact sheet ảnh thu nhỏ có đánh số để chọn tay.

Cách dùng: .venv/bin/python -I pixabay_search_sheets.py <PIXABAY_KEY> <cand_dir> "query 1" "query 2" ...
Mỗi query sinh <cand_dir>/pxb_<query_slug>.json và .jpg. Tự loại clip gắn tag AI/3D/hoạt hình.
"""
import sys, json, io, requests
from PIL import Image, ImageDraw, ImageFont

BAD_TAGS = ("ai generated", "ai-generated", "3d", "render", "animation", "cartoon", "green screen", "halloween")
key, out, queries = sys.argv[1], sys.argv[2], sys.argv[3:]
font = ImageFont.truetype("/Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo/resource/fonts/BeVietnamPro-Bold.ttf", 20)
for q in queries:
    d = requests.get("https://pixabay.com/api/videos/", params={"key": key, "q": q, "per_page": 40}, timeout=60).json()
    hits = [h for h in d.get("hits", []) if not any(b in h["tags"].lower() for b in BAD_TAGS)][:12]
    vids = [{"id": f"pxb{h['id']}", "duration": h["duration"], "tags": h["tags"],
             "video_files": [{"width": v["width"], "height": v["height"], "link": v["url"]}
                             for v in h["videos"].values() if v.get("url") and v.get("height")]} for h in hits]
    slug = "pxb_" + q.replace(" ", "_")
    json.dump(vids, open(f"{out}/{slug}.json", "w"))
    W, H = 240, 135
    sheet = Image.new("RGB", (W * 4, H * 3))
    for i, h in enumerate(hits):
        try:
            im = Image.open(io.BytesIO(requests.get(h["videos"]["tiny"]["thumbnail"], timeout=30).content)).convert("RGB").resize((W, H))
            dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 120, 24], fill="black"); dr.text((3, 1), f"{i} {h['duration']}s", fill="yellow", font=font)
            sheet.paste(im, ((i % 4) * W, (i // 4) * H))
        except Exception as e:
            print("thumb fail", q, i, e)
    sheet.save(f"{out}/{slug}.jpg", quality=80)
    print(slug, len(vids))
