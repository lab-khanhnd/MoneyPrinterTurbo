"""Tạo khung dự án cho 1 video dài 16:9 mới, sao chép bộ dựng của video gần nhất (mặc định storage/voyager-full).

    python3 -I scripts/new_long_video.py <NN> <slug> [--from storage/voyager-full]
    vd: python3 -I scripts/new_long_video.py 03 son-doong

Tạo storage/<slug>-full/ gồm:
  lib.py, vfx.py, fx_nokia.py   bộ hiệu ứng dùng lại (Chapter/scene/TX/CNT/BARS/... — đọc lib.py trước khi viết cảnh)
  chapters.py                   KHUNG RỖNG để viết cảnh cho từng chương (xem chapters_mau.py làm mẫu)
  chapters_mau.py               chapters.py của video nguồn, chỉ để tham khảo
  run.py                        preview|frame|render 1 chương
  tts_all.py                    đọc <slug>-kich-ban.md → giọng Puck-Bac từng chương (ch<N>/audio.mp3 + subtitle.srt)
  assemble.py                   ghép chương + nhạc nền tự nhỏ khi có lời + SRT + mốc chương → ~/Downloads/video-fb/video-dai/NN-slug.mp4
  pex.py, nasa_search.py, nasa_dl.py, patch_gap.py   tìm/tải ảnh Pexels/NASA, chèn khoảng lặng
  thumb/make_thumb.py           thumbnail mẫu 1280x720 (sửa ảnh + chữ)
  assets/, cand/                ảnh đã chọn / ứng viên
Đường dẫn cứng (storage/<cũ>-full, tên file kịch bản, NAME) được đổi sang video mới. TITLES và nhạc trong assemble.py,
ảnh trong make_thumb.py vẫn là của video cũ — phải sửa tay.
"""
import argparse, os, re, shutil, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COPY = ["lib.py", "vfx.py", "fx_nokia.py", "run.py", "tts_all.py", "assemble.py", "pex.py", "nasa_search.py", "nasa_dl.py",
        "patch_gap.py"]

SKELETON = '''"""Cảnh cho từng chương của video {name}. Viết theo mẫu chapters_mau.py; neo mốc thời gian vào câu thoại bằng c.F("cụm từ")."""
import json
from vfx import *
import lib

# Tên chương hiện trên thẻ chương (chương 0 = mở đầu/hook, không có thẻ)
TITLES = {{1: "TÊN CHƯƠNG 1"}}

def P(name, cr, bright=0.40, blur=26, fit=True, **k): return dict(name=name, blur=blur, bright=bright, fit=fit, credit="Ảnh: " + cr, **k)
def X(name, bright=0.40, blur=26, fit=True, **k): return dict(name=name, blur=blur, bright=bright, fit=fit, credit="Ảnh minh hoạ: Pexels", **k)

def ch0(c):
    T = c.F
    # Mỗi câu hook = 1 cảnh riêng, hình đúng nghĩa đen (quy tắc 11). Ví dụ:
    # c.scene(0, X("ten_anh_trong_assets", 0.9, fit=False, blur=0), [TX("CHỮ 3-5 TỪ", 0.3, y=170, size=96, color=GOLD, stroke=6, anim="stamp")], flash=False)
    c.scene(0, "stars", [TX("{name}", 0.3, y=500, size=120, color=WHITE, stroke=7)])

def ch1(c):
    L = c.F
    c.scene(0, "stars", [TX(TITLES[1], 0.2, y=500, size=100, color=WHITE, stroke=6)])

BUILD = {{0: ch0, 1: ch1}}
def make(n):
    init_sprites()
    c = Chapter(n, TITLES.get(n, ""), off=0 if n == 0 else None); BUILD[n](c); c.finalize(); return c
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nn")
    ap.add_argument("slug")
    ap.add_argument("--from", dest="src", default="storage/voyager-full")
    a = ap.parse_args()
    src = os.path.join(ROOT, a.src)
    dst_rel = f"storage/{a.slug}-full"
    dst = os.path.join(ROOT, dst_rel)
    if os.path.exists(dst):
        sys.exit(f"{dst_rel} đã tồn tại — không ghi đè.")
    os.makedirs(f"{dst}/assets"); os.makedirs(f"{dst}/cand"); os.makedirs(f"{dst}/thumb")
    src_rel = os.path.relpath(src, ROOT)
    old_md = None
    for f in COPY:
        p = os.path.join(src, f)
        if not os.path.exists(p):
            print("bỏ qua (không có):", f); continue
        s = open(p).read().replace(src_rel, dst_rel)
        if f == "tts_all.py":
            m = re.search(r'open\("([^"]+-kich-ban\.md)"\)', s)
            if m:
                old_md = m.group(1); s = s.replace(old_md, f"{a.slug}-kich-ban.md")
        if f == "assemble.py":
            s = re.sub(r'NAME = "[^"]*"', f'NAME = "{a.nn}-{a.slug}"', s)
            s = s.replace('TITLES = [', '# TODO: sửa TITLES (tên chương cho mốc mô tả) và các đoạn nhạc `pieces` bên dưới\nTITLES = [', 1)
        open(f"{dst}/{f}", "w").write(s)
    if os.path.exists(f"{src}/chapters.py"):
        shutil.copy(f"{src}/chapters.py", f"{dst}/chapters_mau.py")
    open(f"{dst}/chapters.py", "w").write(SKELETON.format(name=a.slug.upper().replace("-", " ")))
    if os.path.exists(f"{src}/thumb/make_thumb.py"):
        s = open(f"{src}/thumb/make_thumb.py").read().replace(src_rel, dst_rel)
        open(f"{dst}/thumb/make_thumb.py", "w").write(s)
    print(f"Đã tạo {dst_rel}/ (nguồn {src_rel}).")
    print(f"- Kịch bản cần có: {a.slug}-kich-ban.md ở gốc dự án (định dạng: .claude/skills/kich-ban-video-dai/references/kich-ban-mau.md)")
    print(f"- File xuất: ~/Downloads/video-fb/video-dai/{a.nn}-{a.slug}.mp4")
    print("- Việc tiếp: tts_all.py → viết chapters.py → run.py preview/render từng chương → assemble.py → thumbnail.")


if __name__ == "__main__":
    main()
