# Hướng dẫn đăng video YouTube bằng API

Cập nhật: 2026-11-23. Thay cho cách upload bằng tay trong YouTube Studio qua chrome-devtools, cách này tốn ít token hơn nhiều.

## 1. Cấu hình đã có

| Mục | Giá trị |
|---|---|
| Tài khoản Google | `haythutuongtuong.ytb@gmail.com` (kênh "Hãy Thử Tưởng Tượng", `UCVsjfklGcdh0yI-eE_EuteA`) |
| Google Cloud project | `yt-uploader`, ID `tangential-box-515608-s2` |
| API đã bật | YouTube Data API v3 |
| OAuth consent | External, **In production** (chưa xác minh với Google), token không hết hạn sau 7 ngày |
| OAuth client | Loại Desktop app, lưu ở `client_secret.json` (thư mục gốc, đã gitignore) |
| Token đăng nhập | `yt_token.json` (thư mục gốc, đã gitignore, quyền 600) |
| Trang chủ + chính sách quyền riêng tư | https://lab-khanhnd.github.io/yt-uploader-app/ và `/privacy.html` (repo public `lab-khanhnd/yt-uploader-app`) |
| Thư viện Python | `google-api-python-client`, `google-auth-oauthlib` đã cài trong `.venv` |

Không commit hay chia sẻ `client_secret.json` / `yt_token.json`.

## 2. Đăng nhập (chỉ làm lần đầu hoặc khi token bị thu hồi)

```
.venv/bin/python scripts/yt_upload.py --auth
```

- Trình duyệt mở trang đăng nhập Google → chọn `haythutuongtuong.ytb@gmail.com`.
- Gặp "Google hasn't verified this app" → **Advanced → Go to yt-uploader (unsafe)** → tích quyền → **Continue**.
- Bước này **phải tự bấm tay**: Google chặn thao tác tự động (chrome-devtools) ở trang này.
- Script kiểm tra đúng kênh; nếu sai kênh thì xoá `yt_token.json` rồi đăng nhập lại.

## 3. Đăng video

Script đọc tiêu đề + mô tả từ `<series>-tieu-de.md` và video từ `~/Downloads/video-fb/<series>/NN-*.mp4`.

```
# Xem trước, không upload
.venv/bin/python scripts/yt_upload.py <series> --dry-run

# Hẹn giờ (khung giờ kênh đang dùng: 07:00, 11:00, 19:00 giờ VN; tối đa 3 video/ngày)
.venv/bin/python scripts/yt_upload.py <series> --only 1,2,3 --start 2026-11-25 --slots 07:00,11:00,19:00

# Đăng công khai ngay / tải lên riêng tư để thử
.venv/bin/python scripts/yt_upload.py <series> --only 1 --now
.venv/bin/python scripts/yt_upload.py <series> --only 1 --private

# Trạng thái các video đã đăng qua API
.venv/bin/python scripts/yt_upload.py --status

# Lịch đang hẹn trên kênh / tự xếp nối tiếp sau video hẹn cuối cùng
.venv/bin/python scripts/yt_upload.py --calendar
.venv/bin/python scripts/yt_upload.py <series> --after-last --dry-run
```

Hoặc gọi skill `/dang-youtube` (`.claude/skills/dang-youtube/SKILL.md`), vd "đăng series X lên YouTube", "đăng tiếp".

Script tự làm:
- Tiêu đề Tiếng Việt từ bảng; mô tả từ khối ``` của từng tập; tag lấy từ hashtag; thêm `#Shorts` nếu thiếu.
- Danh mục Giáo dục, ngôn ngữ tiếng Việt, "không dành cho trẻ em".
- Ghi video đã đăng vào `~/Downloads/video-fb/<series>/yt_uploaded.json` để không đăng trùng.
- Gặp giới hạn upload/hạn mức thì dừng, báo chạy lại hôm sau.

Mặc định `--slots` là `07:00,11:00,19:00` (khung kênh đang dùng). Script tự bỏ video đã có trên kênh cùng tiêu đề
(kể cả video đăng tay trong Studio).

## 4. Trước khi đăng một batch

1. Xem lịch đã hẹn trên kênh để nối tiếp, không đăng quá 3 video/ngày (quy tắc 7 trong `CLAUDE.md`).
2. Video đã đăng bằng tay trong Studio được tự bỏ qua nếu trùng tiêu đề; nếu đã đổi tiêu đề trong Studio thì phải loại bằng `--only`.
3. Chạy `--dry-run` kiểm tra tiêu đề, tag, giờ hẹn.

## 5. Giới hạn cần biết

- **Giới hạn upload của kênh:** khoảng 10 video/24 giờ, tính cả video upload trong Studio. Vượt thì API trả `uploadLimitExceeded` → đợi hôm sau. Xác minh kênh bằng số điện thoại có thể nâng giới hạn này.
- **Hạn mức API:** 10.000 đơn vị/ngày, mỗi upload khoảng 1.600 → tối đa ~6 video/ngày qua API.
- **Khoá riêng tư với project chưa audit:** lần đầu (2026-11-23) video vẫn hiện "Scheduled" trong Studio, không bị khoá. Nếu sau này Studio báo video bị khoá riêng tư thì phải nộp YouTube API Services Audit.

