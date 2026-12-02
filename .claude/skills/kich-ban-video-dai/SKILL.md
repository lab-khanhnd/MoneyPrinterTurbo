---
name: kich-ban-video-dai
description: TAB OPUS — chọn chủ đề và viết kịch bản video dài 16:9 (8–12 phút, phim tài liệu có chương) cho kênh "Hãy Thử Tưởng Tượng", đăng thứ Sáu 18:00, kèm hướng dẫn dựng chi tiết (hình/chữ cho từng đoạn, nguồn ảnh, nhạc, thumbnail) để tab Sonnet làm video. DỪNG sau khi kịch bản được duyệt và bàn giao, không thu giọng/dựng/đăng. Dùng khi người dùng nói "làm video dài", "viết kịch bản video dài", "video thứ Sáu", "video tuần này", "làm phim tài liệu về X". Dựng video dài thì dùng skill dung-video-dai (tab Sonnet); Shorts dùng kich-ban-video-ngan.
---

# Kịch bản + hướng dẫn dựng video dài (tab Opus)

**Cách làm việc của người dùng:** tab **Opus** (skill này) viết kịch bản + hướng dẫn dựng rồi **dừng**; tab **Sonnet**
(skill `dung-video-dai`) tìm ảnh, thu giọng, viết cảnh, render, ghép, thumbnail, đăng. Mọi quyết định sáng tạo — lời đọc, hình cho
từng đoạn, chữ trên màn hình, nguồn ảnh cụ thể, nhạc, thumbnail, tiêu đề — phải chốt ở đây, đủ rõ để Sonnet làm theo.

Quy tắc gốc: `CLAUDE.md` **10** (video dài + bổ sung 2026-11-30), **11** (hook), **12** (thumbnail), **13D/13E** (chủ đề, dạng, chống
"nội dung hàng loạt"), cùng 1, 3, 4. Mẫu đã làm tốt nhất: `voyager-hanh-trinh-kich-ban.md`.

## Lịch tuần (đăng thứ Sáu 18:00)
Thứ Hai: bước 1–2 (Opus) → người dùng duyệt → bước 3 (Opus) → bàn giao. Thứ Ba–Năm: tab Sonnet dựng. Bắt đầu sớm vì dựng mất ~2–3 giờ máy.

## Bước 1 — Chọn chủ đề (cổng duyệt 1)
- Chỉ chủ đề cùng nhóm với Shorts: vũ trụ, thiên nhiên, kỷ lục Trái Đất, động vật (không kinh doanh/công nghệ).
- Luân phiên 3 dạng (mỗi dạng 2–3 video): **tổng hợp mở rộng** (10–15 chủ đề Shorts tốt nhất viết sâu hơn), **phim tài liệu 1 chủ đề**,
  **Top 10**. Xem `video-dai-tieu-de.md` để biết đã làm dạng nào. Ưu tiên chủ đề có Shorts thắng lớn cùng đề tài.
- Trùng lặp: `grep -i` trong `chu-de-da-lam.md`, `video-dai-tieu-de.md`, `*-kich-ban*.md`.
- Phải có **hình thật** cho chủ thể chính (NASA/NOAA/Commons/Pexels) — đánh giá theo hiểu biết, **không** chạy tìm ảnh/xem contact sheet ở tab này.
- Đề xuất 2–3 chủ đề: dạng video, câu hỏi bỏ ngỏ, 3 tiêu đề, nguồn hình chính → **chờ người dùng chọn**.

## Bước 2 — Viết kịch bản `<slug>-kich-ban.md` (cổng duyệt 2)
- **Dùng đúng mẫu** `.claude/skills/kich-ban-video-dai/references/kich-ban-mau.md` — `tts_all.py` đọc file theo cấu trúc này
  (`## N.` với N = 0..9, bảng hook ở chương 0, mỗi đoạn lời là 1 dòng `🎙 `, `---` cuối chương). Sai cấu trúc → TTS đọc sai.
