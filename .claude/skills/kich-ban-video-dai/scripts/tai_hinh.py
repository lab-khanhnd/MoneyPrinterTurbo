"""TAB SONNET — tải toàn bộ ảnh/clip đã chọn sẵn trong kịch bản video dài (bảng "Danh sách ảnh/clip" có cột Link).

  tai_hinh.py <slug>-kich-ban.md <thư_mục_assets> [tên_file ...]
Đọc mọi dòng bảng dạng  | `ten.jpg` | ... | [trang](...) · [tải](URL) | ...  rồi tải URL về assets/ten.*.
- Bỏ qua file đã có. Commons: User-Agent riêng + nghỉ 3 giây/file (tránh 429), gặp 429 thì chờ tăng dần 30→180 giây; vẫn lỗi thì chạy lại sau ít phút (file đã có được bỏ qua).
- File .tif/.tiff hoặc .png được đổi sang .jpg theo tên trong bảng. In kích thước để kiểm ảnh < 1920 px ngang.
"""
import sys, os, re, time, io, requests
from PIL import Image
md, out, only = sys.argv[1], sys.argv[2], set(sys.argv[3:])
os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "video-asset-download/1.0 (personal project)"}
rows = re.findall(r"^\|\s*`([^`]+)`\s*\|.*?\[tải\]\((\S+?)\)", open(md, encoding="utf-8").read(), re.M)
print(len(rows), "dòng có link")
for name, url in rows:
    if only and name not in only: continue
    dst = os.path.join(out, name)
    if os.path.exists(dst): print("có rồi", name); continue
    for k in range(6):
        r = requests.get(url, headers=UA, timeout=300)
        if r.status_code == 429: print(f"429, chờ {30*(k+1)}s", name); time.sleep(30 * (k + 1)); continue
        break
    if r.status_code != 200: print("LỖI", r.status_code, name, url); continue
    if name.endswith(".mp4"):
        open(dst, "wb").write(r.content); print("ok", name, len(r.content) // 1024, "KB")
    else:
        im = Image.open(io.BytesIO(r.content))
        if im.mode not in ("RGB", "L"): im = im.convert("RGB")
        im.save(dst, quality=95) if dst.lower().endswith((".jpg", ".jpeg")) else open(dst, "wb").write(r.content)
        w, h = im.size; print("ok", name, f"{w}x{h}", "  <-- NHỎ hơn 1920 ngang" if w < 1920 else "")
    if "wikimedia" in url: time.sleep(3)
