"""Ghép phụ đề nảy + nhạc nền + khung tiêu đề hook cố định phía trên (bước 4 của quy trình "cảnh quay chọn tay").

Cách dùng (chạy từ thư mục gốc dự án):
    .venv/bin/python -I finalize_with_title.py <task_dir> <bgm_file.mp3> "<DÒNG 1 TRẮNG>" "<DÒNG 2 ĐỎ>" \
        [--highlight "từ khoá 1|từ khoá 2"] [--cuts storyboard.json] \
        [--episode "NGỘ NHẬN VỀ CHÓ · #1"] [--source "Nguồn: ..."]

- Nhạc nền tự nhỏ xuống khi có lời đọc và to lên ở khoảng lặng (sidechain ducking).
- --highlight: cụm từ tô vàng trong phụ đề (số trong phụ đề luôn tự tô vàng). Câu phụ đề đầu tiên chứa
  mỗi cụm có thêm tiếng "ding" (cách nhau ≥ 4 giây).
- --cuts: storyboard.json của build_storyboard.py — thêm tiếng whoosh nhẹ ở các điểm chuyển cảnh.
- --episode: nhãn nhỏ phía trên khung tiêu đề. --source: dòng nguồn nhỏ phía dưới khung tiêu đề.
  Cả hai chỉ hiện từ giây --meta-delay (mặc định 3) để 3 giây đầu khung hình gọn, chỉ còn 2 dòng tiêu đề
  (Studio 2026-10-26: video đầu khung kín chữ có "Stayed to watch" chỉ ~28%).
- Dòng 2 nên GỢI TÒ MÒ, không nói trước đáp án (vd "AI BỊA RA CON SỐ NÀY?" thay vì "SAI HOÀN TOÀN!").
- --reuse-sub: dùng lại final-sub.mp4 (bản đã có phụ đề + nhạc, được giữ lại sau mỗi lần render) để chỉ đổi
  tiêu đề/SFX trong ~1 phút thay vì render phụ đề lại ~10 phút.

SFX trong resource/sfx/ do ffmpeg tự tổng hợp (không có bản quyền bên thứ ba).
Ffmpeg cài trên máy không có drawtext, nên chữ được vẽ bằng PIL thành PNG rồi overlay.
"""
import sys, os, json, subprocess, argparse, re
PROJECT_DIR = "/Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo"
sys.path.insert(0, PROJECT_DIR); os.chdir(PROJECT_DIR)
from PIL import Image, ImageDraw, ImageFont
from app.models.schema import VideoParams
from app.services import video as video_service, subtitle as subtitle_service

ap = argparse.ArgumentParser()
ap.add_argument("task_dir"); ap.add_argument("bgm"); ap.add_argument("line1"); ap.add_argument("line2")
ap.add_argument("--highlight", default=""); ap.add_argument("--cuts", default="")
ap.add_argument("--episode", default=""); ap.add_argument("--source", default="")
ap.add_argument("--meta-delay", type=float, default=3.0); ap.add_argument("--reuse-sub", action="store_true")
# CLAUDE.md mục 8: phụ đề từng cụm (karaoke), từ khoá rung, hook 3 giây (chỉnh màu + vòng tròn đỏ + mũi tên), SFX bass drop/beep/glitch.
ap.add_argument("--word-subs", action="store_true"); ap.add_argument("--shake", action="store_true")
ap.add_argument("--hook-fx", default="", help="x,y (0-1) tâm vòng tròn đỏ ở khung hình đầu, vd 0.83,0.49")
ap.add_argument("--hook-end", type=float, default=3.0)  # vòng tròn đỏ chỉ hiện trong cảnh đầu
ap.add_argument("--bassdrop", action="store_true"); ap.add_argument("--glitch-every", type=int, default=0)
a = ap.parse_args()
T = a.task_dir
highlights = [h.strip() for h in a.highlight.split("|") if h.strip()]

def probe_duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).strip())

reuse = a.reuse_sub and os.path.exists(f"{T}/final-sub.mp4")
# 1) Nhạc nền đã ducking: ~0.3 ở khoảng lặng, tự hạ còn ~0.2 khi có giọng đọc (đã đo trên video mẫu chó).
voice_dur = probe_duration(f"{T}/audio.mp3")
bgm_path = a.bgm if os.path.isabs(a.bgm) else f"{PROJECT_DIR}/resource/songs/{a.bgm}"
ducked = f"{T}/bgm-ducked.wav"
if not reuse: subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", bgm_path, "-i", f"{T}/audio.mp3",
    "-filter_complex",
    f"[0:a]atrim=0:{voice_dur:.3f},asetpts=PTS-STARTPTS,volume=0.3,aformat=channel_layouts=stereo[b];"
    "[1:a]aformat=channel_layouts=stereo[k];"
    "[b][k]sidechaincompress=threshold=0.1:ratio=2:attack=20:release=250[out]",
    "-map", "[out]", "-ar", "44100", ducked], check=True)

