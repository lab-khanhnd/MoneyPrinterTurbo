---
name: tao-series-dong-vat
description: Tạo một series 10 video ngắn (YouTube Shorts) về chủ đề động vật/tự nhiên cho kênh MoneyPrinterTurbo của người dùng — từ ý tưởng chủ đề đến video hoàn chỉnh, kèm file tiêu đề + mô tả sẵn sàng đăng. Dùng skill này bất cứ khi nào người dùng yêu cầu "làm series video mới", "làm thêm phần [X]", hoặc nêu một danh sách loài vật/chủ đề khoa học tự nhiên muốn biến thành video, kể cả khi họ không nói rõ từng bước kỹ thuật. Áp dụng cho các chủ đề như động vật, khủng long, hiện tượng tự nhiên — bất kỳ chủ đề nào phù hợp phong cách "mở bằng sự thật gây sốc / giải mã ngộ nhận" đã thiết lập cho kênh này.
---

# Tạo series video động vật/tự nhiên

## Vì sao skill này tồn tại

Pipeline mặc định của MoneyPrinterTurbo (`cli.py --video-subject "..."`) gọi Gemini để viết kịch bản và
sinh từ khóa tìm kiếm. Gemini free-tier của dự án này chỉ được **20 request/ngày** — tức khoảng 1-2 video
là hết quota, và lỗi 429 không tự hết cho đến khi quota reset theo ngày. Vì vậy, cách làm ổn định duy nhất
là **tự viết kịch bản trực tiếp** (không gọi Gemini) rồi đưa thẳng vào pipeline qua `--video-script` và
`--video-terms`. Pipeline vẫn dùng TTS (edge-tts, miễn phí) và Pexels (đã có key) như bình thường — chỉ bỏ
qua đúng 2 bước gọi LLM.

Cách này còn có lợi ích phụ: chất lượng kịch bản do Claude viết trực tiếp, có kiểm chứng sự thật, thường
tốt hơn để Gemini tự bịa theo prompt ngắn.

## Quy trình 6 bước

### Bước 1 — Chốt 10 chủ đề với người dùng

Nếu người dùng đã cho sẵn danh sách loài/chủ đề cụ thể, dùng luôn. Nếu họ chỉ nêu ý tưởng chung (ví dụ
"làm về động vật dễ thương") thì tự đề xuất 10 chủ đề cụ thể, mỗi chủ đề có sẵn trong đầu ít nhất một sự
thật "gây sốc nhưng có thật" — đây là yếu tố quyết định video có hấp dẫn hay không. Ưu tiên loài/hiện
tượng có nhiều tư liệu video thật trên Pexels (động vật thật luôn dễ tìm hơn khủng long/sinh vật tưởng
tượng).

**Lọc theo số liệu Analytics (quy tắc 13A trong CLAUDE.md, từ 2026-12-01):** chỉ đề xuất chủ đề thuộc nhóm
`vu-tru | thien-nhien | dong-vat | dia-danh | ky-luc` có cảnh mở 0–2 giây "wow". Động vật chỉ chọn hành vi lạ có
khoảnh khắc kịch tính quay được; bỏ chủ đề đời thường/khó hình dung, tiền bạc, cơ thể nói suông. Khi đề xuất danh
sách, ghi kèm `canh_mo` dự kiến cho từng chủ đề; không nghĩ ra cảnh mở mạnh thì thay chủ đề. Nếu có
`.claude/upload-tmp/analytics-*.json` mới nhất, xem `scorecard.strongest/weakest` để tránh lặp kiểu chủ đề yếu.
Người dùng nói nhóm chủ đề khác (vd tiền bạc) thì nhắc số liệu trước khi làm.

### Bước 2 — Viết 10 kịch bản tiếng Việt hoàn chỉnh

Mỗi kịch bản viết trực tiếp, không nhờ Gemini. Giữ đúng phong cách đã xây dựng cho kênh:

- **Câu đầu tiên là sự thật gây sốc nhất**, nói ngay từ giây 0 — không còn câu mở "Hãy thử tưởng tượng"
  (bỏ từ 2026-10-19 vì tốn ~1,5 giây đầu không có thông tin).
