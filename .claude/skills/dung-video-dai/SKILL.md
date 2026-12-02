---
name: dung-video-dai
description: TAB SONNET — dựng và đăng 1 video dài 16:9 từ kịch bản đã duyệt <slug>-kich-ban.md (tab Opus viết, có hướng dẫn dựng): tạo khung dự án, tìm ảnh, thu giọng Gemini từng chương, viết cảnh motion graphics trong chapters.py, render, ghép nhạc + phụ đề + mốc chương, thumbnail 1280x720, file tiêu đề, hẹn giờ đăng thứ Sáu 18:00. Dùng khi người dùng nói "dựng video dài", "làm video dài <slug>", "làm tiếp video dài", "đăng video dài", hoặc dán lệnh "Dựng video dài ... theo skill dung-video-dai". Không viết/sửa kịch bản (đó là kich-ban-video-dai ở tab Opus).
---

# Dựng + đăng video dài (tab Sonnet)

**Đầu vào bắt buộc:** `<slug>-kich-ban.md` đã duyệt, có các dòng `🎬 … · 🔤 …` sau mỗi đoạn `🎙` và mục
"Hướng dẫn dựng (cho tab Sonnet)" ở cuối. Thiếu → dừng, báo người dùng hoàn thiện ở tab Opus (skill `kich-ban-video-dai`).

**Không tự sáng tác:** không sửa lời đọc, tên chương, tiêu đề. Hình/chữ làm theo `🎬`/`🔤`. Ảnh không tìm được → dùng phương án gần
nghĩa nhất + nhãn "ẢNH MINH HOẠ", **ghi lại** để báo. Chương quá dài/ngắn hay số liệu có vẻ sai → báo người dùng mang về tab Opus.

Quy tắc: `CLAUDE.md` 1, 3, 4, 10, 11, 12. Bộ dựng mẫu tốt nhất: `storage/voyager-full/` (chạy mọi lệnh từ gốc dự án, trừ khi ghi khác).

## Bước 1 — Khung dự án
```bash
python3 -I scripts/new_long_video.py <NN> <slug>
```
Tạo `storage/<slug>-full/`. Đọc `lib.py` (Chapter, scene, TX, CNT, BARS, YEAR, WAVE, …), `chapters_mau.py` (cách viết cảnh thật),
`vfx.py`/`fx_nokia.py` (hiệu ứng sẵn có). `caffeinate -i -s -t 36000 &`; `df -h .` ≥ 20 GB trống.

