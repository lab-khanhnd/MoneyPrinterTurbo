---
name: dang-youtube
description: Đăng / hẹn giờ video Shorts của một series lên kênh YouTube "Hãy Thử Tưởng Tượng" bằng YouTube Data API (scripts/yt_upload.py), thay cho upload tay trong Studio. Dùng khi người dùng nói "đăng video", "đăng series X lên YouTube", "đăng tiếp", "hẹn giờ đăng", "đăng nốt mấy video còn lại", hoặc hỏi lịch đăng trên kênh. Không dùng cho Facebook Reels (đó là scripts/fb_upload_reels.py).
---

# Đăng video YouTube bằng API

Tài liệu đầy đủ: `HUONG-DAN-DANG-YOUTUBE-API.md` (cấu hình, giới hạn, nhật ký đăng). Luôn chạy bằng `.venv/bin/python`
từ thư mục gốc dự án. Không dùng chrome-devtools để upload trong Studio nữa (tốn token).

## Quy trình

1. **Xác định series** = tên thư mục trong `~/Downloads/video-fb/` và có `<series>-tieu-de.md` ở thư mục gốc
   (vd "ngộ nhận phần 4" → `giai-ma-ngo-nhan-p4`). Không chắc thì `ls ~/Downloads/video-fb/` và `ls *-tieu-de.md`.
   Người dùng nói "đăng tiếp" mà không nêu series → đọc mục "Nhật ký đăng" trong `HUONG-DAN-DANG-YOUTUBE-API.md`
   để tìm series còn video chưa đăng.

2. **Xem trước** (cần token; script tự bỏ video đã đăng qua API và video đã có trên kênh cùng tiêu đề):
   ```
   .venv/bin/python scripts/yt_upload.py <series> --after-last --dry-run
   ```
   `--after-last` tự xếp lịch nối tiếp sau video hẹn giờ cuối cùng trên kênh, khung mặc định `11:00,19:00` giờ VN,
   tối đa 2 Shorts/ngày (tính cả video đã hẹn) — quy tắc 7 + 13 trong `CLAUDE.md` (từ 2026-12-01; video đã hẹn theo
   khung cũ 3/ngày giữ nguyên). Chỉ đăng một phần thì thêm
   `--only 7,8`. Người dùng muốn giờ/ngày khác thì dùng `--slots` / `--start` (bỏ `--after-last`).

3. **Đăng thật**: chạy lại lệnh trên bỏ `--dry-run`. Lọc dòng tiến độ cho gọn:
   ```
   .venv/bin/python scripts/yt_upload.py <series> --after-last 2>&1 | tr '\r' '\n' | grep -v '%$'
   ```
   Upload ~10 video mất vài phút; đặt timeout Bash 600000.

4. **Kiểm tra**: `--calendar` xem lịch trên kênh. Lần đầu đăng series mới, mở 1 video trong Studio
   (`https://studio.youtube.com/video/<id>/edit`) xem Visibility = "Scheduled", không có thông báo bị khoá riêng tư.

5. **Ghi nhật ký**: cập nhật bảng "Nhật ký đăng" trong `HUONG-DAN-DANG-YOUTUBE-API.md` (số tập, giờ đăng, link
   `https://youtube.com/shorts/<id>`), ghi rõ tập nào còn chưa đăng và lý do.

6. **Báo người dùng**: bảng tập → giờ đăng, số video còn lại, lệnh/nhắc "đăng tiếp" cho hôm sau nếu bị dừng.
   Nhắc thêm (quy tắc 13B, D): ghim bình luận câu hỏi/đáp án cho từng video; nếu vừa đăng video dài thì gắn
   "Video liên quan" của 3–5 Shorts cùng chủ đề trỏ về video dài (làm tay trong Studio/app, API không hỗ trợ).

## Số liệu kênh

Người dùng hỏi "check kênh", "số liệu tuần này", "video nào giữ người xem tốt": chạy
`.venv/bin/python scripts/yt_analytics.py --days 28` (YouTube Analytics API, cùng token) và báo BẢNG MỤC TIÊU
(tỉ lệ ở lại, đăng ký/chia sẻ/bình luận trên 1.000 lượt xem, tiến độ YPP 1.000 đăng ký + 4.000 giờ video dài)
kèm video mạnh/yếu nhất. Lỗi 403 "accessNotConfigured" → bật YouTube Analytics API trong project 1066841390595.

## Xử lý lỗi

| Thông báo | Nguyên nhân | Cách làm |
|---|---|---|
| `uploadLimitExceeded` | Kênh giới hạn ~10 upload/24h, tính cả upload trong Studio | Dừng, báo người dùng hôm sau "đăng tiếp". Video đã lên được ghi trong `yt_uploaded.json`, chạy lại không bị trùng. |
| `quotaExceeded` | Hết 10.000 đơn vị API/ngày (~6 upload) | Như trên, reset lúc 15:00 giờ VN (nửa đêm giờ Thái Bình Dương). |
| Mở trình duyệt đăng nhập / `invalid_grant` | Chưa có hoặc mất `yt_token.json` | Chạy `.venv/bin/python scripts/yt_upload.py --auth` ở nền. Trang "Google hasn't verified this app" **người dùng phải tự bấm** Advanced → Go to yt-uploader → Continue (Google chặn click tự động). |
| "Đang đăng nhập kênh ... không phải kênh Hãy Thử Tưởng Tượng" | Chọn nhầm tài khoản | Xoá `yt_token.json`, chạy lại `--auth`, chọn `haythutuongtuong.ytb@gmail.com`. |
| "chưa có mô tả trong file tiêu đề" | `<series>-tieu-de.md` thiếu khối mô tả của tập đó | Bổ sung mô tả theo format các tập khác rồi chạy lại. |

## Lưu ý

- Không đăng series mới khi còn video cùng chủ đề đang chờ trên kênh (quy tắc 7) — nếu `--calendar` cho thấy đang
  có series cùng chủ đề hẹn giờ, nói với người dùng trước khi đăng.
- Không commit `client_secret.json` / `yt_token.json`.
- Sửa nội dung video đã hẹn (tiêu đề, giờ) hiện làm trong Studio; script chưa hỗ trợ cập nhật/xoá.