- Dài khoảng **170-200 từ** (≈ 38-45 giây với giọng Gemini), câu ngắn mỗi câu 1 ý, có `...` trước cú chốt,
  số viết bằng chữ số, kết bằng câu hỏi CTA + câu theo dõi ngắn. Nhồi con số/sự kiện cụ thể, có thể kiểm chứng.
  Mỗi topic trong topics.json thêm `highlight` (3-5 cụm, ngăn bằng `|`), `episode`, `source` cho bước ghép cuối.
  **Xem chuẩn đầy đủ ở mục 6 trong CLAUDE.md** — gồm cả quy trình chọn cảnh quay tay theo storyboard
  (`scripts/pexels_search_sheets.py` → `scripts/build_storyboard.py` → `scripts/finalize_with_title.py`)
  thay cho việc để pipeline tự lấy cảnh quay ở Bước 3.
- **Tránh từ ngữ bạo lực/nhạy cảm** (giết, chém, máu, xác chết, tra tấn...) — YouTube Shorts dễ hạn chế
  hiển thị các video này. Diễn đạt trung tính hơn cho cùng sự kiện khoa học (vd: "hạ gục con mồi" thay vì
  "giết chết", "vết thương" thay vì "máu me").
- **Kết thúc bằng 2 dòng, theo đúng thứ tự:**
  1. Câu hỏi CTA dạng **chọn A/B hoặc đoán số, trả lời được trong 1–2 từ** (quy tắc 13B), vd
     *"Bạn đoán Sao Thổ hay Sao Mộc nổi được? Bình luận 1 hoặc 2!"*.
  2. Câu theo dõi kênh **≤ 12 từ** đọc bằng TTS, nêu lời hứa của series (quy tắc 1), vd
     *"Theo dõi để mỗi ngày thêm 1 kỷ lục vũ trụ!"*.
- Mỗi topic có thêm trường `nhom` và `canh_mo` (quy tắc 13A).

**Kiểm tra bắt buộc trước khi dựng:** `.venv/bin/python -I scripts/check_topics.py <series>_topics.json`
→ sửa hết LỖI, xem lại CẢNH BÁO, rồi mới chạy TTS/storyboard.

