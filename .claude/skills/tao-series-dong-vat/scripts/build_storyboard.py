"""Ghép combined-1.mp4 từ storyboard chọn tay (bước 3 của quy trình "cảnh quay chọn tay").

Cách dùng:
    .venv/bin/python -I build_storyboard.py <storyboard.json> <cand_dir> <task_dir>

storyboard.json: danh sách [start, end, query_slug, index, offset(, crop_x)] — start/end lấy theo mốc subtitle.srt,
query_slug/index là clip đã chọn từ contact sheet do pexels_search_sheets.py tạo trong <cand_dir>,
offset là giây bắt đầu cắt trong clip gốc (bỏ đoạn mở đầu nhạt). crop_x (tuỳ chọn, 0-1, mặc định 0.5 = giữa)
chọn vị trí khung dọc khi cắt clip ngang: 0 = sát trái, 1 = sát phải — dùng khi chủ thể lệch khỏi tâm.

Cảnh ẢNH TĨNH (khi không có clip phù hợp — CLAUDE.md mục 7): dùng "image" thay cho query_slug và đường dẫn ảnh thay
cho index: [start, end, "image", "<đường dẫn ảnh>", 0(, crop_x, crop_y)]. Phần tử thứ 5 (offset) chỉ để giữ đúng định
dạng, luôn đặt 0. Đường dẫn tương đối được tìm theo thứ tự: thư mục hiện tại, <cand_dir>, thư mục chứa storyboard.json.
crop_x / crop_y (0-1, mặc định 0.5) chọn vùng khung dọc cắt từ ảnh, dùng khi chủ thể lệch khỏi tâm. Ảnh được giữ
đúng thời lượng start→end (không giới hạn riêng — quy tắc ≤ 2,5 giây/ảnh do người lập storyboard giữ), zoom chậm
8% (cảnh chẵn zoom vào, cảnh lẻ zoom ra). Ảnh có vùng dọc hẹp hơn 1080px sẽ bị cảnh báo vì phải phóng to và bị mờ.
Chuyển cảnh là cắt thẳng; whoosh do finalize_with_title.py thêm theo mốc start của từng cảnh (--cuts).

Mỗi cảnh clip có zoom chậm 6% (cảnh chẵn zoom vào, cảnh lẻ zoom ra) để hình không bị tĩnh. Zoom làm trên khung
2160x3840 rồi thu về 1080x1920 để tránh rung hình do làm tròn pixel.
"""
import json, os, subprocess, sys, requests

RAMP = "--ramp" in sys.argv  # speed ramping + Ken Burns 15% ease-in-out (CLAUDE.md mục 8)
sb_path, C, task_dir = [a for a in sys.argv[1:] if a != "--ramp"][:3]
SB = json.load(open(sb_path))
W = os.path.join(C, "_work"); os.makedirs(W, exist_ok=True)

def pick_file(v):
    fs = [f for f in v["video_files"] if f.get("height") and f["height"] >= f.get("width", 0) and f["height"] >= 1280]
    fs = fs or [f for f in v["video_files"] if f.get("height")]
    return sorted(fs, key=lambda f: abs(f["height"] - 1920))[0]["link"]

IMG_ZOOM = 0.15 if RAMP else 0.08  # ảnh tĩnh zoom mạnh hơn clip một chút (luật mục 7: 6–10%)

def resolve_image(p):
    cands = [p, os.path.join(C, p), os.path.join(os.path.dirname(os.path.abspath(sb_path)), p)]
    for c in cands:
        if os.path.isfile(c): return os.path.abspath(c)
    sys.exit(f"Không tìm thấy ảnh: {p} (đã thử: {', '.join(cands)})")

