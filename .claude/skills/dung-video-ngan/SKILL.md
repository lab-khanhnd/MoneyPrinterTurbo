---
name: dung-video-ngan
description: TAB SONNET — dựng và đăng một series Shorts đã có kịch bản + hướng dẫn chi tiết (<series>-kich-ban-chi-tiet.md do tab Opus viết): thu giọng Gemini, dựng cảnh theo bảng từng câu, kiểm tra, thumbnail, file tiêu đề, rồi đăng YouTube/Facebook khi người dùng bảo. Dùng khi người dùng nói "dựng series X", "làm video series X", "làm tiếp series X", "series X tới đâu rồi", "đăng series X", hoặc dán lệnh "Dựng series Shorts ... theo skill dung-video-ngan". Không viết/sửa kịch bản (đó là kich-ban-video-ngan ở tab Opus).
---

# Dựng + đăng series Shorts (tab Sonnet)

**Đầu vào bắt buộc:** `<series>_topics.json` + `<series>-kich-ban-chi-tiet.md` ở gốc dự án (tab Opus viết).
Không có → dừng, báo người dùng chạy skill `kich-ban-video-ngan` ở tab Opus trước.

**Không tự sáng tác:** không sửa lời thoại, tiêu đề T1/T2, highlight, nguồn; cảnh làm theo cột "Hình ảnh" của bảng. Chỉ được thay
cảnh khi không tìm được đúng hình — chọn phương án gần nghĩa nhất, **ghi lại** để báo cuối. Lời thoại/số liệu có vẻ sai → báo người
dùng mang về tab Opus, không tự sửa.

Đọc trước: `CLAUDE.md` (quy tắc kênh), `<series>-kich-ban-chi-tiet.md`, `.claude/skills/tao-series-dong-vat/references/agent_brief.md`,
`HUONG-DAN-VIDEO-KHO-TIM-CANH.md` mục 1–3. Scripts: `S=.claude/skills/tao-series-dong-vat/scripts`, chạy từ gốc dự án bằng `.venv/bin/python -I`.

## Bước 0 — Trạng thái
```bash
python3 -I scripts/series_status.py <series>
```
Làm tiếp từ bước nó gợi ý. `ls resource/songs/*.mp3` (pool nhạc), `df -h .` (≥ 20 GB trống; thiếu thì `rm -rf storage/cache_videos/*`).
Chạy `caffeinate -i -s -t 36000 &` cho batch dài, nhắc người dùng cắm sạc + mở nắp máy.

## Bước 1 — Thu giọng (tập nào chưa có audio)
```bash
.venv/bin/python -I $S/generate_audio_batch.py <series>_topics.json <series>_result.json "<bgm1>.mp3" "<bgm2>.mp3" ... > /tmp/<series>_audio.log 2>&1
```
- Chạy nền; giọng lấy theo trường `voice` trong topics. BGM: danh sách `ls`, bắt đầu từ track sau track cuối của series trước
  (xem `<series-trước>_result.json`), xoay vòng. Tên file có dấu cách → luôn để trong ngoặc kép.
- Chỉ thiếu vài tập: tạo topics tạm chỉ gồm các tập đó (`/tmp/<series>_x.json`), chạy, rồi **nối** kết quả vào `<series>_result.json` (không ghi đè).
- Xong: liếc `storage/tasks/<id>/subtitle.srt` từng tập, không có câu dài mà < 0,5 giây.

## Bước 2 — Dựng từng video (MỘT LẦN MỘT)
Với mỗi tập (theo thứ tự), giao 1 subagent `general-purpose` chạy nền, đợi xong mới giao tập sau (song song → lỗi 429).
Lấy tham số từ mục của tập đó trong `<series>-kich-ban-chi-tiet.md` và `<series>_result.json` (task_id, bgm):
```
Làm 1 video YouTube Shorts theo storyboard chọn tay. Đọc và làm đúng từng bước trong brief:
.claude/skills/tao-series-dong-vat/references/agent_brief.md
Đọc thêm HUONG-DAN-VIDEO-KHO-TIM-CANH.md mục 1–3.
Tham số: TASK_ID=<id> · CAND_DIR=/tmp/<viet-tat>_<NN>_cand · SERIES_DIR=<series> · SLUG=<NN-slug>
BGM="<file>.mp3" · T1="..." · T2="..." · HIGHLIGHT="..." · EPISODE="..." · SOURCE="..."
Cảnh mở 0–2s: <canh_mo>.
Làm ĐÚNG kế hoạch cảnh từng câu dưới đây (mốc thời gian thật lấy từ subtitle.srt, mỗi cảnh 1,5–2,5s).
Cảnh nào không tìm được đúng hình thì chọn gần nghĩa nhất và ghi lại. Có [MH]/ảnh Commons thì thêm "· Ảnh: ... (minh hoạ)" vào SOURCE.
<dán nguyên bảng "Lời đọc | Hình ảnh | Chữ" + dòng "Độ khó cảnh quay" của tập này>
Báo cáo ngắn: file, thời lượng, cảnh đã thay so với kế hoạch, ảnh tĩnh kèm tác giả + giấy phép.
```
Agent mới có thể bắt đầu trong lúc video trước đang render. Nếu không dùng subagent, tự làm đúng các bước của brief.
Cảnh mở là ảnh tĩnh → dựng với `build_storyboard.py --ramp`, finalize thêm `--bassdrop --hook-fx x,y` (quy tắc 8).

