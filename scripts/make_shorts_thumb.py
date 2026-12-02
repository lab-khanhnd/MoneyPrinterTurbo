"""Dựng thumbnail dọc 1080x1920 cho Shorts (CLAUDE.md quy tắc 12).

Bố cục: nhãn series · dòng chữ trắng (l1) · chữ vàng rất to (l2) · ảnh thật nét bo góc ở giữa (nhãn đỏ "ẢNH THẬT · ...")
· hộp đỏ chữ vàng (punch = dòng 2 khung tiêu đề video, không lộ đáp án) · dòng ghi nguồn ảnh nhỏ ở đáy.
Nền là chính ảnh đó phóng to, làm mờ, tối đi.

Cách dùng:
  .venv/bin/python -I scripts/make_shorts_thumb.py storage/thumbs/<series>/cfg.json        # dựng mọi tập
  .venv/bin/python -I scripts/make_shorts_thumb.py storage/thumbs/<series>/cfg.json 12 17  # chỉ vài tập

cfg.json: {"<số tập>": {"img": ảnh gốc, "out": ".../NN-<slug>.thumb.jpg", "ep": "SERIES · #N",
  "l1": "...", "l2": "...", "punch": "... (\\n để xuống dòng)", "tag": "ẢNH THẬT · <NƠI>", "credit": "Ảnh: ... · giấy phép · nguồn",
  "c": [cx, cy] tâm vùng cắt (0-1, mặc định giữa), "ph": chiều cao panel (860 khi punch 1 dòng, 760 khi 2 dòng),
  hoặc "box": [x0, y0, x1, y1] vùng cắt tự chọn (tỉ lệ 0-1)}
Đường dẫn tương đối tính từ thư mục chứa cfg.json; "~" được mở rộng.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "resource/fonts/BeVietnamPro-Black.ttf")
FONT_B = os.path.join(ROOT, "resource/fonts/BeVietnamPro-Bold.ttf")
W, H = 1080, 1920
YEL, RED, WHITE = (255, 214, 0), (226, 18, 26), (255, 255, 255)


def render(cfg, base):
    path = lambda p: os.path.join(base, os.path.expanduser(p))
    src = ImageOps.exif_transpose(Image.open(path(cfg["img"]))).convert("RGB")
    if "box" in cfg:
        b = cfg["box"]
        src = src.crop((int(b[0] * src.width), int(b[1] * src.height), int(b[2] * src.width), int(b[3] * src.height)))
    else:
        ar = 1020 / cfg.get("ph", 860)
        cx, cy = cfg.get("c", [0.5, 0.5])
        w, h = src.width, src.height
        cw, ch = (w, w / ar) if w / h < ar else (h * ar, h)
        x = min(max(cx * w - cw / 2, 0), w - cw)
        y = min(max(cy * h - ch / 2, 0), h - ch)
        src = src.crop((int(x), int(y), int(x + cw), int(y + ch)))
    if src.width < 900:
        print(f"  CẢNH BÁO: vùng ảnh chỉ rộng {src.width}px, phóng to sẽ mờ")
    src = ImageEnhance.Color(ImageEnhance.Contrast(src).enhance(1.12)).enhance(1.15)

    s = H / src.height
    bg = src.resize((int(src.width * s), H), Image.LANCZOS)
    x0 = (bg.width - W) // 2
    bg = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(28))
    canvas = ImageEnhance.Brightness(bg).enhance(0.45)

    pw = W - 60
    ph = int(src.height * pw / src.width)
    py = cfg.get("py", 640)
    panel = src.resize((pw, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw, ph), 36, fill=255)
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rounded_rectangle((30, py + 14, 30 + pw, py + ph + 14), 36, fill=200)
    canvas.paste((0, 0, 0), (0, 0), shadow.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((24, py - 6, 36 + pw, py + ph + 6), 40, fill=WHITE)
    canvas.paste(panel, (30, py), mask)
    d = ImageDraw.Draw(canvas)

    def text_c(y, txt, size, fill, stroke):
        f = ImageFont.truetype(FONT, size)
        while d.textlength(txt, font=f) > W - 70:
            size -= 4
            f = ImageFont.truetype(FONT, size)
        d.text((W / 2, y), txt, font=f, fill=fill, anchor="mt", stroke_width=stroke, stroke_fill=(0, 0, 0))

    f = ImageFont.truetype(FONT_B, 34)
    tw = d.textlength(cfg["ep"], font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 26, 118, W / 2 + tw / 2 + 26, 176), 29, fill=(0, 0, 0))
    d.text((W / 2, 147), cfg["ep"], font=f, fill=WHITE, anchor="mm")

    text_c(215, cfg["l1"], 112, WHITE, 12)
    text_c(345, cfg["l2"], 230, YEL, 16)

    f = ImageFont.truetype(FONT_B, 30)
    d.rounded_rectangle((54, py + 24, 54 + d.textlength(cfg["tag"], font=f) + 36, py + 74), 25, fill=RED)
    d.text((72, py + 49), cfg["tag"], font=f, fill=WHITE, anchor="lm")

    by = py + ph + 70
    txt = cfg["punch"]
    f = ImageFont.truetype(FONT, 92)
    while max(d.textlength(t, font=f) for t in txt.split("\n")) > W - 140:
        f = ImageFont.truetype(FONT, f.size - 4)
    bb = d.multiline_textbbox((W / 2, by), txt, font=f, anchor="ma", align="center", spacing=14)
    half = (bb[2] - bb[0]) / 2
    d.rounded_rectangle((W / 2 - half - 34, bb[1] - 26, W / 2 + half + 34, bb[3] + 30), 26, fill=RED)
    d.multiline_text((W / 2, by), txt, font=f, fill=YEL, anchor="ma", align="center", spacing=14,
                     stroke_width=5, stroke_fill=(90, 0, 0))
    if bb[3] + 30 > H - 100:
        print("  CẢNH BÁO: hộp đỏ chạm dòng ghi nguồn — giảm 'ph'")

    f = ImageFont.truetype(FONT_B, 24)
    d.text((W / 2, H - 70), cfg["credit"], font=f, fill=(210, 210, 210), anchor="mm")

    out = path(cfg["out"])
    canvas.save(out, "JPEG", quality=90, optimize=True)
    print(out, f"{os.path.getsize(out) // 1024} KB")


if __name__ == "__main__":
    cfg_path = sys.argv[1]
    allcfg = json.load(open(cfg_path))
    for k in sys.argv[2:] or list(allcfg):
        render(allcfg[k], os.path.dirname(os.path.abspath(cfg_path)))