## 6. Nhật ký đăng

### Giải mã ngộ nhận phần 4 (`giai-ma-ngo-nhan-p4`)

| # | Video | Giờ đăng (VN) | Link |
|---|---|---|---|
| 1 | 01-cat-doi-con-giun | 25/11 11:00 | https://youtube.com/shorts/YEnwI8dj2K4 |
| 2 | 02-rua-chui-ra-khoi-mai | 25/11 19:00 | https://youtube.com/shorts/LzI3eBsTIw0 |
| 3 | 03-voi-so-chuot-hay-so-ong | 26/11 07:00 | https://youtube.com/shorts/SW5UxL6ouLc |
| 4 | 04-nhim-ban-long-gai | 26/11 11:00 | https://youtube.com/shorts/OC70Wv1fdTI |
| 5 | 05-lemming-lao-xuong-bien | 26/11 19:00 | https://youtube.com/shorts/0PCp-HBBbQQ |
| 6 | 06-sung-te-giac-la-than-duoc | 27/11 07:00 | https://youtube.com/shorts/3EcXqU0rbqM |
| 7 | 07-ruoi-song-1-ngay | 27/11 11:00 | https://youtube.com/shorts/jk-T2EzP5KA |
| 8 | 08-cham-vao-canh-buom | 27/11 19:00 | https://youtube.com/shorts/IZX1YxKP0aI |
| 9 | 09-ho-trang-la-loai-rieng | 28/11 07:00 | https://youtube.com/shorts/SVfeC5DCLAA |
| 10 | 10-ca-map-khong-bi-ung-thu | 28/11 11:00 | https://youtube.com/shorts/KAjcGaFxUPc |