## Bước 3 — Kiểm tra mỗi video
Đọc `check.jpg` (contact sheet trong brief) và kiểm:
- [ ] Cảnh 0–2s động, chủ thể rõ; cảnh khớp câu đang đọc; không logo/chữ quảng cáo/hình phim, hoạt hình
- [ ] 2 dòng tiêu đề + nhãn tập + nguồn ở trên; phụ đề ở ~80%, số và cụm highlight tô vàng
- [ ] BGM đúng file trong `resource/songs/` (quy tắc 3); file ở `~/Downloads/video-fb/<series>/NN-slug.mp4`
Sai rõ → sửa `storyboard.json`, chạy lại `build_storyboard.py` + `finalize_with_title.py` cho tập đó.

## Bước 4 — Thumbnail (quy tắc 12)
- `storage/thumbs/<series>/cfg.json` (mẫu: `storage/thumbs/hien-tuong-ky-la-p2/cfg.json`; giải thích trường trong docstring
  `scripts/make_shorts_thumb.py`): `l2` = con số gây sốc, `punch` = T2 của video, ảnh thật đúng chủ thể
  (`$S/image_search_sheets.py search|get` từ Commons/Pexels, không lấy khung hình video).
- `.venv/bin/python -I scripts/make_shorts_thumb.py storage/thumbs/<series>/cfg.json` → `NN-slug.thumb.jpg` cạnh video.
- Ghép 10 thumbnail thành 1 contact sheet, đọc: chữ không tràn, không lỗi font, ảnh đúng chủ đề.
- Ghép thumbnail vào 0,1 giây đầu từng video bằng lệnh ffmpeg trong quy tắc 12 (bản gốc vào `~/Downloads/video-fb/<series>/_goc/`).

## Bước 5 — File tiêu đề + dọn dẹp
- `<series>-tieu-de.md` theo mẫu `hien-tuong-ky-la-p2-tieu-de.md`: bảng `# | Tên file | Tiêu đề VI | Tiêu đề EN`, rồi mô tả từng tập
  (hook + emoji, 2–3 câu tóm tắt **lấy từ kịch bản**, câu hỏi CTA, dòng `Nguồn:`, dòng `Ảnh thumbnail: <tác giả> · <giấy phép> · <nguồn>`,
  ảnh Commons trong video kèm tác giả + giấy phép, hashtag). Không thêm thông tin không có trong kịch bản.
- `rm -rf storage/cache_videos/*` và `/tmp/<viet-tat>_*_cand/_work`; trong `chu-de-da-lam.md` đổi trạng thái series → "đã render".
- `python3 -I scripts/series_status.py <series>` phải hết dấu "·".
- Báo người dùng: bảng tập → trạng thái, cảnh đã thay/ảnh minh hoạ, đường dẫn thư mục + file tiêu đề.

## Bước 6 — Đăng (chỉ khi người dùng bảo)
- YouTube: skill `dang-youtube` (`scripts/yt_upload.py <series> --after-last --dry-run` rồi chạy thật; 2 Shorts/ngày 11:00, 19:00;
  không chen trước hàng chờ đang hẹn giờ). Gặp `uploadLimitExceeded` thì để hôm sau.
- Facebook: `.venv/bin/python scripts/fb_upload_reels.py <series> --dry-run` rồi chạy thật (xem `--help`).
- Ghi nhật ký vào `HUONG-DAN-DANG-YOUTUBE-API.md`. Nhắc người dùng: ghim bình luận đáp án, trả lời bình luận trong 24 giờ,
  chọn khung đầu làm ảnh bìa Shorts trong app YouTube trên điện thoại.

## Lỗi hay gặp
- `edge_tts`/Gemini timeout, 429 → chờ rồi chạy lại đúng tập đó (script tự cấp task_id mới).
- `No space left on device` → `rm -rf storage/cache_videos/*`, xoá `/tmp/*_cand/_work`.
- Pexels hết lượt (~200 lượt gọi/giờ) → chuyển Pixabay (`pixabay_search_sheets.py`) hoặc đợi.
- Mac ngủ giữa chừng làm render đứng → luôn có `caffeinate`.