## Bước 2 — Tìm và tải hình (theo bảng "Hướng dẫn tìm hình" + các dòng 🎬)
- Tab Opus chỉ ghi query + mô tả hình; **tab này tự tìm, xem contact sheet, chọn**. Nếu bảng đã có cột link `[tải]` (vd video #3) thì tải thẳng:
  `.venv/bin/python -I .claude/skills/kich-ban-video-dai/scripts/tai_hinh.py <slug>-kich-ban.md storage/<slug>-full/assets`
- Tìm theo query (từ gốc dự án), gộp nhiều sheet để đọc 1 lần cho đỡ tốn:
  `.venv/bin/python -I .claude/skills/kich-ban-video-dai/scripts/tim_hinh.py storage/<slug>-full/cand pv|pi|ci|nasa "query" …`
  rồi `tim_hinh.py storage/<slug>-full/cand stack out.jpg a.jpg b.jpg …`
- Công cụ cũ vẫn dùng được: `cd storage/<slug>-full` rồi:
  - Pexels ảnh ngang: `../../.venv/bin/python -I pex.py "query 1" "query 2"` → `cand/pxsheet.jpg`
  - NASA: `python3 -I nasa_search.py "query"` → `python3 -I nasa_dl.py <nasa_id> ...` → `cand/sheet.jpg`
- Commons/Pexels có giấy phép (từ gốc dự án): `.venv/bin/python -I .claude/skills/tao-series-dong-vat/scripts/image_search_sheets.py search|get|crop ...`
- Đọc contact sheet rồi chọn; copy vào `assets/<tên trong kịch bản>.jpg`. Ảnh ≥ 1920 px ngang, không logo/watermark, không ảnh bìa/clip bên thứ ba.
- Ghi bảng ảnh đã dùng (file, nguồn, tác giả, giấy phép) vào `storage/<slug>-full/credits.md` để đưa vào mô tả.

## Bước 3 — Thu giọng từng chương
```bash
.venv/bin/python -I storage/<slug>-full/tts_all.py          # mọi chương; hoặc thêm số chương: ... tts_all.py 0 3
```
Giọng `gemini:Puck-Bac`, ra `ch<N>/audio.mp3` + `subtitle.srt` + `script.txt`. Kiểm `script.txt` mỗi chương đúng lời kịch bản (không lẫn
dòng 🎬/🔤), `subtitle.srt` không có câu dài < 0,5 giây. Âm thanh gốc cần phát giữa chương (mục Hướng dẫn dựng) → `patch_gap.py`.

## Bước 4 — Viết cảnh `chapters.py`
- `TITLES` = tên chương trong mục Hướng dẫn dựng. Mỗi chương 1 hàm `ch<N>(c)`, đăng ký vào `BUILD`.
- Mốc cảnh neo vào câu bằng `c.F("cụm từ")` đúng cụm ghi trong 🎬 (tra `ch<N>/subtitle.srt`), không gõ số giây.
- Hook (ch0): mỗi câu 1 hình riêng, ≤ 4 giây/lớp hình, con số hiện đúng lúc đọc (CNT + `sfx="beep"`), chữ 3–5 từ.
- Chương thường: xen ảnh thật (Ken Burns) với motion graphics, đổi lớp hình ≤ 6–8 giây. Ảnh gần đúng → `credit="Ảnh minh hoạ: …"`.
- Hiệu ứng riêng (mục Hướng dẫn dựng) viết thêm vào `vfx.py`.
- Font BeVietnamPro thiếu ● ♪ ▶; lệnh nhiều bước viết file bash (zsh hiểu `$i:a` là modifier).

## Bước 5 — Xem trước rồi render từng chương
```bash
.venv/bin/python -I storage/<slug>-full/run.py preview <N> 2      # → ch<N>/preview.jpg, lưới khung mỗi 2 giây
.venv/bin/python -I storage/<slug>-full/run.py frame <N> 12.5     # 1 khung to
.venv/bin/python -I storage/<slug>-full/run.py render <N>         # chạy nền, ~5–15 phút/chương → ch<N>/video.mp4 + voice_sfx.wav
```
Đọc preview từng chương trước khi render: chữ không tràn/chồng, hình đúng câu, không khung đen, nhãn minh hoạ có đủ.
Render tuần tự hoặc tối đa 2 chương cùng lúc (CPU).

## Bước 6 — Ghép
Sửa `assemble.py`: `TITLES` (tên chương cho mốc mô tả), `segs` (số chương: `range(0, <số chương + 1>)`), `pieces` (nhạc theo mục Hướng dẫn
dựng; `ls resource/songs/*.mp3` trước; bỏ phần tìm câu "đĩa vàng" của Voyager nếu không dùng). Chạy
`.venv/bin/python -I storage/<slug>-full/assemble.py` → `~/Downloads/video-fb/video-dai/<NN>-<slug>.mp4`, `.vi.srt`, `chapters.txt`.
Kiểm: contact sheet `ffmpeg -i <mp4> -vf "fps=1/20,scale=320:180,tile=6x5" -frames:v 1 /tmp/<slug>_check.jpg` (đọc ảnh),
nghe nhanh vài đoạn nhạc chuyển chương, tổng thời lượng ≈ dự kiến, không có cảnh `WARN length mismatch` trong log.

## Bước 7 — Thumbnail (bắt buộc)
Sửa `storage/<slug>-full/thumb/make_thumb.py` theo phương án thumbnail trong mục Hướng dẫn dựng → lưu
`~/Downloads/video-fb/video-dai/<NN>-<slug>.thumb.jpg` (1280×720, < 2 MB). Đọc ảnh kiểm chữ to rõ, không tràn. Chưa có thumbnail = chưa xong.

## Bước 8 — Tiêu đề + mô tả, gửi người dùng xem
- Nối vào `video-dai-tieu-de.md` đúng format cũ (dòng bảng + `### N.` + khối ```): tiêu đề chốt, mô tả trong kịch bản với **mốc chương
  thật từ `chapters.txt`**, nguồn số liệu (Bảng nguồn), nguồn + giấy phép ảnh (`credits.md`), hashtag.
- Báo người dùng: đường dẫn mp4 + thumbnail, thời lượng, mốc chương, ảnh minh hoạ/cảnh đã thay. **Chờ người dùng xem** trước khi đăng.

## Bước 9 — Đăng (khi người dùng đồng ý)
```bash
.venv/bin/python scripts/yt_upload.py video-dai --only <N> --start <YYYY-MM-DD thứ Sáu> --slots 18:00 --dry-run   # rồi bỏ --dry-run
```
Script tự đặt thumbnail (thiếu thì `--set-thumbs --only <N>`). Phụ đề `.vi.srt` không tự tải được thì nhắc người dùng tải tay trong Studio.
Facebook (video thường, không phải Reel): `.venv/bin/python scripts/fb_upload_long.py video-dai --only <N> --at "<YYYY-MM-DD> 18:00" --dry-run` rồi bỏ `--dry-run`.
Ghi nhật ký vào `HUONG-DAN-DANG-YOUTUBE-API.md`; `chu-de-da-lam.md` → "đã đăng".
Nhắc người dùng: gắn **"Video liên quan"** từ 3–5 Shorts cùng chủ đề trỏ về video dài (làm tay trong Studio/app).

## Sau đó
Khi ổ đĩa đầy, **hỏi người dùng** trước khi xoá file tạm lớn (`storage/<slug>-full/all_video.mp4`, `all_vs.wav`, `ch*/video.mp4`);
luôn giữ code, assets, audio, srt để sửa lại được.