Đã đăng đủ 10/10 (#7–10 hẹn giờ ngày 2026-11-25).

### Kỳ quan Trái Đất (`ky-quan-trai-dat`)

| # | Video | Giờ đăng (VN) | Link |
|---|---|---|---|
| 1 | 01-thac-angel-979-met | 28/11 19:00 | https://youtube.com/shorts/eA4K9msGeik |
| 2 | 02-mat-sahara-richat | 29/11 07:00 | https://youtube.com/shorts/367qOrz6pUQ |
| 3 | 03-ho-natron-hong-hac | 29/11 11:00 | https://youtube.com/shorts/nlGlLL-d4G0 |
| 4 | 04-nui-roraima-2-ti-nam | 29/11 19:00 | https://youtube.com/shorts/lvlOUjcsqFc |
| 5 | 05-suoi-grand-prismatic | 30/11 07:00 | https://youtube.com/shorts/Z3yqRGsygcw |
| 6 | 06-dallol-noi-nong-nhat | 30/11 11:00 | https://youtube.com/shorts/hE5HavbCbEM |
| 7 | 07-atacama-sa-mac-no-hoa | 30/11 19:00 | https://youtube.com/shorts/ZLs1LErjr8w |
| 8 | 08-thac-victoria-khoi-biet-gam | 01/12 07:00 | https://youtube.com/shorts/cSaW9Zqyam0 |
| 9 | 09-tsingy-rung-da | 01/12 11:00 | https://youtube.com/shorts/ylv31xt5Fn0 |
| 10 | 10-ha-long-tung-la-dat-lien | 01/12 19:00 | https://youtube.com/shorts/lNWalWxTeD4 |

Đã đăng đủ 10/10 (#7–10 hẹn giờ ngày 2026-11-26).

### Hiện tượng kỳ lạ phần 2 (`hien-tuong-ky-la-p2`, #11–20)

Đăng ngày 2026-11-30, có thumbnail dọc tự làm (`NN-<slug>.thumb.jpg`, `scripts/make_shorts_thumb.py`). Bản đầu bị xoá
và đăng lại cùng ngày: ảnh thumbnail được ghép vào **0,1 giây đầu video** (bản gốc ở `_goc/`) để Shorts feed chọn được
khung đó — ảnh tải qua API chỉ hiện ở bản 16:9 (tìm kiếm/đề xuất), Shorts feed dùng khung hình trong video.
**Việc của người dùng:** trong app YouTube trên điện thoại, mỗi video → Chỉnh sửa → Ảnh thu nhỏ → chọn khung đầu tiên.
Thứ Sáu 04/12 chỉ 2 Shorts (07:00, 11:00) để không chen video dài 18:00.

| # | Video | Giờ đăng (VN) | Link |
|---|---|---|---|
| 11 | 11-may-morning-glory-1000-km | 02/12 07:00 | https://youtube.com/shorts/9va_F51G-jQ |
| 12 | 12-ho-xanh-great-blue-hole | 02/12 11:00 | https://youtube.com/shorts/a3mPKlggs58 |
| 13 | 13-song-trieu-tien-duong | 02/12 19:00 | https://youtube.com/shorts/p2IArKo3ykQ |
| 14 | 14-set-catatumbo-297-dem | 03/12 07:00 | https://youtube.com/shorts/CJzpQdjR6bE |
| 15 | 15-lua-xanh-kawah-ijen | 03/12 11:00 | https://youtube.com/shorts/nXlSUr2qMa4 |
| 16 | 16-ho-hillier-mau-hong | 03/12 19:00 | https://youtube.com/shorts/MdbdicSLW2k |
| 17 | 17-tuyet-dua-hau | 04/12 07:00 | https://youtube.com/shorts/Ky9bfdqts9g |
| 18 | 18-ba-mat-troi-cung-luc | 04/12 11:00 | https://youtube.com/shorts/J_wK4S4eWls |
| 19 | 19-bong-bong-bang-ho-abraham | 05/12 07:00 | https://youtube.com/shorts/Kv9JMeVazY4 |
| 20 | 20-vien-mua-da-gan-1-kg | 05/12 11:00 | https://youtube.com/shorts/cit717pxj00 |

Đã đăng đủ 10/10. Facebook: hẹn giờ 30/11 19:00 → 03/12 19:00 (xem bảng Facebook). YouTube trống từ 05/12 19:00.

### Facebook Reels (`scripts/fb_upload_reels.py`), cập nhật 2026-11-26

Khung giờ 07:00 / 11:00 / 19:00. Mỗi ngày chạy riêng với `--only N --start YYYY-MM-DD --slots ...` vì `--slots` áp dụng từ ngày đầu.
Đổi giờ video đã hẹn: `POST /{video_id}` với `scheduled_publish_time` (rồi sửa `publish_at` trong `fb_uploaded.json`).
Ngày 26/11 đã dời lịch FB của `ky-quan-trai-dat` lên sớm (bắt đầu 26/11 11:00) để lấp khoảng trống 25–28/11, nên FB đi trước YouTube ~2 ngày.

| Series | Tập | Giờ đăng (VN) | Trạng thái |
|---|---|---|---|
| giai-ma-ngo-nhan-p4 | #1-4 | đăng tay | đã đăng |
| giai-ma-ngo-nhan-p4 | #5 | 23/11 | đã đăng |
| giai-ma-ngo-nhan-p4 | #6-10 | 23/11 19:30 → 25/11 08:00 | đã đăng (xác nhận qua Graph API 25/11) |
| ky-quan-trai-dat | #1-2 | 26/11 11:00, 19:00 | hẹn giờ (dời lịch 26/11) |
| ky-quan-trai-dat | #3-5 | 27/11 07:00, 11:00, 19:00 | hẹn giờ (dời lịch 26/11) |
| ky-quan-trai-dat | #6-8 | 28/11 07:00, 11:00, 19:00 | hẹn giờ |
| ky-quan-trai-dat | #9-10 | 29/11 07:00, 11:00 | hẹn giờ |
| hien-tuong-ky-la-p2 | #11 | 30/11 19:00 | hẹn giờ (đăng lại 2026-11-30, bản có khung thumbnail đầu video + ảnh bìa qua API) |
| hien-tuong-ky-la-p2 | #12-20 | 01/12 07:00 → 03/12 19:00 (3/ngày) | hẹn giờ (2026-11-30) |
| (không rõ) | 3 reel không chú thích | 24/11 11:00, 19:00; 25/11 07:00 | đã đăng, không qua script — cần kiểm tra |

Còn chưa lên Facebook: `dong-vat-ky-thu` #1 (bản nháp) và #2-10.

Xem lịch: https://business.facebook.com/latest/posts/scheduled_posts?asset_id=1286418937892524

### Việc còn lại (ghi 2026-11-26)

- `ky-quan-trai-dat` đã đủ 10/10 trên cả YouTube (hết 01/12 19:00) và Facebook (hết 29/11 11:00).
- Cần series mới để lấp lịch: FB trống từ 29/11 19:00, YouTube trống từ 02/12.
- Đã dọn `storage/tasks` (xoá hết); video giữ ở `~/Downloads/video-fb/<series>/`, kịch bản giữ ở thư mục gốc dự án.

### Video dài 16:9 (`video-dai`) — 1 video lúc 18:00 thứ Sáu hằng tuần

Đăng bằng `scripts/yt_upload.py video-dai --start <ngày thứ Sáu> --slots 18:00` (series `video-dai` tự bật chế độ `--long`:
không gắn `#Shorts`, link `watch?v=`). Phụ đề `NN-<slug>.vi.srt` chưa tải được qua API (token thiếu scope
`youtube.force-ssl`) — tải tay trong Studio → Subtitles.

| # | Video | Giờ đăng (VN) | Link |
|---|---|---|---|
| 1 | 01-su-sup-do-nokia (9:40) | 27/11 18:00 | https://youtube.com/watch?v=4ycDmxN33C0 |
| 2 | 02-hanh-trinh-voyager (9:57) | 04/12 18:00 | https://youtube.com/watch?v=frTD51Hs8MY |