def check_image(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-show_frames",
                        "-read_intervals", "%+#1", "-of", "json", path], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        st = j["streams"][0]
        w, h = int(st["width"]), int(st["height"])
        # ảnh có thẻ xoay EXIF (vd ảnh chụp điện thoại): ffmpeg tự xoay khi render, nên đổi chỗ rộng/cao khi tính.
        # Thông tin xoay của ảnh JPEG nằm ở side data của khung hình đầu, video thì ở side data của stream.
        sds = st.get("side_data_list", []) + ((j.get("frames") or [{}])[0].get("side_data_list", []))
        if any(abs(int(sd.get("rotation", 0))) % 180 == 90 for sd in sds): w, h = h, w
    except (ValueError, KeyError, IndexError):
        sys.exit(f"Không đọc được kích thước ảnh: {path} ({r.stderr.strip()})")
    win = min(w, h * 9 / 16)  # bề rộng vùng dọc 9:16 cắt được từ ảnh gốc
    if win < 1080:
        print(f"CẢNH BÁO ảnh thấp ({w}x{h}): vùng dọc chỉ rộng ~{win:.0f}px < 1080, sẽ bị phóng to và mờ: {path}",
              file=sys.stderr, flush=True)

parts = []
for i, item in enumerate(SB):
    s, e, slug, idx, off = item[:5]
    cx = item[5] if len(item) > 5 else 0.5
    dur = e - s
    out = f"{W}/part_{i:02d}.mp4"
    n = max(int(round(dur * 30)), 1)
    if slug == "image":
        cy = item[6] if len(item) > 6 else 0.5
        img = resolve_image(idx); check_image(img)
        ez = f"(0.5-0.5*cos(PI*on/{n}))" if RAMP else f"on/{n}"  # ease-in-out khi --ramp
        z = f"1+{IMG_ZOOM}*{ez}" if i % 2 == 0 else f"{1 + IMG_ZOOM}-{IMG_ZOOM}*{ez}"
        in_args = ["-loop", "1", "-framerate", "30", "-i", img]
        crop = f"scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840:(iw-2160)*{cx}:(ih-3840)*{cy}"
        label = os.path.basename(img)
    else:
        v = json.load(open(f"{C}/{slug}.json"))[idx]
        src = f"{W}/src_{v['id']}.mp4"
        if not os.path.exists(src):
            with requests.get(pick_file(v), stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(src, "wb") as f:
                    for ch in r.iter_content(1 << 20): f.write(ch)
        # Speed ramping (--ramp): cảnh đầu chậm 0.7x cả cảnh; các cảnh sau chậm 0.7x ở 62% đầu rồi tua 2.5x ở 38% cuối.
        ramp = None
        if RAMP:
            if i == 0: ramp = ("slow", dur * 0.7)
            else:
                sa, sb_ = dur * 0.62 * 0.7, dur * 0.38 * 2.5
                ramp = ("ramp", sa, sb_)
        need = (ramp[1] if ramp and ramp[0] == "slow" else (ramp[1] + ramp[2] if ramp else dur))
        if ramp and v["duration"] < need + 0.3: ramp = None; need = dur
        off = max(0, min(off, v["duration"] - need - 0.2))
        z = f"1+0.06*on/{n}" if i % 2 == 0 else f"1.06-0.06*on/{n}"
        in_args = ["-ss", str(off), "-i", src]
        crop = f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840:(iw-2160)*{cx}:(ih-3840)/2"
        label = f"{slug} {idx}"
    pre, tlen, fgraph = "", dur, None
    if slug != "image" and ramp:
        if ramp[0] == "slow": tlen, pre = ramp[1], f"fps=30,setpts=(PTS-STARTPTS)/0.7,"
        else:
            tlen = ramp[1] + ramp[2]
            fgraph = (f"fps=30,split=2[a][b];[a]trim=0:{ramp[1]:.3f},setpts=(PTS-STARTPTS)/0.7[a2];"
                      f"[b]trim={ramp[1]:.3f}:{tlen:.3f},setpts=(PTS-STARTPTS)/2.5[b2];[a2][b2]concat=n=2:v=1:a=0,")
    vf = (f"{fgraph or pre}{crop},fps=30,"
          f"zoompan=z='{z}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *in_args, "-t", f"{max(tlen, dur) + 1:.3f}",
        *(["-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]"] if fgraph else ["-vf", vf]),
        "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], check=True)
    parts.append(out); print("part", i, label, f"{dur:.2f}s", flush=True)
open(f"{W}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy",
                os.path.join(task_dir, "combined-1.mp4")], check=True)
print("COMBINED", os.path.join(task_dir, "combined-1.mp4"))
