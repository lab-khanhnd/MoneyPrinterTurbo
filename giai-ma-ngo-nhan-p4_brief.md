# Brief cho agent storyboard — series "GIẢI MÃ NGỘ NHẬN P4" (làm 1 video mỗi lần)

Thư mục dự án: /Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo (cd vào đây, dùng `.venv/bin/python -I`).
Đọc trước: CLAUDE.md (mục 3, 5b, 6, 7, 8), docstring 3 script trong .claude/skills/tao-series-dong-vat/scripts/
(pexels_search_sheets.py, build_storyboard.py, finalize_with_title.py), và kham-pha-the-gioi_topics.json + .claude/upload-tmp/kp01.js không cần.

Dữ liệu video N: giai-ma-ngo-nhan-p4_topics.json (script, t1, t2, highlight, source, episode, slug, opening) và
giai-ma-ngo-nhan-p4_result.json (task_id, bgm). Task dir = storage/tasks/<task_id>/ đã có audio.mp3 + subtitle.srt.

Việc cần làm:
1. Đọc subtitle.srt, chia mốc câu/cụm câu thành các cảnh 1,5-2,5 giây, mỗi cảnh minh hoạ đúng nghĩa đen câu thoại.
   Cảnh đầu (0-2s) là cảnh động, chủ thể rõ, khớp trường `opening`.
2. Tìm Pexels bằng pexels_search_sheets.py (key = config.toml `pexels_api_keys`, dùng cand_dir riêng
   /tmp/gmnn4_<NN>_cand), XEM contact sheet (.jpg) bằng Read, chọn clip. Bỏ clip có logo, chữ, thương hiệu, lạc đề,
   hoặc gắn nhãn "ai generated". Thiếu clip thì dùng Pixabay (pixabay_search_sheets.py) hoặc ảnh tĩnh Pexels
   (xem CLAUDE.md mục 7). Không dùng cùng 1 clip 2 lần trong video.
3. Viết storyboard.json (thư mục task) rồi chạy build_storyboard.py <storyboard.json> <cand_dir> <task_dir> -> combined-1.mp4.
   (Không dùng --ramp trừ khi tiện; mặc định như các series trước.)
4. Chạy finalize_with_title.py <task_dir> "<bgm trong result.json>" "<t1>" "<t2>" --highlight "<highlight>"
   --cuts <storyboard.json> --episode "<episode>" --source "<source>"
   (đủ cờ như series Khám phá thế giới nếu bạn thấy .claude/upload-tmp/ hoặc log cho thấy đã dùng thêm cờ).
   Chờ cho tới khi có final-1.mp4 (render 10-15 phút) — KHÔNG báo cáo trước khi file này tồn tại (kiểm tra bằng ls / pgrep).
5. Copy final-1.mp4 sang ~/Downloads/video-fb/giai-ma-ngo-nhan-p4/<slug>.mp4.
6. Kiểm tra: ffprobe độ dài ~ độ dài audio, xem 1-2 frame (ffmpeg trích ảnh) ở giây 1 và giữa video, khung tiêu đề không lỗi.
7. Báo cáo ngắn: đường dẫn file, độ dài, bgm/voice thực dùng, cảnh yếu/minh hoạ gần đúng (liệt kê cụ thể để người dùng biết).
Không sửa topics.json/kịch bản. Không tải nhạc/SFX ngoài. Không đụng tới các thư mục video-fb khác.
