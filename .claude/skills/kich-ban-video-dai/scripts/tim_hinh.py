"""TAB SONNET — tìm ảnh/clip theo bảng "Hướng dẫn tìm hình" trong kịch bản video dài (contact sheet để chọn).

Chạy từ gốc dự án bằng .venv/bin/python -I:
  tim_hinh.py <cand_dir> pv|pi|ci|nasa "query 1" "query 2" ...
      pv = Pexels clip ngang · pi = Pexels ảnh ngang · ci = Wikimedia Commons · nasa = images.nasa.gov
      -> <cand_dir>/<mode>_<query>.json + .jpg (contact sheet 8 ô, nhãn "số id thời_lượng/kích_thước giấy_phép")
  tim_hinh.py <cand_dir> stack <out.jpg> <sheet1.jpg> <sheet2.jpg> ...   (gộp 4–5 sheet thành 1 ảnh để đọc nhanh)
Commons hay trả 429 nếu gọi dồn: script tự nghỉ 3 giây giữa các query ci.
Sau khi xem sheet và chọn, ghi file chọn (TSV) rồi chạy bang_hinh.py để in bảng link.
"""
import sys, json, io, re, os, time, tomllib, urllib.parse, requests
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
UA = {"User-Agent": "video-research/1.0"}
F = ImageFont.truetype(ROOT + "/resource/fonts/BeVietnamPro-Bold.ttf", 16)
def key(): return tomllib.load(open(ROOT + "/config.toml", "rb"))["app"]["pexels_api_keys"][0]
def slug(q): return re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")
def sheet(items, path, W=320, H=180, C=4):
    rows = (len(items) + C - 1) // C; im = Image.new("RGB", (W * C, H * rows))
    for i, it in enumerate(items):
        try:
            t = Image.open(io.BytesIO(requests.get(it["thumb"], headers=UA, timeout=30).content)).convert("RGB"); t.thumbnail((W, H))
            c = Image.new("RGB", (W, H)); c.paste(t, ((W - t.width) // 2, (H - t.height) // 2)); d = ImageDraw.Draw(c)
            d.rectangle([0, 0, W, 20], fill="black"); d.text((3, 1), f"{i} {it['label']}", fill="yellow", font=F); im.paste(c, ((i % C) * W, (i // C) * H))
        except Exception as e: print("thumb fail", i, e)
    im.save(path, quality=80)
def search(mode, q):
    items = []
    if mode == "pv":
        r = requests.get("https://api.pexels.com/videos/search", params={"query": q, "per_page": 8, "orientation": "landscape", "size": "medium"}, headers={"Authorization": key()}, timeout=60).json()
        for v in r.get("videos", []):
            fs = sorted([f for f in v["video_files"] if f.get("width")], key=lambda f: f["width"])
            hd = next((f for f in fs if f["width"] >= 1920), fs[-1])
            items.append(dict(id=v["id"], page=v["url"], dl=hd["link"], w=hd["width"], h=hd["height"], dur=v["duration"], author=v["user"]["name"], thumb=v["image"], label=f"{v['id']} {v['duration']}s {hd['width']}"))
    elif mode == "pi":
        r = requests.get("https://api.pexels.com/v1/search", params={"query": q, "per_page": 8, "orientation": "landscape"}, headers={"Authorization": key()}, timeout=60).json()
        for p in r.get("photos", []):
            items.append(dict(id=p["id"], page=p["url"], dl=p["src"]["original"] + "?auto=compress&cs=tinysrgb&w=2600", w=p["width"], h=p["height"], author=p["photographer"], thumb=p["src"]["medium"], label=f"{p['id']} {p['width']}"))
    elif mode == "ci":
        time.sleep(3)
        r = requests.get("https://commons.wikimedia.org/w/api.php", headers=UA, timeout=60, params={"action": "query", "format": "json", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 8, "prop": "imageinfo", "iiprop": "size|url|extmetadata", "iiurlwidth": 400, "iiextmetadatafilter": "LicenseShortName|Artist"}).json()
        for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
            ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
            a = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).replace("&amp;", "&").strip()[:60]; lic = m.get("LicenseShortName", {}).get("value", "?")
            items.append(dict(title=p["title"], page=ii["descriptionurl"], dl=ii["url"], w=ii["width"], h=ii["height"], author=a, lic=lic, thumb=ii["thumburl"], label=f"{ii['width']}x{ii['height']} {lic[:14]}"))
    elif mode == "nasa":
        d = requests.get("https://images-api.nasa.gov/search", params={"q": q, "media_type": "image", "page_size": 8}, timeout=60).json()
        for it in d["collection"]["items"][:8]:
            m = it["data"][0]; i = m["nasa_id"]; th = next((l["href"] for l in it.get("links", []) if l.get("rel") == "preview"), None)
            e = urllib.parse.quote(i)
            items.append(dict(nasa_id=i, title=m["title"], desc=m.get("description", "")[:300], page=f"https://images.nasa.gov/details/{e}", dl=f"https://images-assets.nasa.gov/image/{e}/{e}~orig.jpg", thumb=th, label=i[:30]))
    return items
def main():
    out, mode, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    if mode == "stack":
        dst, fs = args[0], args[1:]; ims = [Image.open(f) for f in fs]
        S = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 30 for i in ims)), "gray"); y = 0
        for f, i in zip(fs, ims):
            ImageDraw.Draw(S).text((5, y + 2), os.path.basename(f), fill="white", font=F); S.paste(i, (0, y + 30)); y += i.height + 30
        S.save(dst, quality=75); print(dst); return
    for q in args:
        items = search(mode, q)
        if not items: print(q, 0); continue
        base = f"{out}/{mode}_{slug(q)}"; json.dump(items, open(base + ".json", "w"), ensure_ascii=False, indent=1)
        sheet(items, base + ".jpg"); print(q, len(items), "->", base + ".jpg")
if __name__ == "__main__": main()