- ~2.000–2.800 từ lời đọc, 6–9 chương ~1–1,5 phút; hook 30–60 giây dạng bảng `# | Lời đọc | Hình ảnh | Chữ`, mỗi câu 1 hình
  đúng nghĩa đen, câu đầu ≤ 20 từ, có câu hỏi bỏ ngỏ được trả lời ở sau, con số lớn quy về thứ quen thuộc (quy tắc 11).
- Mỗi chương kết bằng 1 câu kéo sang chương sau; có phân tích/kể chuyện riêng. Kết: câu hỏi chọn A/B → câu theo dõi ≤ 12 từ.
- Mọi số liệu kiểm chứng bằng web → **Bảng nguồn** (kèm phép tính quy đổi). Có thể giao 2–3 subagent kiểm chứng song song.
- Phần "Tiêu đề, thumbnail, mô tả" đủ 3 tiêu đề, 2 phương án thumbnail, mô tả.
- Tự kiểm 5 câu cuối mẫu → **dừng, gửi người dùng duyệt** (gửi kèm tóm tắt: số chương, độ dài ước tính, câu hỏi bỏ ngỏ, các khoảnh khắc chính).

## Bước 3 — Hướng dẫn dựng chi tiết (sau khi duyệt)
Bổ sung ngay trong `<slug>-kich-ban.md`:
1. **Mỗi đoạn `🎙` có 1 dòng `🎬 … · 🔤 …` ngay sau**, ghi:
   - Hình + **cách tìm**: `Pexels clip "query tiếng Anh"` · `Pexels ảnh "query"` · `Commons "query"` · `NASA "query"` (ghi tên file/id cụ thể chỉ khi đã biết sẵn, không đi tra) ·
     `MG: <loại motion graphics>` (bộ đếm, thanh so sánh, bản đồ, dòng thời gian, trích dẫn dựng lại…).
   - Đoạn dài (> 6–8 giây) → nhiều hình, ghi theo cụm từ: `"cụm A" → hình 1; "cụm B" → hình 2` (Sonnet neo cảnh bằng `c.F("cụm")`).
   - Chữ trên màn hình 3–5 từ, con số hiện đúng lúc được đọc; ghi `ẢNH MINH HOẠ` khi ảnh gần đúng.
2. **Bảng "Hướng dẫn tìm hình"** — mỗi dòng 1 file sẽ có trong `assets/`: `| tên file | nguồn ưu tiên + 2–3 query tiếng Anh | hình cần có (chủ thể, góc, động/tĩnh) | tránh | dùng ở |`.
   Ghi cả phương án dự phòng (không có clip → ảnh tĩnh Ken Burns / MG) và cảnh nào chỉ là `ẢNH MINH HOẠ`.
   **Tiết kiệm token (người dùng yêu cầu 01/12/2026): tab Opus KHÔNG tìm ảnh, không tải, không xem contact sheet, không kiểm link** —
   việc đó của tab Sonnet. Opus chỉ mô tả đủ rõ để Sonnet tìm đúng.
3. **Mục "Hướng dẫn dựng (cho tab Sonnet)"** ở cuối file (xem mẫu): NN/slug, ngày đăng, tên chương, nhạc theo đoạn, âm thanh gốc cần
   chèn, hiệu ứng riêng cần code, thumbnail chốt, tiêu đề chốt, cảnh cấm/dễ sai.

## Bước 4 — Bàn giao rồi DỪNG
Báo người dùng: file kịch bản, ngày đăng, điểm khó (ảnh hiếm, hiệu ứng mới), và đoạn lệnh dán vào **tab Sonnet**:
```
Dựng video dài <NN>-<slug> theo skill dung-video-dai.
Kịch bản + hướng dẫn: <slug>-kich-ban.md (đã duyệt, không sửa lời đọc). Đăng thứ Sáu <YYYY-MM-DD> 18:00 sau khi tôi xem bản cuối.
```
Cập nhật memory + `chu-de-da-lam.md`. Không tự dựng. Sonnet báo vấn đề (ảnh không có, đoạn quá dài/ngắn) → sửa kịch bản ở tab này, báo lại chương nào đổi.
