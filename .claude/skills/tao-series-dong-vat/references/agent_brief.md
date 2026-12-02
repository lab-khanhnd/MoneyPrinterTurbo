# Brief: làm 1 video Shorts theo storyboard chọn tay (CLAUDE.md mục 6)

Dự án: /Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo. Python: `.venv/bin/python -I` (chạy từ thư mục dự án).
Scripts: `.claude/skills/tao-series-dong-vat/scripts/`. Key: `config.toml` dòng `pexels_api_keys` và `pixabay_api_keys`.
Đã có sẵn: `storage/tasks/<TASK_ID>/audio.mp3`, `subtitle.srt` (mốc thời gian từng câu), `script.json`.

**Tiết kiệm token:** mỗi lần Read ảnh rất tốn. Chỉ 8-12 query cụ thể trong 1 vòng (thêm vòng 2 chỉ khi thật sự thiếu),
chỉ Read ảnh kiểm tra cuối 1 lần (thêm 1 lần nếu phải sửa). Nếu một lượt tìm treo quá 5 phút thì dừng, bỏ query đó.

## Các bước
1. Đọc subtitle.srt. Mỗi câu/cụm câu → 1 cảnh ~1,5-2,5 giây (không cảnh nào > 3s; cắt ở đầu câu), minh hoạ ĐÚNG NGHĨA ĐEN lời thoại.
   build_storyboard.py tự thêm zoom chậm, không cần chọn clip có chuyển động máy quay.
   Cảnh đầu (0-3s) là hình ấn tượng nhất của con vật chính; cảnh cuối quay lại con vật chính.
2. Tìm clip: `.venv/bin/python -I <scripts>/pexels_search_sheets.py "$PEXELS_KEY" <CAND_DIR> "query 1" ...`
   Clip ngang Pexels (khi kết quả dọc ít/sai nhãn, hay gặp với cảnh ngụy trang, động vật hiếm): thêm cờ `--landscape` sau <CAND_DIR> (slug có tiền tố `land_`, nhớ đặt crop_x).
   Khung dọc chỉ lấy ~32% bề ngang: khi soát, xác nhận con vật TRONG khung đã cắt đúng loài — clip ngụy trang hay có con vật khác cạnh bên (từng crop trúng con cá thay vì mực nang ẩn ở 62% khung).
   Pexels thiếu thì: `.venv/bin/python -I <scripts>/pixabay_search_sheets.py "$PIXABAY_KEY" <CAND_DIR> "query" ...`
   (tạo `pxb_<slug>.json/.jpg`, định dạng dùng thẳng trong storyboard). Read từng contact sheet rồi mới chọn.
   Loại bỏ: logo/biển hiệu/thương hiệu/chữ, cảnh bạo lực/con vật bị thương, clip AI tạo/3D/hoạt hình/green-screen,
   clip lạc đề, sai loài. Mỗi clip dùng tối đa 2 lần (có thể khác đoạn cắt).
3. `<CAND_DIR>/storyboard.json`: list `[start, end, query_slug, index, offset]` (thêm phần tử thứ 6 `crop_x` 0-1 để dời khung dọc khi chủ thể clip ngang lệch tâm; mặc định 0.5) phủ liên tục 0.0 → thời lượng audio + 0.2s,
   không hở/chồng. `query_slug` + `index` phải khớp ĐÚNG contact sheet đã xem (từng có agent lấy nhầm số từ sheet khác).
   `offset` = giây bắt đầu cắt trong clip gốc. Thời lượng audio: `ffprobe -v error -show_entries format=duration -of csv=p=0 <audio>`.
   Cảnh ẢNH TĨNH (chỉ khi không có clip phù hợp, theo CLAUDE.md mục 7): `[start, end, "image", "<đường dẫn ảnh>", 0]` (thêm `crop_x`, `crop_y` 0-1 nếu chủ thể lệch tâm).
   Ảnh phải có giấy phép rõ (NASA/NOAA/USAF, Wikimedia PD/CC, Pixabay, Unsplash), ghi nguồn vào `--source`. Mỗi ảnh ≤ 2,5s, tự zoom chậm 8%;
   script cảnh báo khi ảnh quá nhỏ (vùng dọc < 1080px). Chuyển cảnh chỉ là cắt + whoosh (finalize tự thêm), chưa có crossfade.
4. Ghép: `.venv/bin/python -I <scripts>/build_storyboard.py <CAND_DIR>/storyboard.json <CAND_DIR> storage/tasks/<TASK_ID>`
5. Render cuối (mất 10-15 phút, chạy nền bằng Bash run_in_background, chờ thông báo, không poll bằng sleep):
   `.venv/bin/python -I <scripts>/finalize_with_title.py storage/tasks/<TASK_ID> "<BGM>" "<T1>" "<T2>" --highlight "<HIGHLIGHT>" --cuts <CAND_DIR>/storyboard.json --episode "<EPISODE>" --source "<SOURCE>" > <CAND_DIR>/finalize.log 2>&1`
   (tên nhạc có dấu cách → luôn để trong ngoặc kép. Ducking nhạc, SFX, highlight, nhãn tập, nguồn đều do script tự làm.)
6. Kiểm tra: `ffmpeg -v error -y -i storage/tasks/<TASK_ID>/final-1.mp4 -vf "fps=1/6,scale=216:384,tile=6x2" -frames:v 1 <CAND_DIR>/check.jpg`
   rồi Read: cảnh khớp lời, nhãn tập + tiêu đề + nguồn ở trên, phụ đề dưới (số/từ khoá tô vàng), không logo. Cảnh sai rõ ràng → sửa storyboard, làm lại 4-5.
7. `cp storage/tasks/<TASK_ID>/final-1.mp4 ~/Downloads/video-fb/<SERIES_DIR>/<SLUG>.mp4` rồi `rm -rf <CAND_DIR>/_work`.
   (SLUG đã có sẵn số thứ tự `NN-` ở đầu — giữ nguyên, không bỏ.)

Không sửa code dự án, không đổi config.toml, không xoá gì ngoài <CAND_DIR>/_work.

## Báo cáo cuối (ngắn)
Thành công/thất bại, đường dẫn file, thời lượng, và 1-2 câu về cảnh còn yếu (nếu có).