sub_for_render = f"{T}/subtitle.srt"
if a.word_subs:
    norm0 = lambda t: re.sub(r"\s+", " ", t.lower())
    def fmt(t):
        ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    def parse(t):
        hh, mm, rest = t.split(":"); ss, ms = rest.split(","); return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000
    out, n = [], 1
    for _, se, text in subtitle_service.file_to_subtitles(f"{T}/subtitle.srt"):
        t0, t1 = [parse(x) for x in se.split(" --> ")]
        words = text.split(); chunks = []; i = 0
        while i < len(words):
            took = False
            for L in range(min(5, len(words) - i), 1, -1):   # cụm highlight giữ nguyên 1 khối
                ph = " ".join(words[i:i + L])
                if any(norm0(h) == norm0(ph).strip(" ,.?!") for h in highlights):
                    chunks.append(ph); i += L; took = True; break
            if took: continue
            chunks.append(" ".join(words[i:i + 2])); i += 2
        total = sum(len(c) for c in chunks) or 1; cur = t0
        for c in chunks:
            d = (t1 - t0) * len(c) / total
            out.append(f"{n}\n{fmt(cur)} --> {fmt(cur + d)}\n{c}\n"); n += 1; cur += d
    sub_for_render = f"{T}/subtitle-words.srt"
    open(sub_for_render, "w", encoding="utf-8").write("\n".join(out))

p = json.load(open(f"{T}/script.json"))["params"]
params = VideoParams(**{k: v for k, v in p.items() if k in VideoParams.model_fields})
params.subtitle_animation = "pop_spring"; params.font_size = 46
params.subtitle_position = "custom"; params.custom_position = 80.0
params.bgm_type = "custom"; params.bgm_file = a.bgm; params.bgm_volume = 1.0  # âm lượng đã nằm trong ducked
params.subtitle_highlight_words = highlights; params.subtitle_shake = a.shake
if not reuse: video_service.generate_video(f"{T}/combined-1.mp4", f"{T}/audio.mp3", sub_for_render, f"{T}/final-sub.mp4",
                             params, bgm_file_override=ducked)

# 2) Lớp chữ cố định: tiêu đề hook ~12-22% chiều cao (title.png, hiện từ giây 0) + nhãn tập (J) và dòng nguồn (I)
#    trong meta.png, hiện từ giây --meta-delay. Phụ đề ở 80%, đáy để trống cho UI Shorts.
BOLD = f"{PROJECT_DIR}/resource/fonts/BeVietnamPro-Bold.ttf"
font = ImageFont.truetype(BOLD, 64); small = ImageFont.truetype(BOLD, 34); tiny = ImageFont.truetype(BOLD, 28)
img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
def fit(text, f, max_w):
    # Thu nhỏ cỡ chữ cho tới khi vừa max_w (tiêu đề/nguồn dài không bị cắt hai đầu khung hình).
    size = f.size
    while d.textlength(text, font=f) > max_w and size > 18:
        size -= 2; f = ImageFont.truetype(BOLD, size)
    return f
