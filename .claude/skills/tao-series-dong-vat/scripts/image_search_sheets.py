"""Tìm ẢNH TĨNH cho cảnh khó (CLAUDE.md quy tắc 7): Pexels Photos + Wikimedia Commons, có contact sheet đánh số,
kèm kích thước + giấy phép + tác giả để ghi nguồn.

Cách dùng (chạy bằng .venv/bin/python -I, từ thư mục gốc dự án):
  search <cand_dir> <pexels|commons> "query 1" "query 2" ...
      -> <cand_dir>/img_<src>_<query>.json + .jpg (12 ảnh, nhãn "số WxH giấy_phép"; ô đỏ = ảnh quá nhỏ cho khung dọc)
  get <cand_dir> <pexels|commons> "<query>" <số> <file_ra.jpg>
      -> tải bản lớn (cao ~2600px) và in dòng ghi nguồn (tác giả, giấy phép) để dán vào mô tả video
  crop <ảnh_vào> <ảnh_ra> <x0> <y0> <x1> <y1>
      -> cắt vùng (tỉ lệ 0-1) thành file mới, để lấy NHIỀU cảnh khác nhau từ 1 ảnh lớn (mặt, toàn thân, chi tiết).
         Cảnh báo nếu vùng cắt cao < 1920px hoặc vùng dọc 9:16 rộng < 1080px (sẽ mờ khi lên khung 1080x1920).
Ảnh "đủ nét" cho khung dọc: chiều cao ≥ 1920px (ảnh ngang thì chiều cao × 9/16 ≥ 1080).
"""
import sys, os, io, json, re, tomllib, requests
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
FONT = ImageFont.truetype(os.path.join(ROOT, "resource/fonts/BeVietnamPro-Bold.ttf"), 18)
UA = {"User-Agent": "shorts-image-research/1.0"}
COMMONS = "https://commons.wikimedia.org/w/api.php"


def pexels_key():
    return tomllib.load(open(os.path.join(ROOT, "config.toml"), "rb"))["app"]["pexels_api_keys"][0]


def slug(q):
    return re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")


def search_pexels(q):
    r = requests.get("https://api.pexels.com/v1/search", params={"query": q, "per_page": 12},
                     headers={"Authorization": pexels_key()}, timeout=60).json()
    return [dict(w=p["width"], h=p["height"], lic="Pexels", author=p["photographer"], page=p["url"],
                 thumb=p["src"]["medium"], big=p["src"]["original"] + "?auto=compress&cs=tinysrgb&h=2600")
            for p in r.get("photos", [])]


def search_commons(q):
    r = requests.get(COMMONS, headers=UA, timeout=60, params={
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:bitmap",
        "gsrnamespace": 6, "gsrlimit": 12, "prop": "imageinfo", "iiprop": "size|url|extmetadata",
        "iiurlwidth": 400, "iiextmetadatafilter": "LicenseShortName|Artist"}).json()
    out = []
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        artist = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).strip()
        out.append(dict(w=ii["width"], h=ii["height"], lic=m.get("LicenseShortName", {}).get("value", "?"),
                        author=artist, page=ii["descriptionurl"], thumb=ii["thumburl"], title=p["title"]))
    return out


def sheet(items, path):
    W, H, COLS = 220, 300, 6
    im = Image.new("RGB", (W * COLS, H * 2), "black")
    for i, it in enumerate(items[:12]):
        try:
            t = Image.open(io.BytesIO(requests.get(it["thumb"], headers=UA, timeout=30).content)).convert("RGB")
            t.thumbnail((W, H)); cell = Image.new("RGB", (W, H), "black"); cell.paste(t, ((W - t.width) // 2, (H - t.height) // 2))
            small = it["h"] < 1920 or it["w"] < 1080  # không phủ nổi khung 1080x1920
            d = ImageDraw.Draw(cell)
            d.rectangle([0, 0, W, 24], fill="red" if small else "black")
            d.text((3, 2), f"{i} {it['w']}x{it['h']} {it['lic'][:12]}", fill="yellow", font=FONT)
            im.paste(cell, ((i % COLS) * W, (i // COLS) * H))
        except Exception as e:
            print("thumb fail", i, e)
    im.save(path, quality=85)


def commons_big(title):
    r = requests.get(COMMONS, headers=UA, timeout=60, params={"action": "query", "format": "json", "titles": title,
                     "prop": "imageinfo", "iiprop": "url|size", "iiurlheight": 2600}).json()
    ii = next(iter(r["query"]["pages"].values()))["imageinfo"][0]
    return ii.get("thumburl") if ii["height"] > 2600 else ii["url"]


def main():
    mode = sys.argv[1]
    if mode == "search":
        out, src, qs = sys.argv[2], sys.argv[3], sys.argv[4:]
        os.makedirs(out, exist_ok=True)
        for q in qs:
            items = (search_pexels if src == "pexels" else search_commons)(q)
            base = os.path.join(out, f"img_{src}_{slug(q)}")
            json.dump(items, open(base + ".json", "w"), ensure_ascii=False, indent=1)
            sheet(items, base + ".jpg")
            print(q, len(items), "->", base + ".jpg")
    elif mode == "get":
        out, src, q, idx, dst = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
        it = json.load(open(os.path.join(out, f"img_{src}_{slug(q)}.json")))[idx]
        url = it["big"] if src == "pexels" else commons_big(it["title"])
        open(dst, "wb").write(requests.get(url, headers=UA, timeout=120).content)
        w, h = Image.open(dst).size
        print(f"saved {dst} {w}x{h}")
        print("GHI NGUỒN:", f"Ảnh: {it['author']} / Pexels" if src == "pexels"
              else f"Ảnh: {it['author']}, {it['lic']}, via Wikimedia Commons ({it['page']})")
    elif mode == "crop":
        src, dst, *box = sys.argv[2:]
        x0, y0, x1, y1 = map(float, box)
        im = Image.open(src); from PIL import ImageOps; im = ImageOps.exif_transpose(im)
        W, H = im.size; c = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))).convert("RGB")
        c.save(dst, quality=95)
        w, h = c.size
        print(f"saved {dst} {w}x{h}")
        if h < 1920 or w < 1080:
            print("CẢNH BÁO: vùng cắt nhỏ cho khung 1080x1920, sẽ mờ — nới rộng vùng cắt hoặc chọn ảnh khác")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