Song song với mỗi kịch bản, viết luôn 5 cụm từ khóa tiếng Anh (video_terms) mô tả các cảnh nên xuất hiện,
để tìm trên Pexels — đây thay thế bước Gemini tự sinh từ khóa. Từ khóa nên mô tả cảnh cụ thể ("owl eyes
close up" tốt hơn "owl"), và với chủ đề không có tư liệu thật (khủng long, sinh vật cổ đại) thì chọn từ
khóa gần đúng về mặt hình ảnh/không khí thay vì đúng nghĩa đen (vd dùng "crocodile swimming river" cho
Spinosaurus).

### Bước 3 — Chạy pipeline cho cả 10 video

Copy `scripts/run_series_template.py`, điền `TOPICS` (subject, script, terms) và tên series, rồi chạy nền:

```bash
cd /Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo
.venv/bin/python /path/to/filled_in_script.py > /tmp/<series>.log 2>&1 &
```

Chạy bằng Bash tool với `run_in_background: true` — mỗi video mất vài phút (TTS + tải Pexels + ghép ffmpeg
+ chèn phụ đề), 10 video có thể mất 1-2 giờ. Theo dõi tiến độ bằng Monitor tool, lọc đúng các dòng mốc,
không polling bằng sleep loop:

```
tail -f -n 0 /tmp/<series>.log | grep -E --line-buffered "^SUCCESS \[|^FAILED \[|BATCH SUMMARY|Traceback"
```

**Về lỗi khi chạy:**
- `edge_tts stream timed out after 60s` sau 3 lần thử nội bộ — đây là lỗi mạng ngẫu nhiên với TTS, không
  phải lỗi cấu hình. Cách xử lý: chạy lại đúng task đó (script trong `scripts/run_series_template.py` đã tự
  cấp `task_id` mới mỗi lần thử nên chỉ cần gọi lại, không cần sửa gì).
- `No space left on device` giữa chừng khi copy/render — do `storage/cache_videos/` (cache tải Pexels/
  Pixabay) tích tụ hàng chục GB qua nhiều lần chạy. Luôn an toàn để xoá: `rm -rf storage/cache_videos/*`
  — đây chỉ là cache tải về, không liên quan gì đến các video đã render xong trong `storage/tasks/`.

### Bước 4 — Xác nhận nhạc nền an toàn

Sau khi cả 10 video render xong, kiểm tra nhanh: nhạc nền phải là một trong các file `.mp3` người dùng
tự chọn đang nằm ở cấp gốc `resource/songs/` (pool từ 2026-10-19, xem quy tắc 3 trong CLAUDE.md), xoay
vòng theo thứ tự video. Không được còn `free-soundhelix-*`, `output0XX.mp3` hay `piano-kevin-XX.mp3` — nếu
chúng xuất hiện lại (vd sau "Discard changes" trong git), xoá/chuyển đi trước khi báo hoàn thành.
Tên file có dấu cách nên luôn đặt trong ngoặc kép khi truyền vào script.

### Bước 5 — Copy video ra Downloads

Với mỗi task thành công, copy `storage/tasks/<task_id>/final-1.mp4` sang
`~/Downloads/video-fb/<ten-series>/<NN>-<ten-file-mo-ta>.mp4`. Đặt tên file theo kiểu slug không dấu, ngắn gọn,
mô tả đúng nội dung, **có số thứ tự 2 chữ số ở đầu** = thứ tự đăng = số tập (vd `01-rai-ca-nam-tay-khi-ngu-giu-da-cung.mp4`,
quy tắc 2b trong CLAUDE.md) — đặt sẵn tiền tố `NN-` trong `slug` của topics.json. Đây cũng là tên dùng trong bảng ở
bước 6.

Ngay sau khi copy xong toàn bộ video của series ra Downloads, **luôn luôn** dọn sạch cache:
`rm -rf storage/cache_videos/*` — không cần hỏi lại người dùng, không cần đợi thấy lỗi "No space left on
device" mới xoá. `storage/cache_videos/` chỉ là cache tải Pexels/Pixabay về, không ảnh hưởng gì đến các
video đã render xong (đã nằm an toàn trong `storage/tasks/<task_id>/final-1.mp4` và đã copy ra Downloads).
Thư mục này tích tụ rất nhanh (có thể tới nhiều GB chỉ trong một batch 10 video) và là nguyên nhân phổ biến
nhất khiến ổ đĩa cạn dung lượng giữa các lần chạy.

### Bước 6 — Tự sinh file tiêu đề + mô tả

Ngay sau khi copy xong video, **tự động** tạo file `<ten-series>-tieu-de.md` ở thư mục gốc dự án — không
đợi người dùng yêu cầu riêng. Theo đúng format đã dùng cho các series trước (xem
`dong-vat-phan-4-tieu-de.md`, `khung-long-tieu-de.md` làm mẫu):

```markdown
# Danh sách tiêu đề — <Tên series>

Thư mục nguồn: `Downloads/video-fb/<ten-series>/`

| # | Tên file | Tiêu đề Tiếng Việt | Tiêu đề Tiếng Anh |
|---|---|---|---|
| 1 | ten-file.mp4 | Tiêu đề Việt hấp dẫn | English hook title |
...

---

## Mô tả video (copy-paste để đăng YouTube)

### 1. Tiêu đề Việt
\`\`\`
[Hook 1 câu kèm 1 emoji liên quan chủ đề]

[2-3 câu tóm tắt sự thật chính, lấy trực tiếp từ kịch bản — không bịa thêm]

[Câu hỏi CTA giống trong kịch bản]

#DongVat #KhoaHoc #Shorts #<HashtagRiengChuDe>
\`\`\`
...
```

Tiêu đề tiếng Việt nên là câu hook độc lập (đọc được ngoài ngữ cảnh), tiêu đề tiếng Anh dịch thoát ý chứ
không dịch máy. Phần mô tả lấy đúng sự thật đã kiểm chứng trong kịch bản, không thêm thông tin mới chưa
được viết trong video.

## Báo cáo kết quả

Kết thúc bằng một bảng tóm tắt: số thứ tự, chủ đề, trạng thái (thành công/thất bại + lý do nếu fail), và
đường dẫn thư mục Downloads + file tiêu đề vừa tạo. Nếu có video fail và không tự sửa được (không phải lỗi
mạng tạm thời), nêu rõ để người dùng quyết định có cần chạy lại không.