def box(text, y, fg, bg, f=font, pad_x=30, pad_top=14, h=100, r=22):
    f = fit(text, f, 1080 - 2 * pad_x - 40)
    w = d.textlength(text, font=f); x = (1080 - w) / 2
    d.rounded_rectangle([x - pad_x, y - pad_top, x + w + pad_x, y - pad_top + h], radius=r, fill=bg)
    d.text((x, y + (font.size - f.size) // 2 if f is not font and h == 100 else y), text, font=f, fill=fg)
box(a.line1, 230, "white", (0, 0, 0, 200))
box(a.line2, 345, "#FFE600", (220, 30, 30, 235))
png = f"{T}/title.png"; img.save(png)
img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
if a.episode:
    box(a.episode, 162, "white", (0, 0, 0, 150), f=small, pad_x=22, pad_top=8, h=54, r=27)
if a.source:
    # Nguồn dài: tách 2 dòng tại " · " nếu có, mỗi dòng tự thu nhỏ cho vừa khung.
    src_lines = a.source.split(" · ") if d.textlength(a.source, font=tiny) > 1000 else [a.source]
    y = 452
    for line in src_lines:
        f = fit(line, tiny, 1000); w = d.textlength(line, font=f)
        d.text(((1080 - w) / 2, y), line, font=f, fill=(255, 255, 255, 215), stroke_width=2, stroke_fill="black")
        y += f.size + 8
meta_png = f"{T}/meta.png"; img.save(meta_png)

# 3) SFX: whoosh ở điểm chuyển cảnh (cách nhau ≥ 2.5s), ding ở câu đầu tiên chứa mỗi cụm highlight.
sfx = []
if a.bassdrop: sfx.append(("bassdrop", 0.0, 0.8))
if a.cuts:
    last = -10.0
    for item in json.load(open(a.cuts))[1:]:
        t = float(item[0])
        if t - last >= 2.5:
            k = len([x for x in sfx if x[0] in ("whoosh", "glitch")]) + 1
            glitch = a.glitch_every and k % a.glitch_every == 0
            sfx.append(("glitch" if glitch else "whoosh", max(0.0, t - 0.2), 0.3 if glitch else 0.35)); last = t
if highlights:
    last = -10.0
    norm = lambda s: re.sub(r"\s+", " ", s.lower())
    for _, start_end, text in subtitle_service.file_to_subtitles(f"{T}/subtitle.srt"):
        if any(norm(h) in norm(text) for h in highlights):
            start = start_end.split(" --> ")[0]
            hh, mm, rest = start.split(":"); ss, ms = rest.split(",")
            t = int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000
            # Không "ding" ở câu CTA cuối video (4 giây cuối).
            if t - last >= 4.0 and t < voice_dur - 4.0:
                hit = [h for h in highlights if norm(h) in norm(text)]
                sfx.append(("beep" if any(re.search(r"\d", h) for h in hit) else "ding", t, 0.5)); last = t

cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{T}/final-sub.mp4", "-i", png, "-i", meta_png]
for name, _, _ in sfx:
    cmd += ["-i", f"{PROJECT_DIR}/resource/sfx/{name}.wav"]
base = "[0:v]"
fc = ""
nin = 3 + len(sfx)
if a.hook_fx:
    # 3 giây đầu: tăng tương phản/độ nét/bão hoà (neon), thêm vòng tròn đỏ nhấp nháy + mũi tên chỉ vào chủ thể.
    hx, hy = [float(v) for v in a.hook_fx.split(",")]
    cx, cy = int(hx * 1080), int(hy * 1920)
    rings = []
    for k, R in enumerate((150, 175)):
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 40, 40, 255), width=12)
        dd.ellipse([cx - R - 8, cy - R - 8, cx + R + 8, cy + R + 8], outline=(255, 255, 255, 140), width=3)
        ax, ay = cx - R - 20, cy + R + 20   # mũi tên đỏ viền trắng từ dưới-trái chỉ vào vòng
        sx, sy = ax - 150, ay + 150
        dd.line([sx, sy, ax, ay], fill=(255, 255, 255, 255), width=26); dd.line([sx, sy, ax, ay], fill=(255, 40, 40, 255), width=16)
        head = [(ax + 12, ay - 12), (ax - 62, ay - 8), (ax - 8, ay + 62)]
        dd.polygon(head, fill=(255, 40, 40, 255), outline=(255, 255, 255, 255))
        rp = f"{T}/hookring{k}.png"; im.save(rp); rings.append(rp)
    cmd += ["-i", rings[0], "-i", rings[1]]
    fc += (f"[0:v]eq=contrast=1.18:saturation=1.35:enable='lt(t,3)',unsharp=5:5:1.0:5:5:0.0:enable='lt(t,3)'[g];"
           f"[g][{nin}:v]overlay=0:0:enable='between(t,0.3,{a.hook_end})*lt(mod(t,0.5),0.25)'[r1];"
           f"[r1][{nin + 1}:v]overlay=0:0:enable='between(t,0.3,{a.hook_end})*gte(mod(t,0.5),0.25)'[r2];")
    base = "[r2]"
fc += f"{base}[1:v]overlay=0:0[t];[t][2:v]overlay=0:0:enable='gte(t,{a.meta_delay})'[v]"
if sfx:
    labels = []
    for i, (_, t, vol) in enumerate(sfx):
        ms = int(t * 1000)
        fc += f";[{i + 3}:a]volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]"; labels.append(f"[s{i}]")
    fc += f";[0:a]{''.join(labels)}amix=inputs={len(sfx) + 1}:normalize=0:duration=first[a]"
    amap = ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
else:
    amap = ["-map", "0:a", "-c:a", "copy"]
subprocess.run(cmd + ["-filter_complex", fc, "-map", "[v]", *amap, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", f"{T}/final-1.mp4"], check=True)
# Gắn nhãn màu BT.709 (upstream 6d26398): video không nhãn bị YouTube đọc lệch màu.
# Giữ final-sub.mp4 để lần sau đổi tiêu đề bằng --reuse-sub mà không phải render phụ đề lại.
print("SFX", [(n, round(t, 2)) for n, t, _ in sfx], flush=True)
print("DONE", f"{T}/final-1.mp4", flush=True)
